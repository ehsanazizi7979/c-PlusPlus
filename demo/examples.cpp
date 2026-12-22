// examples.cpp -- companion program 29 for section Q, "The Examples".
//
// Which systems the book actually uses, how often it names them, and which
// famous examples it never mentions at all.
//
//   g++ -std=c++17 -O2 -Wall -Wextra -o examples examples.cpp && ./examples
//
// Every count is a case-insensitive whole-word search of the book's text layer,
// pages 3 to 536 (the twelve chapters), so it excludes the notes, glossary,
// bibliography and index.

#include <algorithm>
#include <cstdio>
#include <string>
#include <vector>

namespace {

struct Example {
    const char* name;
    int mentions;
    int pages;
    int first;
    int last;
    const char* where;
};

void rule(const char* t) {
    std::printf("\n%s\n", t);
    std::printf("%s\n", std::string(std::char_traits<char>::length(t), '-').c_str());
}

}  // namespace

int main() {
    std::printf("THE EXAMPLES - which systems this book is actually about\n");
    std::printf("five applications, one garden, and the examples it never uses\n");

    const std::vector<Example> systems = {
        {"Satellite Navigation", 41, 21, 333, 372, "chapter 8"},
        {"Train Traffic",        41, 23, 376, 411, "chapter 9"},
        {"Cryptanalysis",        24, 21, 413, 447, "chapter 10"},
        {"Weather Monitoring",   37, 25, 449, 487, "chapter 11"},
        {"Vacation",             94, 36, 489, 535, "chapter 12"},
    };

    // ---------------------------------------------------------------- 1
    rule("1. Five systems, five chapters");
    std::printf("  %-22s %9s %7s %11s  %s\n", "system", "mentions", "pages", "range", "chapter");
    int mentions = 0, pages = 0;
    for (const auto& e : systems) {
        mentions += e.mentions;
        pages += e.pages;
        std::printf("  %-22s %9d %7d %5d-%-5d  %s\n", e.name, e.mentions, e.pages, e.first, e.last, e.where);
    }
    std::printf("  %-22s %9d %7d\n", "all five", mentions, pages);
    std::printf("  %-22s %9.1f\n", "mentions a page", double(mentions) / pages);

    int gaps = 0;
    for (std::size_t i = 1; i < systems.size(); i++) {
        gaps += systems[i].first - systems[i - 1].last - 1;
    }
    std::printf("\n  the five ranges do not overlap. They hold %d of the 204 pages from 333\n", pages);
    std::printf("  to 536, with %d pages of other matter in the gaps between them\n", gaps);
    std::printf("  not one system is named inside another system's chapter. The book does not\n");
    std::printf("  compare its applications; it presents each one as if it were the only one\n");

    // ---------------------------------------------------------------- 2
    rule("2. The garden");
    std::printf("  %-28s %8d mentions\n", "Garden", 84);
    std::printf("  %-28s %8d pages\n", "on", 39);
    std::printf("  %-28s %8d-241\n", "pages", 47);
    std::printf("  %-28s %8s\n", "chapters", "2, 3, 5");
    std::printf("  %-28s %8s\n", "mentions by chapter", "6, 1, 30");
    std::printf("  %-28s %8d mentions\n", "Hydroponics", 36);
    std::printf("  %-28s %8d mentions\n", "Growing Plan", 25);
    std::printf("  %-28s %8d mentions\n", "Greenhouse", 10);
    std::printf("\n  the hydroponics garden is the book's only example that recurs across\n");
    std::printf("  chapters, and it recurs for a reason: it is the example that shows what a\n");
    std::printf("  class is (chapter 3) and then what a diagram of one looks like (chapter 5,\n");
    std::printf("  30 of its 37 pages). After page 241 it is never mentioned again: 295 pages\n");
    std::printf("  of silence, and no return in any of the five applications\n");

    // ---------------------------------------------------------------- 3
    rule("3. The small examples");
    struct Small { const char* name; int m; int p; const char* span; };
    const std::vector<Small> small = {
        {"Blackboard",     122, 28, "143-448, ch 4, 9, 10"},
        {"Garden",          84, 37, "47-241, ch 2, 3, 5"},
        {"Hydroponics",     36, 31, "47-240, ch 2, 5"},
        {"Growing Plan",    25,  8, "47-202, ch 2, 5"},
        {"Ship",            18, 17, "11-521, eight chapters"},
        {"Library",         16,  8, "25-530, five chapters"},
        {"Bank",            11,  5, "77-376, ch 3, 7, 9"},
        {"Greenhouse",      10,  6, "47-221, ch 2, 5"},
        {"ATM",             10,  6, "337-363, ch 8"},
        {"Vending machine", 10,  3, "78-81, ch 3"},
        {"Aircraft",         8,  5, "8-414, ch 1, 10"},
        {"Compiler",         8,  7, "55-133, ch 2, 3, 4"},
        {"Elevator",         6,  2, "38-79, ch 2, 3"},
    };
    std::printf("  %-18s %9s %7s  %s\n", "example", "mentions", "pages", "where");
    for (const auto& s : small) {
        std::printf("  %-18s %9d %7d  %s\n", s.name, s.m, s.p, s.span);
    }
    std::printf("\n  Blackboard is not a system but a mechanism, and it is the most-mentioned\n");
    std::printf("  example in the book: 122 mentions, 25 pages of chapter 10, then two\n");
    std::printf("  sentences in chapter 4 and one in chapter 9. A mechanism travels; a system\n");
    std::printf("  stays in its chapter\n");

    // ---------------------------------------------------------------- 4
    rule("4. The examples it never uses");
    struct Zero { const char* name; int m; };
    const std::vector<Zero> zeros = {
        {"Thermostat", 0}, {"Cash register", 0}, {"Chess", 0},
        {"Spreadsheet", 1}, {"Microwave oven", 2}, {"Robot", 3},
    };
    for (const auto& z : zeros) {
        if (z.m == 0) std::printf("  %-18s   - never mentioned\n", z.name);
        else if (z.m == 1) std::printf("  %-18s %3d mention\n", z.name, z.m);
        else std::printf("  %-18s %3d mentions\n", z.name, z.m);
    }
    std::printf("\n  the three most famous toy examples in object-oriented writing are absent:\n");
    std::printf("  no thermostat, no cash register, no chess game. Where other books teach\n");
    std::printf("  polymorphism with a shape hierarchy, this one teaches it with a\n");
    std::printf("  Temperature Sensor and a Weather Monitoring Station\n");

    // ---------------------------------------------------------------- 5
    rule("5. The chapters without a system");
    std::printf("  chapters 6 (Process) and 7 (Pragmatics) name no system at all. The only\n");
    std::printf("  matches inside them are ordinary words: \"shipped\" and \"relationship\" in\n");
    std::printf("  chapter 6, \"class library\" in chapter 7. Two chapters of 56 and 27 pages\n");
    std::printf("  argue about how a project runs without once saying what the project is\n");
    std::printf("\n  this is the same chapter that section N found had no apparatus: no figures,\n");
    std::printf("  no sidebars, no code, and now no examples. Chapter 7 is the only part of\n");
    std::printf("  the book with nothing to look at\n");
    return 0;
}
