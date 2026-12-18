// notation.cpp — companion code for the Chapter 5 (Notation) summary.
//
// The book's chapter is a reference to UML 2.0 notation, not a program, so this file is
// written for the summary rather than copied from the text. It does two of the things the
// chapter asks of a modelling tool:
//
//   1. it holds a small model (packages, elements, dependencies) and checks the model for
//      the two consistency rules the chapter states — dependencies run client -> supplier,
//      and a dependency is only legal when the supplier's visibility permits access;
//   2. it executes the Duration Timer state machine of §5.11 with real guards, entry/exit
//      activities and rejected events.
//
// Build: g++ -std=c++17 -Wall -Wextra -O2 demo/notation.cpp -o demo/notation

#include <algorithm>
#include <iomanip>
#include <iostream>
#include <map>
#include <string>
#include <vector>

namespace {

// ---------------------------------------------------------------- diagram taxonomy

enum class Family { Structure, Behavior, Interaction };

const char* family_name(Family f) {
    switch (f) {
        case Family::Structure:   return "structure";
        case Family::Behavior:    return "behavior";
        case Family::Interaction: return "interaction";
    }
    return "?";
}

struct DiagramKind {
    const char* name;
    Family family;
    const char* question;   // the question this diagram answers, from §5.1
};

const std::vector<DiagramKind>& diagram_kinds() {
    static const std::vector<DiagramKind> kinds = {
        {"package",              Family::Structure,   "what depends on what, and who may see whom?"},
        {"class",                Family::Structure,   "what are the types, and how do they relate?"},
        {"component",            Family::Structure,   "what replaceable parts exist, and what do they promise?"},
        {"deployment",           Family::Structure,   "what runs where?"},
        {"object",               Family::Structure,   "what does this snapshot of instances look like?"},
        {"composite structure",  Family::Structure,   "what is inside this classifier?"},
        {"use case",             Family::Behavior,    "who wants what from the system?"},
        {"activity",             Family::Behavior,    "what is the flow of work?"},
        {"state machine",        Family::Behavior,    "what is it doing, and what makes it change?"},
        {"sequence",             Family::Interaction, "in what order do these objects talk?"},
        {"communication",        Family::Interaction, "the same conversation, laid out as a graph"},
        {"interaction overview", Family::Interaction, "which scenario runs, and when?"},
        {"timing",               Family::Interaction, "how long is it in each state?"},
    };
    return kinds;
}

// ---------------------------------------------------------------- visibility

enum class Vis { Public, Private, Protected, Package };

char vis_symbol(Vis v) {
    switch (v) {
        case Vis::Public:    return '+';
        case Vis::Private:   return '-';
        case Vis::Protected: return '#';
        case Vis::Package:   return '~';
    }
    return '?';
}

const char* vis_name(Vis v) {
    switch (v) {
        case Vis::Public:    return "public";
        case Vis::Private:   return "private";
        case Vis::Protected: return "protected";
        case Vis::Package:   return "package";
    }
    return "?";
}

// ---------------------------------------------------------------- the model

struct Element {
    std::string name;
    std::string package;
    Vis visibility;
};

struct Dependency {
    std::string client;    // package on the tail of the arrow
    std::string supplier;  // package on the head of the arrow
    std::string target;    // element inside the supplier that is being used
    std::string keyword;   // import, access, use, trace ...
};

struct Verdict {
    bool legal;
    std::string reason;
};

class Model {
public:
    void add(Element e) { elements_.push_back(std::move(e)); }
    void depend(Dependency d) { dependencies_.push_back(std::move(d)); }

    const Element* find(const std::string& name) const {
        for (const auto& e : elements_) {
            if (e.name == name) return &e;
        }
        return nullptr;
    }

    // The rule the chapter states: a dependency needs the appropriate visibility.
    // Public works from anywhere; package visibility works only inside the package;
    // private and protected never work for a dependency that crosses a package boundary.
    Verdict check(const Dependency& d) const {
        const Element* target = find(d.target);
        if (target == nullptr) {
            return {false, "no such element: " + d.target};
        }
        if (target->package != d.supplier) {
            return {false, d.target + " is not in package " + d.supplier};
        }
        if (d.client == d.supplier) {
            return {true, "same package, so any visibility is reachable"};
        }
        switch (target->visibility) {
            case Vis::Public:
                return {true, d.target + " is public, so " + d.client + " may depend on it"};
            case Vis::Package:
                return {false, d.target + " is package-visible but " + d.client +
                                   " is in another package"};
            case Vis::Private:
                return {false, d.target + " is private to " + d.supplier};
            case Vis::Protected:
                return {false, d.target + " is protected; a package dependency is not a subclass"};
        }
        return {false, "unknown visibility"};
    }

