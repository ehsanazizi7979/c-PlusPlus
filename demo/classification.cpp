// classification.cpp — companion program for Chapter 4 of Booch,
// "Object-Oriented Analysis and Design with Applications" (3rd ed.).
//
// Chapter 4 is about *finding* classes and objects, and it contains no code:
// its arguments are about how people classify, and about the heuristics that
// work in practice. This program was written for the study page so those
// arguments can be run. One section per chapter section, in the same order:
//
//   4.1  why classification is hard: ten trains, many equally proper groupings
//   4.2  the three schools — classical categorization (properties),
//        conceptual clustering (concepts, fuzzy membership) and prototype
//        theory (family resemblance to a prototype)
//   4.2  the analysis practices: classical sources, behaviour analysis,
//        domain analysis, use cases and CRC cards, Abbott's noun/verb method
//   4.3  key abstractions versus mechanisms; naming; mechanisms as patterns;
//        refining an abstraction (factoring, splitting, class promotion)
//
// Build:  g++ -std=c++17 -O2 -Wall -Wextra -o classification classification.cpp

#include <algorithm>
#include <cmath>
#include <cctype>
#include <functional>
#include <iomanip>
#include <iostream>
#include <map>
#include <memory>
#include <set>
#include <string>
#include <vector>

namespace {

const char* rule = "--------------------------------------------------------------";

void heading(const std::string& text) {
    std::cout << "\n=== " << text << " "
              << std::string(static_cast<std::size_t>(std::max<int>(0, 58 - static_cast<int>(text.size()))), '-')
              << "\n";
}

/* =====================================================================
   The ten trains of Figure 4-1.
   Attributes only — no verb says what a train "is":
     cars     how many cars it pulls (2, 3 or 4)
     wheels   the colour of its engine's wheels (black or white)
     cargo    what the cars carry: C circle, R rectangle, O other shape
   ===================================================================== */

struct Train {
    char id;
    int cars;
    std::string wheels;
    std::string cargo;      // one letter per car, in order
};

const std::vector<Train> trains = {
    {'A', 4, "black", "COOR"},
    {'B', 3, "black", "CRO"},
    {'C', 3, "black", "OOC"},
    {'D', 4, "white", "ROOO"},
    {'E', 3, "black", "CRO"},
    {'F', 2, "black", "OC"},
    {'G', 3, "white", "OOC"},
    {'H', 2, "white", "CR"},
    {'I', 4, "white", "OROO"},
    {'J', 2, "white", "RR"},
};

std::string ids(const std::vector<char>& group) {
    std::string out;
    for (char c : group) { if (!out.empty()) out += ","; out += c; }
    return out;
}

/* Group the ten trains by a classification function and print the groups. */
void groupBy(const std::string& title,
             const std::function<std::string(const Train&)>& key) {
    std::map<std::string, std::vector<char>> groups;
    for (const Train& t : trains) groups[key(t)].push_back(t.id);
    std::cout << "  " << title << "\n";
    for (const auto& g : groups)
        std::cout << "    " << std::setw(18) << std::left << g.first << " -> " << ids(g.second)
                  << "  (" << g.second.size() << ")\n";
}

/* Bell number: the number of ways to partition n labelled items.
   B(10) = 115975 — the space the observer is choosing from. */
long long bell(int n) {
    std::vector<std::vector<long long>> s(static_cast<std::size_t>(n + 1), std::vector<long long>(static_cast<std::size_t>(n + 1), 0));
    s[0][0] = 1;
    for (int i = 1; i <= n; ++i)
        for (int k = 1; k <= i; ++k)
            s[i][k] = s[i - 1][k - 1] + static_cast<long long>(k) * s[i - 1][k];
    long long total = 0;
    for (int k = 0; k <= n; ++k) total += s[n][k];
    return total;
}

/* =====================================================================
   4.2  Classical categorization: necessary and sufficient properties.
   ===================================================================== */

struct Person {
    std::string name;
    bool married;
    int heightCm;
};

/* Married is a property with a crisp boundary, so it defines a category. */
bool marriedCategory(const Person& p) { return p.married; }

/* Tall is a property without one: the cut is a convention, not a fact. */
bool tallCategory(const Person& p, int threshold) { return p.heightCm >= threshold; }

/* =====================================================================
   4.2  Conceptual clustering: membership is a matter of degree, and the
   classifier picks the best fit. "Love songness" cannot be measured, but
   it can be judged.
   ===================================================================== */

struct Song {
    std::string title;
    double love;        // 0..1 judged membership in "love song"
    double protest;     // 0..1 judged membership in "protest song"
    double dance;       // 0..1 judged membership in "dance song"
};

std::string bestConcept(const Song& s) {
    const std::pair<std::string, double> options[] = {
        {"love song", s.love}, {"protest song", s.protest}, {"dance song", s.dance}};
    const auto* best = &options[0];
    for (const auto& o : options) if (o.second > best->second) best = &o;
    return best->first;
}

/* Concept applied to trains: how much of the train's cargo is hazardous? */
double hazardDegree(const Train& t) {
    const auto circles = static_cast<double>(std::count(t.cargo.begin(), t.cargo.end(), 'C'));
    return circles / static_cast<double>(t.cargo.size());
}

/* =====================================================================
   4.2  Prototype theory: a class is represented by a prototypical member,
   and an object belongs if it sufficiently resembles that prototype.
   Resemblance here is the Jaccard index of feature sets.
   ===================================================================== */

std::set<std::string> features(const Train& t) {
    std::set<std::string> f;
    f.insert("cars=" + std::to_string(t.cars));
    f.insert("wheels=" + t.wheels);
    if (t.cargo.find('C') != std::string::npos) f.insert("carries-circles");
    if (t.cargo.find('R') != std::string::npos) f.insert("carries-rectangles");
    if (t.cargo.find('O') != std::string::npos) f.insert("carries-others");
    return f;
}

double resemblance(const Train& a, const Train& b) {
    const auto fa = features(a), fb = features(b);
    std::vector<std::string> inter, uni;
    std::set_intersection(fa.begin(), fa.end(), fb.begin(), fb.end(), std::back_inserter(inter));
    std::set_union(fa.begin(), fa.end(), fb.begin(), fb.end(), std::back_inserter(uni));
    return uni.empty() ? 0.0 : static_cast<double>(inter.size()) / static_cast<double>(uni.size());
}

/* =====================================================================
   4.2  Behaviour analysis and CRC cards: start from a scenario, assign
   responsibilities, note the collaborators. A card is just three fields.
   ===================================================================== */

struct CrcCard {
    std::string klass;
    std::vector<std::string> responsibilities;
    std::vector<std::string> collaborators;
};

/* =====================================================================
   4.2  Abbott's informal English description: nouns are candidate
   objects, verbs are candidate operations.
   ===================================================================== */

struct Word {
    std::string text;
    char tag;       // 'n' noun, 'v' verb, 'a' adjective/article, ' ' other
};

std::vector<Word> tokenize(const std::string& sentence) {
    static const std::set<std::string> nouns = {
        "dispatcher", "train", "track", "switch", "platform", "sensor", "speed",
        "operator", "signal", "schedule", "station"};
    static const std::set<std::string> verbs = {
        "assigns", "locks", "enters", "reports", "moves", "checks", "schedules"};
    std::vector<Word> words;
    std::string cur;
    auto flush = [&] {
        if (cur.empty()) return;
        std::string low = cur;
        std::transform(low.begin(), low.end(), low.begin(), ::tolower);
        char tag = ' ';
        if (nouns.count(low)) tag = 'n';
        else if (verbs.count(low)) tag = 'v';
        words.push_back({cur, tag});
        cur.clear();
    };
    for (char c : sentence) {
        if (std::isalpha(static_cast<unsigned char>(c))) cur += c;
        else flush();
    }
    flush();
    return words;
}

/* =====================================================================
   4.3  Mechanisms: one promised behaviour, three ways to keep the promise.
   The driver asks only for "engine runs faster"; how is a design decision.
   ===================================================================== */

class Accelerator {
public:
    virtual ~Accelerator() = default;
    virtual const char* mechanism() const = 0;
    virtual double fuelFlow(double pedal) const = 0;   // litres per minute
    virtual double cost() const = 0;                    // 1 cheap .. 5 dear
    virtual double reliability() const = 0;             // 1 poor .. 5 excellent
    virtual double manufacturability() const = 0;       // 1 awkward .. 5 easy
    virtual double safety() const = 0;                  // 1 poor .. 5 excellent
};

class MechanicalLinkage : public Accelerator {
public:
    const char* mechanism() const override { return "mechanical linkage"; }
    double fuelFlow(double pedal) const override { return 0.4 + 3.6 * pedal; }
    double cost() const override { return 1; }
    double reliability() const override { return 4; }
    double manufacturability() const override { return 5; }
    double safety() const override { return 2; }
};

class DriveByWire : public Accelerator {
public:
    const char* mechanism() const override { return "drive-by-wire"; }
    double fuelFlow(double pedal) const override { return 0.4 + 3.6 * pedal; }
    double cost() const override { return 4; }
    double reliability() const override { return 3; }
    double manufacturability() const override { return 3; }
    double safety() const override { return 5; }
};

class GravityFeed : public Accelerator {
public:
    const char* mechanism() const override { return "gravity feed (roof tank)"; }
    double fuelFlow(double pedal) const override { return 0.4 + 3.6 * pedal; }
    double cost() const override { return 2; }
    double reliability() const override { return 2; }
    double manufacturability() const override { return 3; }
    double safety() const override { return 1; }
};

struct Priorities {
    double cost, reliability, manufacturability, safety;
    const char* name;
};

/* Every criterion is scored "higher is better", so cost is inverted first:
   a cheap mechanism should win when cost carries the weight. */
double score(const Accelerator& a, const Priorities& p) {
    return (6.0 - a.cost()) * p.cost + a.reliability() * p.reliability +
           a.manufacturability() * p.manufacturability + a.safety() * p.safety;
}

/* =====================================================================
   4.3  Naming: the chapter's rules of thumb, as a small checker.
   ===================================================================== */

std::string namingVerdict(const std::string& name, const std::string& kind) {
    const bool capitalised = !name.empty() && std::isupper(static_cast<unsigned char>(name[0]));
    const bool verbish = name.rfind("is", 0) == 0 || name.rfind("has", 0) == 0 ||
                         name.rfind("get", 0) == 0 || name.find("Of") != std::string::npos;
    if (kind == "class")
        return capitalised ? "ok: classes take a common noun phrase (Sensor, Shape)"
                           : "suspect: a class name should be a capitalised common noun phrase";
    if (kind == "object")
        return capitalised ? "suspect: an object takes a proper noun phrase (theSensor)"
                           : "ok: objects take a proper noun phrase (theSensor, shape)";
    if (kind == "modifier")
        return (verbish || capitalised)
                   ? "suspect: a modifier should be an active verb phrase (moveLeft)"
                   : "ok: active verb phrase (draw, moveLeft)";
    if (kind == "selector")
        return verbish ? "ok: selector implies a query (isOpen, extentOf)"
                       : "suspect: a selector should read as a query (isOpen, extentOf)";
    return "unknown kind";
}

/* =====================================================================
   4.3  Refining: factor the common part into a superclass, and split a
   class that has two reasons to change.
   ===================================================================== */

struct MotorCommon {                 // what the two classes had in common
    double horsepower = 0.0;
    double rpm = 0.0;
    void start() const { std::cout << "      start()\n"; }
    void stop() const { std::cout << "      stop()\n"; }
};

class ElectricMotor : public MotorCommon {
public:
    double voltage = 48.0;
};

class DieselEngine : public MotorCommon {
public:
    double displacement = 2.0;
};

}  // namespace

