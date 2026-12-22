// process.cpp — companion code for the Chapter 6 (Process) summary.
//
// Chapter 6 is prose about process — no listings — so this program is written for the
// summary. It turns three of the chapter's tables into things you can run:
//
//   1. §6.1  the agile / plan-driven continuum of Table 6-1, scored from project traits;
//   2. §6.2  the macro process: eight iterations across four phases, each phase's
//            discipline mix from Figure 6-3, gates assessed as the chapter defines them,
//            and the rate-of-change-of-interfaces measure used to judge Elaboration;
//   3. §6.3  the micro process: four activities at two levels of abstraction, producing
//            the elements of Table 6-2, plus the responsibility and relationship
//            checkpoints the chapter lists.
//
// Build: g++ -std=c++17 -Wall -Wextra -O2 demo/process.cpp -o demo/process

#include <algorithm>
#include <iomanip>
#include <iostream>
#include <numeric>
#include <string>
#include <vector>

namespace {

// ------------------------------------------------------------------ §6.1 continuum

struct Trait {
    std::string name;
    int value;      // 0 = agile end, 100 = plan-driven end
    std::string note;
};

std::string band_of(int score) {
    if (score < 25) return "strongly agile";
    if (score < 45) return "agile-leaning";
    if (score <= 55) return "balanced: agile framework, plan-driven techniques";
    if (score <= 75) return "plan-driven-leaning";
    return "strongly plan-driven";
}

std::string framework_of(int score) {
    if (score < 45) return "XP or SCRUM as the guiding framework";
    if (score <= 55) return "an iterative RUP-style framework with lightweight ceremonies";
    return "RUP as the guiding framework, with prototyping to keep room for invention";
}

void continuum() {
    std::cout << "1. Placing the project on the process continuum (Table 6-1)\n";
    std::cout << "===========================================================\n";
    const std::vector<Trait> traits = {
        {"team size (5-10 people)", 10, "small, co-located, in-house"},
        {"requirement stability", 70, "requirements fairly stable, determinable in advance"},
        {"technical novelty", 30, "new system with unknowns, but a familiar domain"},
        {"geography", 80, "two sites, one outsourced component"},
        {"contract and liability", 60, "fixed-price contract with acceptance criteria"},
        {"safety and reliability", 20, "no safety-critical functions in this release"},
        {"customer availability", 15, "customer representative sits with the team"},
    };
    int total = 0, weight = 0;
    for (const auto& t : traits) {
        std::cout << "  " << std::left << std::setw(26) << t.name << std::setw(5) << t.value
                  << t.note << "\n";
        total += t.value;
        weight += 1;
    }
    const int score = total / weight;
    std::cout << "\n  continuum position : " << score << " / 100  (" << band_of(score) << ")\n"
              << "  starting framework : " << framework_of(score) << "\n"
              << "  next move          : borrow techniques from the other end until the balance\n"
              << "                       matches the traits above, then let risk decide the rest\n";
}

// ------------------------------------------------------------------ §6.2 macro process

enum class Phase { Inception, Elaboration, Construction, Transition };

const char* phase_name(Phase p) {
    switch (p) {
        case Phase::Inception:    return "Inception";
        case Phase::Elaboration:  return "Elaboration";
        case Phase::Construction: return "Construction";
        case Phase::Transition:   return "Transition";
    }
    return "?";
}

struct Mix {          // relative effort per discipline, from Figure 6-3
    int requirements, analysis_design, implementation, test, deployment;
};

Mix mix_for(Phase p) {
    switch (p) {
        case Phase::Inception:    return {50, 20, 10, 5, 15};
        case Phase::Elaboration:  return {10, 55, 20, 10, 5};
        case Phase::Construction: return {5, 15, 50, 25, 5};
        case Phase::Transition:   return {0, 5, 15, 25, 55};
    }
    return {0, 0, 0, 0, 0};
}

struct Iteration {
    std::string id;
    Phase phase;
    int interface_change;   // percent of key interfaces changed during the iteration
    std::string milestone;  // empty when this iteration closes no gate
};

const std::vector<Iteration>& iterations() {
    static const std::vector<Iteration> list = {
        {"I1",    Phase::Inception,     9, "Scope is understood"},
        {"E1",    Phase::Elaboration,  44, ""},
        {"E2",    Phase::Elaboration,  15, "Architecture is stable"},
        {"C1",    Phase::Construction,  7, ""},
        {"C2",    Phase::Construction,  4, ""},
        {"C3",    Phase::Construction,  2, "System is ready for end-user testing"},
        {"T1",    Phase::Transition,    1, ""},
        {"T1+m",  Phase::Transition,    0, "System is ready to be deployed"},
    };
    return list;
}

void bar(int pct, int width = 24) {
    const int filled = (pct * width + 50) / 100;
    std::cout << std::string(filled, '#') << std::string(width - filled, '.');
}

void macro_process() {
    std::cout << "\n2. Macro process: eight iterations, four gates\n";
    std::cout << "==============================================\n";
    for (const auto& it : iterations()) {
        const Mix m = mix_for(it.phase);
        std::cout << "  " << std::left << std::setw(6) << it.id << std::setw(14)
                  << phase_name(it.phase) << "interfaces changed " << std::setw(3)
                  << it.interface_change << "%\n";
        std::cout << "      requirements    "; bar(m.requirements);   std::cout << " " << m.requirements << "%\n";
        std::cout << "      analysis/design "; bar(m.analysis_design); std::cout << " " << m.analysis_design << "%\n";
        std::cout << "      implementation  "; bar(m.implementation);  std::cout << " " << m.implementation << "%\n";
        std::cout << "      test            "; bar(m.test);            std::cout << " " << m.test << "%\n";
        std::cout << "      deployment      "; bar(m.deployment);      std::cout << " " << m.deployment << "%\n";
        if (!it.milestone.empty()) {
            std::cout << "      >> gate assessed: " << it.milestone << "\n";
            if (it.milestone == "Architecture is stable") {
                const auto& all = iterations();
                int first = 0, second = 0;
                for (const auto& x : all) {
                    if (x.phase != Phase::Elaboration) continue;
                    if (first == 0) first = x.interface_change;
                    else second = x.interface_change;
                }
                std::cout << "         key interfaces changed " << first << "% in E1 and "
                          << second << "% in E2: the rate is falling and the remaining\n"
                          << "         changes are local, which is what this gate actually measures\n";
            }
        }
    }
    std::cout << "\n  Holding the milestone criteria fixed and letting the date move is the\n"
                 "  chapter's rule; a gate declared on the calendar is not a gate.\n";
}

// ------------------------------------------------------------------ §6.3 micro process

struct Activity {
    std::string name;
    std::string product;
    std::string elements;
};

void micro_process() {
    std::cout << "\n3. Micro process: four activities at two levels of abstraction\n";
    std::cout << "==============================================================\n";

    const std::vector<std::pair<std::string, std::vector<Activity>>> levels = {
        {"architectural level", {
            {"identify elements", "analysis/design model",
             "4 key abstractions, 3 architectural partitions, 5 analysis mechanisms"},
            {"define collaborations", "realizations",
             "6 realizations: 4 primary scenarios, 2 secondary"},
            {"define relationships", "relationships in the model",
             "9 associations, 2 aggregations, 3 dependencies"},
            {"detail semantics", "refined model",
             "14 responsibilities, 8 attributes, 5 design mechanisms"},
        }},
        {"component level", {
            {"identify elements", "analysis/design model",
             "7 analysis classes refined into 6 design classes"},
            {"define collaborations", "realizations",
             "9 realizations of the component's responsibilities"},
            {"define relationships", "relationships in the model",
             "11 associations, 3 compositions, 4 dependencies"},
            {"detail semantics", "refined model",
             "23 operations with signatures, 19 attributes"},
        }},
    };

    for (const auto& level : levels) {
        std::cout << "  level: " << level.first << "\n";
        for (const auto& a : level.second) {
            std::cout << "    " << std::left << std::setw(24) << a.name << a.product << "\n"
                      << "      " << a.elements << "\n";
        }
    }

    // the chapter's checkpoints, applied to one small set of elements
    struct Element { std::string name; std::vector<std::string> responsibilities; };
    const std::vector<Element> elements = {
        {"WateringController", {"schedule watering", "open valve", "close valve"}},
        {"Valve",              {"open valve", "close valve"}},
        {"TankSensor",         {"report level"}},
    };
    std::cout << "\n  checkpoints (responsibility balance and duplication)\n";
    bool problems = false;
    for (std::size_t i = 0; i < elements.size(); ++i) {
        const std::size_t n = elements[i].responsibilities.size();
        std::cout << "    " << std::left << std::setw(20) << elements[i].name << n << " "
                  << (n == 1 ? "responsibility" : "responsibilities") << "\n";
    }
    for (std::size_t i = 0; i < elements.size(); ++i) {
        for (std::size_t j = i + 1; j < elements.size(); ++j) {
            int shared = 0;
            for (const auto& a : elements[i].responsibilities) {
                if (std::find(elements[j].responsibilities.begin(),
                              elements[j].responsibilities.end(), a) !=
                    elements[j].responsibilities.end()) {
                    ++shared;
                    std::cout << "    duplicate responsibility: \"" << a << "\" in "
                              << elements[i].name << " and " << elements[j].name << "\n";
                    problems = true;
                }
            }
            (void)shared;
        }
    }

    // "if there is collaboration, there must be a relationship"
    const std::vector<std::pair<std::string, std::string>> collaborations = {
        {"WateringController", "Valve"}, {"WateringController", "TankSensor"}};
    const std::vector<std::pair<std::string, std::string>> relationships = {
        {"WateringController", "Valve"}};
    std::cout << "\n  collaboration/relationship consistency\n";
    for (const auto& c : collaborations) {
        const bool found = std::find(relationships.begin(), relationships.end(), c) !=
                           relationships.end();
        std::cout << "    " << std::left << std::setw(22) << c.first << "collaborates with "
                  << std::setw(14) << c.second
                  << (found ? "relationship present" : "NO RELATIONSHIP - defect") << "\n";
        if (!found) problems = true;
    }
    std::cout << "\n  verdict: " << (problems ? "the model has defects to fix before the next level"
                                             : "the model passes the chapter's checkpoints")
              << "\n";
    std::cout << "  (both findings above are deliberate: they are the defects section 6.3 names,\n"
                 "   and the point of the checkpoints is to catch them here rather than in code)\n";
}

}  // namespace

int main() {
    std::cout << "Chapter 6 — Process: the continuum, the macro process, the micro process\n\n";
    continuum();
    macro_process();
    micro_process();
    std::cout << "\nA process is a recipe, not a religion: configure it, measure it, and improve it\n"
                 "after every iteration.\n";
    return 0;
}