    void print_elements(std::ostream& out) const {
        std::string package;
        for (const auto& e : elements_) {
            if (e.package != package) {
                package = e.package;
                out << "  package " << package << "\n";
            }
            out << "    " << vis_symbol(e.visibility) << ' ' << std::left << std::setw(20)
                << e.name << vis_name(e.visibility) << "\n";
        }
    }

    const std::vector<Dependency>& dependencies() const { return dependencies_; }

private:
    std::vector<Element> elements_;
    std::vector<Dependency> dependencies_;
};

// ---------------------------------------------------------------- state machine

struct State {
    std::string name;
    std::string entry;  // runs once on entry
    std::string do_activity;
    std::string exit;   // runs once on exit
};

struct Transition {
    std::string from;
    std::string event;
    std::string guard;   // empty means unconditional
    std::string action;
    std::string to;
};

class Machine {
public:
    Machine(std::string initial, std::vector<State> states, std::vector<Transition> transitions)
        : current_(std::move(initial)), states_(std::move(states)), transitions_(std::move(transitions)) {}

    const std::string& current() const { return current_; }

    const State* state(const std::string& name) const {
        for (const auto& s : states_) {
            if (s.name == name) return &s;
        }
        return nullptr;
    }

    // Sends an event. guard_value is what the guard expression evaluates to; transitions
    // without a guard ignore it. Returns true when a transition fired.
    bool send(const std::string& event, bool guard_value) {
        bool event_known = false;
        for (const auto& t : transitions_) {
            if (t.from != current_ || t.event != event) continue;
            event_known = true;
            if (!t.guard.empty() && !guard_value) continue;
            fire(t);
            return true;
        }
        rejected_.push_back(event_known ? event + " (guard " + guard_of(event) + " failed in " +
                                               current_ + ")"
                                        : event + " (no transition from " + current_ + ")");
        return false;
    }

    std::string guard_of(const std::string& event) const {
        for (const auto& t : transitions_) {
            if (t.from == current_ && t.event == event && !t.guard.empty()) return t.guard;
        }
        return "-";
    }

    void print_table(std::ostream& out) const {
        out << "  " << std::left << std::setw(14) << "from" << std::setw(12) << "event"
            << std::setw(26) << "guard" << "to\n";
        for (const auto& t : transitions_) {
            out << "  " << std::setw(14) << t.from << std::setw(12) << t.event
                << std::setw(26) << (t.guard.empty() ? "-" : t.guard) << t.to << "\n";
        }
    }

private:
    void fire(const Transition& t) {
        if (const State* s = state(current_)) {
            if (!s->exit.empty()) std::cout << "      exit  " << current_ << " / " << s->exit << "\n";
        }
        if (!t.action.empty()) std::cout << "      action / " << t.action << "\n";
        current_ = t.to;
        if (const State* s = state(current_)) {
            if (!s->entry.empty()) std::cout << "      entry " << current_ << " / " << s->entry << "\n";
            if (!s->do_activity.empty())
                std::cout << "      do    " << current_ << " / " << s->do_activity << "\n";
        }
        history_.push_back(t.from + " --" + t.event + "--> " + t.to);
    }

public:
    const std::vector<std::string>& history() const { return history_; }
    const std::vector<std::string>& rejected() const { return rejected_; }

private:
    std::string current_;
    std::vector<State> states_;
    std::vector<Transition> transitions_;
    std::vector<std::string> history_;
    std::vector<std::string> rejected_;
};

void rule(const char* title) {
    std::cout << "\n" << title << "\n"
              << std::string(std::string(title).size(), '=') << "\n";
}

}  // namespace

