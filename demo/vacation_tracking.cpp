// ---------------------------------------------------------------------------
// Chapter 12 - Web Application: Vacation Tracking System (VTS)
//
// The chapter's system is a Java/J2EE application: JSP pages, EJB entity and
// session beans, SDOs, a deployment descriptor and a faces configuration file.
// None of that can be reproduced faithfully here, and none of it is the part
// the chapter is arguing about. What it argues about is modelled below, with
// the same class names the book uses:
//
//   1  Four actors, eight use cases ................ Figure 12-1
//   2  The request state machine ................... Figure 12-11
//   3  Six kinds of rule, one validate() ........... Figures 12-12, 12-14
//   4  The coworker rule, and the model it forced .. Figures 12-17, 12-18
//   5  A connectionless conversation ............... Figure 12-6, sidebar p. 499
//   6  Sequence blocks for primary keys ............ Figures 12-23, 12-24
//   7  Page weight, bandwidth, and browsers ........ § 12.4
//
// The Java listings of the chapter (12-1 ... 12-4) are quoted verbatim in the
// page text; they are XML, JSP and EJB code and are not translated here. This
// program is the analysis model made executable: the rules engine, the state
// machine, and the two architectural facts that shape every Web application -
// that requests are connectionless and that keys must come from somewhere.
//
// Build:  g++ -std=c++17 -O2 -Wall -Wextra -o vacation_tracking vacation_tracking.cpp
// ---------------------------------------------------------------------------

#include <algorithm>
#include <cmath>
#include <cstdio>
#include <iomanip>
#include <iostream>
#include <map>
#include <memory>
#include <set>
#include <sstream>
#include <string>
#include <vector>

// ---------------------------------------------------------------------------
// 0.  Dates.  A calendar is all this needs: comparisons, a weekday, and
//     "the day after".  (Zeller's congruence for the weekday.)
// ---------------------------------------------------------------------------

struct Date {
    int y = 1970, m = 1, d = 1;
    Date() = default;
    Date(int yy, int mm, int dd) : y(yy), m(mm), d(dd) {}

    bool operator<(const Date& o) const {
        if (y != o.y) return y < o.y;
        if (m != o.m) return m < o.m;
        return d < o.d;
    }
    bool operator==(const Date& o) const { return y == o.y && m == o.m && d == o.d; }
    bool operator<=(const Date& o) const { return *this < o || *this == o; }

    static bool leap(int yy) { return (yy % 4 == 0 && yy % 100 != 0) || yy % 400 == 0; }
    static int daysInMonth(int yy, int mm) {
        static const int len[] = {31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31};
        return (mm == 2 && leap(yy)) ? 29 : len[mm - 1];
    }
    Date next() const {
        Date n = *this;
        if (++n.d > daysInMonth(n.y, n.m)) { n.d = 1; if (++n.m > 12) { n.m = 1; ++n.y; } }
        return n;
    }
    Date prev() const {
        Date p = *this;
        if (--p.d < 1) { if (--p.m < 1) { p.m = 12; --p.y; } p.d = daysInMonth(p.y, p.m); }
        return p;
    }
    // 0 = Sunday ... 6 = Saturday
    int weekday() const {
        int yy = y, mm = m;
        if (mm < 3) { mm += 12; yy -= 1; }
        const int k = yy % 100, j = yy / 100;
        int h = (d + (13 * (mm + 1)) / 5 + k + k / 4 + j / 4 + 5 * j) % 7;
        return (h + 6) % 7;                     // convert to 0 = Sunday
    }
    static const char* weekdayName(int w) {
        static const char* names[] = {"Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"};
        return names[w];
    }
    int daysBetween(const Date& other) const {
        Date a = *this, b = other; int n = 0;
        while (a < b) { a = a.next(); ++n; }
        while (b < a) { b = b.next(); --n; }
        return n;
    }
    std::string asString() const {
        std::ostringstream s;
        s << y << '-' << std::setfill('0') << std::setw(2) << m << '-' << std::setw(2) << d;
        return s.str();
    }
    std::string asShortString() const {
        std::ostringstream s;
        s << m << '/' << d;
        return s.str();
    }
};