int main() {
    std::cout << "Chapter 4 - Classification: a companion program\n";
    std::cout << rule << "\n";

    /* ---------------------------------------------------------------- 4.1 */
    heading("4.1  Why classification is hard");

    std::cout << "  ten trains, ten attributes' worth of evidence, and no right answer:\n";
    for (const Train& t : trains)
        std::cout << "    " << t.id << ": " << t.cars << " cars, " << t.wheels
                  << " engine wheels, cargo " << t.cargo << "\n";

    std::cout << "\n  three of the groupings the book's subjects produced:\n";
    groupBy("by length (the most popular classification):",
            [](const Train& t) { return std::to_string(t.cars) + " cars"; });
    groupBy("by engine wheel colour (the second most popular):",
            [](const Train& t) { return t.wheels + " wheels"; });
    groupBy("by the letters' shapes (one subject's creative answer):",
            [](const Train& t) { return std::string("ABCDEFGHIJ").find(t.id) != std::string::npos &&
                                        std::string("AEFHI").find(t.id) != std::string::npos
                                     ? "straight-lined label" : "curved-lined label"; });

    std::cout << "  partitions of ten labelled items: " << bell(10)
              << " (Bell number) - that is the space an observer is choosing from.\n";
    std::cout << "  no classification is perfect; every one is relative to the observer.\n";

    /* ---------------------------------------------------------------- 4.2 */
    heading("4.2  Classical categorization: necessary and sufficient properties");

    const std::vector<Person> people = {
        {"Anna", true, 168}, {"Bo", false, 181}, {"Cleo", true, 172}, {"Dev", false, 165}};
    std::cout << "  married: a crisp property, so it forms a category\n";
    for (const Person& p : people)
        std::cout << "    " << std::setw(6) << std::left << p.name
                  << (marriedCategory(p) ? "married" : "not married") << "\n";
    std::cout << "  tall: no crisp boundary, so the category depends on the cut\n";
    for (int cut : {170, 175}) {
        std::cout << "    cut at " << cut << " cm:";
        for (const Person& p : people) if (tallCategory(p, cut)) std::cout << " " << p.name;
        std::cout << "\n";
    }
    std::cout << "  the properties that matter are domain-specific: car colour matters to\n"
                 "  inventory control and not at all to traffic lights.\n";

    heading("4.2  Conceptual clustering: membership by degree, best fit wins");

    const std::vector<Song> songs = {
        {"Track 1", 0.9, 0.1, 0.2}, {"Track 2", 0.2, 0.85, 0.1}, {"Track 3", 0.3, 0.2, 0.8}};
    for (const Song& s : songs)
        std::cout << "    " << s.title << " -> " << bestConcept(s)
                  << "  (love " << s.love << ", protest " << s.protest << ", dance " << s.dance << ")\n";
    std::cout << "  the same machinery applied to the trains: hazardous-cargo degree\n";
    for (const Train& t : trains)
        std::cout << "    " << t.id << " " << std::fixed << std::setprecision(2)
                  << hazardDegree(t) << "  " << (hazardDegree(t) >= 0.5 ? "mostly toxic" : "mostly not toxic") << "\n";

    heading("4.2  Prototype theory: family resemblance to a prototype");

    const Train prototype = {'?', 3, "black", "CRO"};
    std::cout << "  prototype: 3 cars, black wheels, one of each cargo kind\n";
    std::vector<std::pair<double, char>> ranked;
    for (const Train& t : trains) ranked.emplace_back(resemblance(t, prototype), t.id);
    std::sort(ranked.begin(), ranked.end(), std::greater<>());
    for (const auto& r : ranked)
        std::cout << "    " << r.second << " resembles the prototype: "
                  << std::fixed << std::setprecision(2) << r.first << "\n";
    std::cout << "  membership is a matter of sufficient resemblance, not of a definition.\n";

    /* ---------------------------------------------------------------- 4.2 */
    heading("4.2  Classical analysis: the usual sources of candidate objects");

    const std::pair<const char*, const char*> sources[] = {
        {"tangible things", "Train, Track, Sensor"},
        {"roles", "Dispatcher, SignalOperator, Passenger"},
        {"events", "Arrival, Departure, Collision"},
        {"interactions", "Schedule, Handover, Route"}};
    for (const auto& s : sources)
        std::cout << "    " << std::setw(17) << std::left << s.first << s.second << "\n";
    std::cout << "  Ross adds people, places, organisations, concepts and events;\n"
                 "  Coad and Yourdon add structure, other systems, devices, events remembered,\n"
                 "  roles played, locations and organisational units.\n";

    heading("4.2  Behaviour analysis: responsibilities, and CRC cards");

    const std::vector<CrcCard> cards = {
        {"CardReader", {"read the next card", "report a malformed card"}, {"Validator", "Log"}},
        {"Validator", {"check the account number", "reject an unknown card"}, {"AccountStore", "Log"}},
        {"AccountStore", {"apply the delta", "report the new balance"}, {"Validator"}},
        {"Log", {"record every step of the run"}, {}},
    };
    std::cout << "  scenario: apply one update card\n";
    for (const CrcCard& c : cards) {
        std::size_t width = c.klass.size();
        for (const auto& r : c.responsibilities) width = std::max(width, r.size() + 2);
        for (const auto& r : c.collaborators) width = std::max(width, r.size() + 2);
        const std::string bar(static_cast<std::size_t>(width) + 2, '-');
        std::cout << "    +" << bar << "+\n";
        std::cout << "    | " << std::setw(static_cast<int>(width)) << std::left << c.klass << " |\n";
        std::cout << "    | " << std::setw(static_cast<int>(width)) << std::left << "responsibilities" << " |\n";
        for (const auto& r : c.responsibilities)
            std::cout << "    |   " << std::setw(static_cast<int>(width) - 2) << std::left << r << " |\n";
        std::cout << "    | " << std::setw(static_cast<int>(width)) << std::left << "collaborators" << " |\n";
        if (c.collaborators.empty())
            std::cout << "    |   " << std::setw(static_cast<int>(width) - 2) << std::left << "(none)" << " |\n";
        for (const auto& r : c.collaborators)
            std::cout << "    |   " << std::setw(static_cast<int>(width) - 2) << std::left << r << " |\n";
        std::cout << "    +" << bar << "+\n";
    }
    std::cout << "  a scenario that cannot be walked this way is a requirement not yet understood.\n";

    heading("4.2  Abbott's method: underline the nouns and the verbs");

    const std::string scenario =
        "The dispatcher assigns a train to a track. The signal operator locks a switch "
        "before the train enters the platform. A sensor reports the speed.";
    const std::vector<Word> words = tokenize(scenario);
    std::vector<std::string> nounList, verbList;
    for (const Word& w : words) {
        if (w.tag == 'n') nounList.push_back(w.text);
        if (w.tag == 'v') verbList.push_back(w.text);
    }
    std::cout << "  sentence: " << scenario << "\n";
    std::cout << "  nouns -> candidate objects:    ";
    for (const auto& n : nounList) std::cout << n << " ";
    std::cout << "\n  verbs -> candidate operations: ";
    for (const auto& v : verbList) std::cout << v << " ";
    std::cout << "\n  any noun can be verbed and any verb nouned, so the list is a\n"
                 "  starting point and not a design.\n";

    /* ---------------------------------------------------------------- 4.3 */
    heading("4.3  Key abstractions and mechanisms");

    std::cout << "  naming, checked against the chapter's rules:\n";
    const std::pair<const char*, const char*> names[] = {
        {"Sensor", "class"}, {"theSensor", "object"}, {"moveLeft", "modifier"},
        {"isOpen", "selector"}, {"sensor", "class"}, {"Move", "object"},
        {"extentOf", "selector"}, {"Temperature", "modifier"}};
    for (const auto& n : names)
        std::cout << "    " << std::setw(12) << std::left << n.first
                  << std::setw(10) << std::left << n.second << namingVerdict(n.first, n.second) << "\n";

    std::cout << "\n  one requirement, three mechanisms. 'Pushing the accelerator makes the\n"
                 "  engine run faster' is the promise; how it is kept is a design decision.\n";
    const std::vector<std::unique_ptr<Accelerator>> mechanisms = [] {
        std::vector<std::unique_ptr<Accelerator>> v;
        v.push_back(std::make_unique<MechanicalLinkage>());
        v.push_back(std::make_unique<DriveByWire>());
        v.push_back(std::make_unique<GravityFeed>());
        return v;
    }();
    for (const auto& m : mechanisms)
        std::cout << "    " << std::setw(26) << std::left << m->mechanism()
                  << "pedal 0.5 -> " << m->fuelFlow(0.5) << " L/min\n";

    const Priorities choices[] = {
        {5, 2, 3, 1, "cheapest first"},
        {1, 4, 2, 5, "safest first"},
        {2, 2, 5, 1, "easiest to build"}};
    for (const Priorities& p : choices) {
        const Accelerator* best = nullptr;
        double bestScore = -1;
        for (const auto& m : mechanisms) {
            const double s = score(*m, p);
            if (s > bestScore) { bestScore = s; best = m.get(); }
        }
        std::cout << "    priorities (" << p.name << ") choose: " << best->mechanism() << "\n";
    }

    std::cout << "\n  mechanisms sit between idioms and frameworks:\n"
                 << "    idiom     a convention of a language or culture (no underscores in CLOS)\n"
                 << "    mechanism a structure of collaborating objects (MVC, blackboard, dependency)\n"
                 << "    framework a collection of classes exporting services for a domain (JUnit)\n";

    std::cout << "\n  refining an abstraction: ElectricMotor and DieselEngine duplicated the\n"
                 "  same two fields and two operations, so the common part is factored out\n";
    ElectricMotor motor;
    DieselEngine engine;
    motor.horsepower = 120; engine.horsepower = 180;
    std::cout << "    Engine (factored superclass): horsepower, rpm, start(), stop()\n";
    std::cout << "    ElectricMotor : Engine  + voltage " << motor.voltage << "\n";
    std::cout << "    DieselEngine  : Engine  + displacement " << engine.displacement << "\n";
    std::cout << "    motor.start(): "; motor.start();
    std::cout << "    engine.stop():  "; engine.stop();
    std::cout << "  splitting works the same way in reverse: one class with two reasons to\n"
                 "  change becomes two classes, each with one.\n";

    std::cout << "\n" << rule << "\n";
    std::cout << "Classification is the means whereby we order knowledge - and, in\n"
                 "object-oriented design, the means whereby a problem becomes a program.\n";
    return 0;
}