int main() {
    std::cout << "Chapter 5 — Notation: model checks and the Duration Timer\n";

    // ---- 1. the taxonomy -------------------------------------------------------------
    rule("1. Diagram taxonomy (Figure 5-1)");
    int structure = 0, behavior = 0, interaction = 0;
    for (const auto& k : diagram_kinds()) {
        std::cout << "  " << std::left << std::setw(22) << k.name << std::setw(13)
                  << family_name(k.family) << k.question << "\n";
        switch (k.family) {
            case Family::Structure:   ++structure; break;
            case Family::Behavior:    ++behavior; break;
            case Family::Interaction: ++interaction; break;
        }
    }
    // interaction diagrams are behaviour diagrams with objects and messages, so they count twice
    std::cout << "\n  structure diagrams : " << structure << "\n"
              << "  behavior diagrams  : " << behavior + interaction
              << " (of which " << interaction << " are interaction diagrams)\n"
              << "  total              : " << diagram_kinds().size() << "\n";

    // ---- 2. the model ---------------------------------------------------------------
    rule("2. A small model of the Hydroponics Gardening System");
    Model model;
    model.add({"GardeningPlan",   "Planning",  Vis::Public});
    model.add({"PlantingPlan",    "Planning",  Vis::Public});
    model.add({"PlanAnalyst",     "Planning",  Vis::Private});
    model.add({"CropEncyclopedia", "CropTypes", Vis::Public});
    model.add({"Crop",            "CropTypes", Vis::Public});
    model.add({"ScientificName",  "CropTypes", Vis::Package});
    model.add({"CropCatalog",     "CropTypes", Vis::Private});
    model.print_elements(std::cout);

    model.depend({"Planning", "CropTypes", "CropEncyclopedia", "use"});
    model.depend({"Planning", "CropTypes", "Crop", "use"});
    model.depend({"Planning", "CropTypes", "ScientificName", "import"});
    model.depend({"Planning", "CropTypes", "CropCatalog", "access"});
    model.depend({"Planning", "Planning", "PlanAnalyst", "use"});

    rule("3. Consistency check: client -> supplier and the supplier's visibility");
    int illegal = 0;
    for (const auto& d : model.dependencies()) {
        const Verdict v = model.check(d);
        if (!v.legal) ++illegal;
        const std::string arrow = d.client + " -" + d.keyword + "-> " + d.target;
        std::cout << "  " << std::left << std::setw(9) << (v.legal ? "legal" : "ILLEGAL")
                  << std::setw(38) << arrow << v.reason << "\n";
    }
    std::cout << "\n  " << illegal << " of " << model.dependencies().size()
              << " dependencies violate the visibility rule.\n";

    // ---- 3. the Duration Timer state machine -----------------------------------------
    rule("4. The Duration Timer state machine (Figures 5-52 to 5-57)");
    const std::vector<State> states = {
        {"Initializing", "", "", ""},
        {"Timing", "start timer", "measure duration", "stop timer"},
        {"Paused", "", "", ""},
        {"Stopped", "", "", ""},
    };
    const std::vector<Transition> transitions = {
        {"Initializing", "initialize", "", "", "Timing"},
        {"Timing", "pause", "", "", "Paused"},
        {"Paused", "resume", "", "", "Timing"},
        {"Timing", "timerDone", "startTime > 0", "", "Stopped"},
    };
    Machine timer{"Initializing", states, transitions};
    timer.print_table(std::cout);

    rule("5. Firing events");
    auto step = [&timer](const std::string& event, bool guard) {
        std::cout << "  send " << event << " [guard=" << (guard ? "true" : "false") << "]"
                  << " from " << timer.current() << "\n";
        if (!timer.send(event, guard)) {
            std::cout << "      rejected: no transition accepts this event here\n";
        }
        std::cout << "      ==> " << timer.current() << "\n";
    };
    step("initialize", true);
    step("pause", true);
    step("resume", true);
    step("timerDone", false);   // guard fails: the machine must not leave Timing
    step("timerDone", true);    // guard holds: completion
    step("resume", true);       // no transition from a stop state

    rule("6. What the machine recorded");
    for (std::size_t i = 0; i < timer.history().size(); ++i) {
        std::cout << "  " << i + 1 << ". " << timer.history()[i] << "\n";
    }
    std::cout << "  rejected events: " << timer.rejected().size() << "\n";
    for (const auto& r : timer.rejected()) std::cout << "    - " << r << "\n";
    std::cout << "  final state: " << timer.current() << "\n";

    std::cout << "\nA diagram that cannot be checked is a drawing. The checks above are the ones\n"
                 "the chapter says tools exist to perform: consistency, constraints, completeness.\n";
    return illegal == 2 ? 0 : 1;
}