// A week is identified by its Monday, which is all the period-limit rule needs.
static Date weekOf(const Date& d) {
    Date w = d;
    const int step = (d.weekday() + 6) % 7;     // Monday = 0
    for (int i = 0; i < step; ++i) w = w.prev();
    return w;
}

// ---------------------------------------------------------------------------
// 1.  The use case model: four actors, eight use cases (Figure 12-1)
// ---------------------------------------------------------------------------

static void heading(const std::string& text) {
    std::cout << "\n" << text << "\n" << std::string(text.size(), '-') << "\n";
}

struct Actor { const char* name; const char* note; };
struct UseCase { const char* name; const char* actor; };

static const Actor ACTORS[] = {
    {"Employee",    "manages his or her own vacation, sick and personal time"},
    {"Manager",     "an employee who also approves subordinates' requests and may award comp time"},
    {"Clerk",       "HR: edits employee records, locations, categories, and overrides rejections"},
    {"System Admin","keeps the Web server, the database and the logs alive"}
};

static const UseCase USE_CASES[] = {
    {"Manage Time",             "Employee"},
    {"Approve Request",         "Manager"},
    {"Award Time",              "Manager"},
    {"Edit Employee Record",    "Clerk"},
    {"Manage Locations",        "Clerk"},
    {"Manage Leave Categories", "Clerk"},
    {"Override Leave Records",  "Clerk"},
    {"Back Up System Logs",     "System Admin"}
};

// ---------------------------------------------------------------------------
// 2.  The request state machine (Figure 12-11)
//
//     created -> submitted -> approved -> completed
//                      |  \-> rejected
//                      \-> withdrawn
//            approved  \-> canceled
// ---------------------------------------------------------------------------

enum class State { Created, Submitted, Approved, Rejected, Withdrawn, Canceled, Completed };

static const char* stateName(State s) {
    switch (s) {
        case State::Created:   return "created";
        case State::Submitted: return "submitted";
        case State::Approved:  return "approved";
        case State::Rejected:  return "rejected";
        case State::Withdrawn: return "withdrawn";
        case State::Canceled:  return "canceled";
        case State::Completed: return "completed";
    }
    return "?";
}

struct Grant {
    std::string name;
    int hours = 0;
    Date expires;
    bool awardedByManager = false;
};

struct Request {
    int id = 0;
    std::string employee;
    std::string category;
    std::string location;
    Date start, end;
    int hoursPerDay = 8;
    std::string title;
    std::string description;
    State state = State::Created;

    int totalHours() const { return hoursPerDay * (start.daysBetween(end) + 1); }
    bool overlaps(const Date& a, const Date& b) const { return !(end < a) && !(b < start); }
    bool contains(const Date& d) const { return start <= d && d <= end; }
    std::vector<Date> dates() const {
        std::vector<Date> out;
        for (Date d = start; d <= end; d = d.next()) out.push_back(d);
        return out;
    }
};

// The rules read the request, and sometimes the rest of the world with it.
struct ValidationContext {
    const std::vector<Request>* requests = nullptr;
    const std::vector<Grant>* grants = nullptr;
    const std::vector<Date>* companyHolidays = nullptr;
    const std::map<std::string, std::vector<std::string>>* employeeGroups = nullptr;
};

class ValidationResult {
public:
    void fail(const std::string& message) { itsErrors.push_back(message); }
    bool validated() const { return itsErrors.empty(); }
    const std::vector<std::string>& getErrors() const { return itsErrors; }
    void append(const ValidationResult& other) {
        itsErrors.insert(itsErrors.end(), other.itsErrors.begin(), other.itsErrors.end());
    }
private:
    std::vector<std::string> itsErrors;
};

// ---------------------------------------------------------------------------
// 3.  Restriction and its six specialisations (Figures 12-12, 12-13)
//
//     One abstract class, one operation validate(Request, ValidationResult),
//     and one subclass per kind of rule.  The parameter descriptions of
//     Figure 12-16 are what an HR clerk would fill in on screen.
// ---------------------------------------------------------------------------

class Restriction {
public:
    virtual ~Restriction() {}
    virtual std::string name() const = 0;
    virtual std::string parameters() const = 0;
    virtual void validate(const Request& r, const ValidationContext& ctx, ValidationResult& out) const = 0;
};

// "An employee can't take more than X consecutive days of leave for Y type of grant."
class ConsecutiveDayRestriction : public Restriction {
public:
    ConsecutiveDayRestriction(int maxDays_, std::string applies) : maxDays(maxDays_), category(std::move(applies)) {}
    std::string name() const override { return "ConsecutiveDayRestriction"; }
    std::string parameters() const override { return "maxDays = " + std::to_string(maxDays) + ", category = " + category; }
    void validate(const Request& r, const ValidationContext&, ValidationResult& out) const override {
        if (r.category != category) return;
        const int days = r.start.daysBetween(r.end) + 1;
        if (days > maxDays)
            out.fail("ConsecutiveDayRestriction: " + std::to_string(days) + " consecutive days exceeds the " +
                     std::to_string(maxDays) + "-day limit for " + category + ".");
    }
private:
    int maxDays;
    std::string category;
};

// "Vacation time of type X cannot be taken when directly adjacent to a holiday."
class AdjacentHolidayRestriction : public Restriction {
public:
    std::string name() const override { return "AdjacentHolidayRestriction"; }
    std::string parameters() const override { return "holiday calendar of the location"; }
    void validate(const Request& r, const ValidationContext& ctx, ValidationResult& out) const override {
        if (!ctx.companyHolidays) return;
        const Date before = r.start.prev(), after = r.end.next();
        for (const Date& h : *ctx.companyHolidays) {
            if (h == before || h == after)
                out.fail("AdjacentHolidayRestriction: " + r.start.asString() + " to " + r.end.asString() +
                         " touches the holiday on " + h.asString() + ".");
        }
    }
};

// "Vacation time of type X is limited to Y hours per week or month."
class PeriodLimitRestriction : public Restriction {
public:
    PeriodLimitRestriction(int maxHours_, std::string applies) : maxHours(maxHours_), category(std::move(applies)) {}
    std::string name() const override { return "PeriodLimitRestriction"; }
    std::string parameters() const override { return "maxHoursPerWeek = " + std::to_string(maxHours) + ", category = " + category; }
    void validate(const Request& r, const ValidationContext& ctx, ValidationResult& out) const override {
        if (r.category != category) return;
        const Date week = weekOf(r.start);
        int hours = r.totalHours();
        if (ctx.requests) {
            for (const Request& other : *ctx.requests) {
                if (&other == &r) continue;
                if (other.employee != r.employee || other.category != r.category) continue;
                if (other.state == State::Rejected || other.state == State::Withdrawn || other.state == State::Canceled) continue;
                if (weekOf(other.start) == week) hours += other.totalHours();
            }
        }
        if (hours > maxHours)
            out.fail("PeriodLimitRestriction: the week of " + week.asShortString() + " would total " +
                     std::to_string(hours) + " hours, over the " + std::to_string(maxHours) + "-hour limit.");
    }
private:
    int maxHours;
    std::string category;
};

// "Vacation time may not be granted when there are only X employees scheduled to work from list Y."
class CoworkerRestriction : public Restriction {
public:
    CoworkerRestriction(std::string group_, int minCount_) : group(std::move(group_)), minCount(minCount_) {}
    std::string name() const override { return "CoworkerRestriction"; }
    std::string parameters() const override { return "group = " + group + ", minCount = " + std::to_string(minCount); }
    void validate(const Request& r, const ValidationContext& ctx, ValidationResult& out) const override {
        if (!ctx.employeeGroups) return;
        auto it = ctx.employeeGroups->find(group);
        if (it == ctx.employeeGroups->end()) return;
        int onDuty = 0;
        std::vector<std::string> away;
        for (const std::string& member : it->second) {
            bool onLeave = false;
            if (ctx.requests) {
                for (const Request& other : *ctx.requests) {
                    if (other.employee != member) continue;
                    if (other.state == State::Rejected || other.state == State::Withdrawn || other.state == State::Canceled) continue;
                    if (other.overlaps(r.start, r.end)) { onLeave = true; break; }
                }
            }
            if (member == r.employee) onLeave = true;      // the request being validated
            if (onLeave) away.push_back(member); else ++onDuty;
        }
        if (onDuty < minCount) {
            std::ostringstream s;
            s << "CoworkerRestriction: only " << onDuty << " of " << group << " would be on duty";
            s << " (minimum " << minCount << "); away: ";
            for (std::size_t i = 0; i < away.size(); ++i) s << (i ? ", " : "") << away[i];
            out.fail(s.str());
        }
    }
private:
    std::string group;
    int minCount;
};

// "Vacation time may not be granted on these dates: X."
class DateExclusionRestriction : public Restriction {
public:
    explicit DateExclusionRestriction(std::vector<Date> dates_) : dates(std::move(dates_)) {}
    std::string name() const override { return "DateExclusionRestriction"; }
    std::string parameters() const override {
        std::ostringstream s;
        s << "excluded = {";
        for (std::size_t i = 0; i < dates.size(); ++i) s << (i ? ", " : "") << dates[i].asShortString();
        s << "}";
        return s.str();
    }
    void validate(const Request& r, const ValidationContext&, ValidationResult& out) const override {
        for (const Date& d : dates)
            if (r.contains(d))
                out.fail("DateExclusionRestriction: " + d.asString() + " is excluded for " + r.location + ".");
    }
private:
    std::vector<Date> dates;
};

// "Vacation time of this type is limited to certain days of the week."
class DayOfWeekRestriction : public Restriction {
public:
    DayOfWeekRestriction(std::set<int> allowed_, std::string applies)
        : allowed(std::move(allowed_)), category(std::move(applies)) {}
    std::string name() const override { return "DayOfWeekRestriction"; }
    std::string parameters() const override {
        std::ostringstream s;
        s << "allowed = {";
        bool first = true;
        for (int w : allowed) { s << (first ? "" : ", ") << Date::weekdayName(w); first = false; }
        s << "}, category = " << category;
        return s.str();
    }
    void validate(const Request& r, const ValidationContext&, ValidationResult& out) const override {
        if (r.category != category) return;
        for (const Date& d : r.dates())
            if (!allowed.count(d.weekday()))
                out.fail("DayOfWeekRestriction: " + d.asString() + " is a " + Date::weekdayName(d.weekday()) +
                         ", not an allowed day for " + category + ".");
    }
private:
    std::set<int> allowed;
    std::string category;
};

// The rules arrive from three places - the grant, the location, the category -
// and the request is validated against all of them (Figure 12-17).
struct RuleSet {
    std::vector<std::shared_ptr<Restriction>> fromGrant;
    std::vector<std::shared_ptr<Restriction>> fromLocation;
    std::vector<std::shared_ptr<Restriction>> fromCategory;
    std::vector<std::shared_ptr<Restriction>> global;

    std::vector<std::shared_ptr<Restriction>> all() const {
        std::vector<std::shared_ptr<Restriction>> out;
        out.insert(out.end(), fromGrant.begin(), fromGrant.end());
        out.insert(out.end(), fromLocation.begin(), fromLocation.end());
        out.insert(out.end(), fromCategory.begin(), fromCategory.end());
        out.insert(out.end(), global.begin(), global.end());
        return out;
    }
};

static ValidationResult validateRequest(const Request& r, const RuleSet& rules, const ValidationContext& ctx) {
    ValidationResult result;
    for (const auto& rule : rules.all()) {
        ValidationResult one;
        rule->validate(r, ctx, one);
        result.append(one);
    }
    return result;
}

// ---------------------------------------------------------------------------
// 4.  A connectionless conversation  (Figure 12-6, and the sidebar on p. 499)
//
//     Every request opens a connection, is answered, and the connection closes.
//     The server keeps the client's state in a map keyed by an identifier the
//     client must send back - either in a cookie or at the end of every URL.
// ---------------------------------------------------------------------------

class SessionStore {
public:
    struct ClientState {
        std::string employee;
        std::vector<std::string> selectedDates;
        int wizardStep = 0;
        bool transactionOpen = false;
    };

    std::string newSession() {
        std::ostringstream s;
        s << "S" << std::setw(4) << std::setfill('0') << ++counter;
        itsState[s.str()] = ClientState();
        return s.str();
    }
    ClientState* find(const std::string& id) {
        auto it = itsState.find(id);
        return it == itsState.end() ? nullptr : &it->second;
    }
private:
    std::map<std::string, ClientState> itsState;
    int counter = 0;
};

static void pageRequest(SessionStore& store, bool carriesCookie, bool rewritesUrls,
                        const std::string& why, const std::string& sid, int step,
                        const std::string& date = "") {
    std::cout << "  GET  " << std::left << std::setw(40) << why;
    SessionStore::ClientState* state = nullptr;
    if (carriesCookie || rewritesUrls) state = store.find(sid);
    if (!state) {
        std::cout << "  no session id -> server starts from zero";
        if (step > 1) std::cout << "   (steps 1.." << (step - 1) << " lost)";
        std::cout << "\n";
        return;
    }
    state->wizardStep = step;
    if (!date.empty()) state->selectedDates.push_back(date);
    std::cout << "  session " << sid << " step " << state->wizardStep
              << "   dates so far: " << state->selectedDates.size() << "\n";
}

// ---------------------------------------------------------------------------
// 5.  Primary keys from reserved blocks (Figures 12-23, 12-24)
// ---------------------------------------------------------------------------

class SequenceEntity {
public:
    explicit SequenceEntity(int block) : itsBlock(block) {}
    int reserve(const std::string& entity) {
        const int first = itsNext[entity] == 0 ? 1 : itsNext[entity];
        itsNext[entity] = first + itsBlock;
        ++itsBlocksIssued;
        return first;
    }
    int blockSize() const { return itsBlock; }
    int blocksIssued() const { return itsBlocksIssued; }
private:
    std::map<std::string, int> itsNext;
    int itsBlock;
    int itsBlocksIssued = 0;
};

class SequenceSession {                 // the session bean that hands out blocks
public:
    explicit SequenceSession(SequenceEntity& e) : repEntity(e) {}
    int getNextSequenceNumber(const std::string& entity) { return repEntity.reserve(entity); }
private:
    SequenceEntity& repEntity;
};

// ---------------------------------------------------------------------------
// main
// ---------------------------------------------------------------------------

int main() {
    std::cout << "Vacation Tracking System - companion program\n";
    std::cout << "============================================\n";

    // -- 1 -----------------------------------------------------------------
    heading("1.  Four actors, eight use cases");
    std::cout << "  " << std::setw(16) << std::left << "actor" << "what the role may do\n";
    for (const Actor& a : ACTORS)
        std::cout << "  " << std::setw(16) << std::left << a.name << a.note << "\n";
    std::cout << "\n  " << std::setw(26) << std::left << "use case" << "actor\n";
    for (const UseCase& u : USE_CASES)
        std::cout << "  " << std::setw(26) << std::left << u.name << u.actor << "\n";
    std::cout << "\n  Manage Time is the one the chapter specifies in full, and the one"
              << "\n  every other scenario depends on. It is modelled below.\n";

    // -- 2 -----------------------------------------------------------------
    heading("2.  The state machine of a Request");
    std::cout << "  Three transitional states (created, submitted, approved) and four final\n";
    std::cout << "  ones (rejected, withdrawn, canceled, completed). The use cases decide\n";
    std::cout << "  which transitions are legal, not the diagram.\n\n";

    Request r;
    r.id = 1;
    r.employee = "jim";
    r.category = "award";
    r.location = "northFactory";
    r.start = Date(2025, 7, 14);
    r.end = Date(2025, 7, 18);
    r.hoursPerDay = 8;
    r.title = "Family trip";
    r.description = "A week with the family, booked in March.";

    auto move = [&](State to, const std::string& how) {
        const State from = r.state;
        bool legal = false;
        if (from == State::Created  && to == State::Submitted) legal = true;
        if (from == State::Submitted && (to == State::Approved || to == State::Rejected || to == State::Withdrawn)) legal = true;
        if (from == State::Approved && (to == State::Canceled || to == State::Completed)) legal = true;
        std::cout << "  " << std::setw(11) << std::left << stateName(from) << " -> "
                  << std::setw(11) << std::left << stateName(to) << "  " << how << "   "
                  << (legal ? "accepted" : "refused by the state machine") << "\n";
        if (legal) r.state = to;
        return legal;
    };

    move(State::Approved,  "approve straight from created");
    move(State::Submitted, "employee submits");
    move(State::Canceled,  "employee cancels a submitted request");
    move(State::Withdrawn, "employee withdraws while pending");
    r.state = State::Submitted;
    move(State::Approved,  "manager approves");
    move(State::Withdrawn, "employee withdraws an approved request");
    move(State::Canceled,  "employee cancels an approved request in the future");
    std::cout << "\n  Rejection always carries an explanation; withdrawal returns the hours to the\n";
    std::cout << "  grant, and cancellation of a request in the recent past must be explained too.\n";

    // -- 3 -----------------------------------------------------------------
    heading("3.  Six kinds of rule, one interface");
    Grant bonus{"bonus", 40, Date(2025, 12, 31), true};
    const std::vector<Date> HOLIDAYS = {Date(2025, 7, 21), Date(2025, 12, 25), Date(2025, 1, 1)};
    const std::map<std::string, std::vector<std::string>> GROUPS = {
        {"safetyOfficers",    {"jim", "dana"}},
        {"fireControlOfficers", {"jim"}}
    };

    RuleSet rules;
    rules.fromGrant.push_back(std::make_shared<ConsecutiveDayRestriction>(5, "award"));
    rules.fromGrant.push_back(std::make_shared<DateExclusionRestriction>(std::vector<Date>{Date(2025, 7, 16)}));
    rules.fromLocation.push_back(std::make_shared<AdjacentHolidayRestriction>());
    rules.fromCategory.push_back(std::make_shared<DayOfWeekRestriction>(std::set<int>{1, 2, 3, 4}, "award"));
    rules.fromCategory.push_back(std::make_shared<PeriodLimitRestriction>(40, "award"));
    rules.global.push_back(std::make_shared<CoworkerRestriction>("safetyOfficers", 1));

    std::cout << "  " << std::setw(30) << std::left << "restriction" << "parameters\n";
    for (const auto& rule : rules.all())
        std::cout << "  " << std::setw(30) << std::left << rule->name() << rule->parameters() << "\n";

    std::vector<Request> all;
    Request context = r;                     // completed, so it counts as scheduled absence
    context.id = 2;
    context.employee = "dana";
    context.start = Date(2025, 7, 14);
    context.end = Date(2025, 7, 18);
    context.state = State::Approved;
    all.push_back(context);

    ValidationContext ctx;
    ctx.requests = &all;
    ctx.companyHolidays = &HOLIDAYS;
    ctx.employeeGroups = &GROUPS;

    std::cout << "\n  A request from jim for 2025-07-14 to 2025-07-18, 8 hours a day, 40 hours total,\n";
    std::cout << "  against the bonus grant at the north factory:\n\n";
    ValidationResult jim = validateRequest(r, rules, ctx);
    std::cout << "    validated() = " << (jim.validated() ? "true" : "false") << "\n";
    for (const std::string& e : jim.getErrors()) std::cout << "    - " << e << "\n";

    std::cout << "\n  The same employee, a week later, over a company holiday:\n\n";
    Request second = r;
    second.id = 3;
    second.start = Date(2025, 7, 22);
    second.end = Date(2025, 7, 25);
    ValidationResult jimsSecond = validateRequest(second, rules, ctx);
    std::cout << "    validated() = " << (jimsSecond.validated() ? "true" : "false") << "\n";
    for (const std::string& e : jimsSecond.getErrors()) std::cout << "    - " << e << "\n";

    std::cout << "\n  Note what the ValidationResult carries: not a boolean, but every message.\n";
    std::cout << "  \"The user needs to be notified with an explanation if he or she tries to\n";
    std::cout << "  submit an invalid vacation time request\" - so validate() returns a collection.\n";

    // -- 4 -----------------------------------------------------------------
    heading("4.  The rule that forced a change to the model");
    std::cout << "  CoworkerRestriction has to know who else is scheduled, and the first\n";
    std::cout << "  analysis model had no way to reach that. The thought experiment of\n";
    std::cout << "  Figures 12-17 and 12-18 found it:\n\n";
    std::cout << "  " << std::setw(12) << std::left << "employee" << "request in the week of 7/14\n";
    std::cout << "  " << std::setw(12) << std::left << r.employee
              << r.start.asShortString() << " - " << r.end.asShortString()
              << "  " << stateName(State::Submitted) << "  (the request being validated)\n";
    for (const Request& q : all)
        std::cout << "  " << std::setw(12) << std::left << q.employee
                  << q.start.asShortString() << " - " << q.end.asShortString()
                  << "  " << stateName(q.state) << "\n";
    std::cout << "\n  With both safety officers away that week, nobody in the group is left on duty:\n";
    RuleSet one = rules;
    one.global.clear();
    one.global.push_back(std::make_shared<CoworkerRestriction>("safetyOfficers", 2));
    ValidationResult strict = validateRequest(r, one, ctx);
    for (const std::string& e : strict.getErrors())
        if (e.rfind("CoworkerRestriction", 0) == 0) std::cout << "    - " << e << "\n";
    std::cout << "\n  That is the model change: Restriction gained a direct relationship to\n";
    std::cout << "  EmployeeGroup, because a Request alone cannot answer the question.\n";

    // -- 5 -----------------------------------------------------------------
    heading("5.  A connectionless conversation");
    std::cout << "  \"Once a server resource is requested by a browser and the server responds\n";
    std::cout << "  with that resource, the connection between client and server is broken.\"\n";
    std::cout << "  A three-page wizard, four times over:\n\n";

    std::cout << "  (a) with a cookie\n";
    SessionStore storeA;
    std::string sid = storeA.newSession();
    pageRequest(storeA, true, false, "portal -> VTS home", sid, 1, "7/14");
    pageRequest(storeA, true, false, "home -> request editor", sid, 2, "7/15");
    pageRequest(storeA, true, false, "editor -> confirm", sid, 3, "7/18");

    std::cout << "  (b) with the id rewritten into every URL - no cookie needed\n";
    SessionStore storeB;
    std::string sidB = storeB.newSession();
    pageRequest(storeB, false, true, "portal -> VTS home", sidB, 1, "7/14");
    pageRequest(storeB, false, true, "home -> request editor", sidB, 2, "7/15");
    pageRequest(storeB, false, true, "editor -> confirm", sidB, 3, "7/18");

    std::cout << "  (c) with neither, as a server sees a client that dropped its cookie\n";
    SessionStore storeC;
    std::string sidC = storeC.newSession();
    pageRequest(storeC, false, false, "portal -> VTS home", sidC, 1, "7/14");
    pageRequest(storeC, false, false, "home -> request editor", sidC, 2, "7/15");
    pageRequest(storeC, false, false, "editor -> confirm", sidC, 3, "7/18");
    std::cout << "       the ids were generated (" << sidC << " and so on) but never sent back,\n";
    std::cout << "       so the server keeps allocating conversations nobody continues.\n";

    std::cout << "  (d) with a cookie, but the user wanders off mid-wizard\n";
    SessionStore storeD;
    std::string sidD = storeD.newSession();
    pageRequest(storeD, true, false, "portal -> VTS home", sidD, 1, "7/14");
    std::cout << "       ...user leaves for another site; the server is never told...\n";
    SessionStore::ClientState* abandoned = storeD.find(sidD);
    std::cout << "       server still holds step " << (abandoned ? abandoned->wizardStep : 0)
              << " and " << (abandoned ? abandoned->selectedDates.size() : 0) << " date(s), forever or until it times out\n";

    std::cout << "\n  The cardinal rule that follows: never open a transaction in one page and\n";
    std::cout << "  close it in another. Between two requests a client may simply disappear.\n";

    // -- 6 -----------------------------------------------------------------
    heading("6.  Primary keys from reserved blocks");
    SequenceEntity sequence(10);
    SequenceSession sessionA(sequence);
    SequenceSession sessionB(sequence);

    std::cout << "  SequenceEntity holds, per entity type, the next unused integer.\n";
    std::cout << "  A facade asks for a block when it needs to create an entity:\n\n";

    const int blockA = sessionA.getNextSequenceNumber("Category");
    const int blockB = sessionB.getNextSequenceNumber("Category");
    std::cout << "    facade A reserves " << blockA << ".." << (blockA + sequence.blockSize() - 1) << "\n";
    std::cout << "    facade B reserves " << blockB << ".." << (blockB + sequence.blockSize() - 1) << "\n\n";

    std::vector<int> created;
    for (int i = 0; i < 3; ++i) created.push_back(blockA + i);
    for (int i = 0; i < 2; ++i) created.push_back(blockB + i);
    std::cout << "  categories actually created: ";
    for (std::size_t i = 0; i < created.size(); ++i) std::cout << (i ? ", " : "") << created[i];
    std::cout << "\n  blocks issued: " << sequence.blocksIssued()
              << ", so " << (sequence.blocksIssued() * sequence.blockSize() - (int)created.size())
              << " reserved values were never used.\n";
    std::cout << "\n  \"No application using this strategy should make any assumptions about the\n";
    std::cout << "  order or distribution of the primary key values.\" The gaps are the price of\n";
    std::cout << "  not asking the database for a key on every insert.\n";

    // -- 7 -----------------------------------------------------------------
    heading("7.  Page weight against bandwidth");
    const int html = 18 * 1024, css = 6 * 1024, script = 9 * 1024;
    const std::vector<std::pair<std::string, double>> links = {
        {"56 kbps dial-up", 56.0 * 1000 / 8.0},
        {"1.5 Mbps DSL", 1.5 * 1000 * 1000 / 8.0},
        {"10 Mbps office LAN", 10.0 * 1000 * 1000 / 8.0}
    };
    std::cout << "  " << std::setw(22) << std::left << "page" << std::setw(10) << "bytes"
              << "seconds to load\n";
    struct Row { const char* name; int bytes; };
    const Row pages[] = {
        {"vtshome.jsp", html + css + script},
        {"reqed.jsp (form)", html + css + script + 4 * 1024},
        {"cancelConfirm.jsp", html + css}
    };
    for (const Row& p : pages) {
        std::cout << "  " << std::setw(22) << std::left << p.name << std::setw(10) << p.bytes;
        for (const auto& link : links)
            std::cout << std::fixed << std::setprecision(2) << (p.bytes / link.second) << " s (" << link.first << ")  ";
        std::cout << "\n";
    }
    std::cout << "\n  A second per page is the working definition of \"the system must be easy\n";
    std::cout << "  to use\", and it is why the browser target is HTML 3.2 rather than 4.01:\n";
    std::cout << "  the features the application needs are all in the older specification, so\n";
    std::cout << "  requiring the newer one would exclude clients for no benefit.\n";

    std::cout << "\n  The four things the chapter warns about, and what each costs here:\n";
    std::cout << "    client-side scripting   differs between browsers; not used at all\n";
    std::cout << "    style sheets            depend on fonts and screen size; layout only\n";
    std::cout << "    frames                  scrolling and targeting; not used at all\n";
    std::cout << "    bandwidth               " << (html + css + script) / 1024 << " KB before any data\n";

    heading("What the chapter asks you to notice");
    std::cout << "  A Web application is a set of pages, and a page is a stimulus and a response.\n";
    std::cout << "  The rules live behind the pages, in classes an HR clerk can configure.\n";
    std::cout << "  The state of a request is not the state of a conversation: one is persisted,\n";
    std::cout << "  the other must be reconstructed from a cookie or a rewritten URL.\n";
    std::cout << "  And every entity needs a key, which the sequence block supplies in bulk\n";
    std::cout << "  because asking the database for one per insert does not scale.\n";
    return 0;
}
