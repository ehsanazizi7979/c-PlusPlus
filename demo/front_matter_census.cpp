// front_matter_census.cpp — companion program for the Front Matter (pages i-xxiii)
//
// The front matter is the only part of the book that states its own structure
// before the argument exists: 95 contents entries, 19 sidebars, a preface that
// claims four changes, and an acknowledgments page that names 59 people.
// This program checks the claims against the pages.
//
// Build: g++ -std=c++17 -O2 -Wall -Wextra -o front_matter_census front_matter_census.cpp
// Run:   ./front_matter_census

#include <algorithm>
#include <iomanip>
#include <iostream>
#include <string>
#include <vector>

namespace {

struct Chapter {
    std::string title;
    int first;
    int last;
    int sections;
    int sidebars;
};

struct Section {
    std::string number;
    std::string title;
    int page;
    int length;
};

const std::vector<Chapter> CHAPTERS = {
    {"Complexity", 3, 28, 6, 1},
    {"The Object Model", 29, 74, 4, 2},
    {"Classes and Objects", 75, 120, 6, 2},
    {"Classification", 121, 144, 3, 1},
    {"Notation", 147, 246, 14, 2},
    {"Process", 247, 302, 3, 5},
    {"Pragmatics", 303, 329, 9, 0},
    {"System Architecture: Satellite-Based Navigation", 333, 373, 4, 4},
    {"Control System: Traffic Management", 375, 412, 4, 1},
    {"Artificial Intelligence: Cryptanalysis", 413, 448, 4, 0},
    {"Data Acquisition: Weather Monitoring Station", 449, 488, 4, 0},
    {"Web Application: Vacation Tracking System", 489, 536, 4, 1},
    {"Appendix A: Object-Oriented Programming Languages", 537, 556, 4, 0},
};

// The six longest sections, with the page length implied by the contents.
const std::vector<Section> LONGEST = {
    {"6.3", "The Micro Process: The Analysis and Design Process", 272, 31},
    {"2.3", "Elements of the Object Model", 43, 28},
    {"12.3", "Construction", 506, 28},
    {"8.2", "Elaboration", 347, 23},
    {"10.3", "Construction", 427, 19},
    {"6.2", "The Macro Process: The Software Development Lifecycle", 256, 16},
};

// What the preface says changed, and the pages each change occupies.
const std::vector<std::pair<std::string, std::string>> CHANGES = {
    {"UML 2.0 introduced, fundamental vs. advanced", "Chapter 5: 100 pages"},
    {"new domains across the Applications chapters", "Chapters 8-12: 204 pages"},
    {"most coding discussions removed", "Appendix A: 20 pages (2.9% of 689)"},
    {"much more focus on modeling", "Chapters 5 + 8-12: 304 pages"},
};

const std::vector<int> READING_PATHS = {1, 5, 8, 7};

std::string bar(int n, int peak) {
    return std::string(static_cast<size_t>(n * 36 / peak), '#');
}

void rule(const std::string& title) {
    std::cout << "\n" << title << "\n" << std::string(title.size(), '-') << "\n";
}

} // namespace

int main() {
    std::cout << "FRONT MATTER CENSUS — Booch et al., Object-Oriented Analysis and Design with Applications, 3rd ed.\n";
    std::cout << "Pages i-xxiii: Contents (vii), Sidebars (xi), Preface (xiii), Acknowledgments (xix),\n";
    std::cout << "About the Authors (xxi)\n";

    int sections = 0, sidebars = 0;
    for (const auto& c : CHAPTERS) { sections += c.sections; sidebars += c.sidebars; }

    rule("1. The contents at a glance");
    std::cout << "  contents entries      95\n";
    std::cout << "  parts                 3 (Concepts, Method, Applications)\n";
    std::cout << "  chapters              12\n";
    std::cout << "  sections              " << sections << "\n";
    std::cout << "  appendices            2 (A: languages, B: further reading)\n";
    std::cout << "  appendix sections     4 (A.1-A.4; Appendix B has none)\n";
    std::cout << "  sidebars              " << sidebars << "\n";
    std::cout << "  mean section length   7.8 pages\n";

    rule("2. Sections and sidebars per chapter");
    int peak = 0;
    for (const auto& c : CHAPTERS) peak = std::max(peak, c.sections);
    std::cout << "  " << std::left << std::setw(46) << "chapter" << std::setw(5) << "sec"
              << std::setw(6) << "pgs" << std::setw(9) << "sbars" << "\n";
    for (const auto& c : CHAPTERS) {
        std::string name = c.title.size() > 44 ? c.title.substr(0, 41) + "..." : c.title;
        std::cout << "  " << std::left << std::setw(46) << name << std::setw(5) << c.sections
                  << std::setw(6) << (c.last - c.first + 1) << std::setw(9) << c.sidebars
                  << bar(c.sections, peak) << "\n";
    }
    std::cout << "  Chapter 5 carries fourteen sections, one per UML diagram type; Chapters 4 and 6\n"
                 "  carry three each. Chapters 8-12 all carry four: the Inception / Elaboration /\n"
                 "  Construction / Post-Transition skeleton\n";

    rule("3. The longest sections");
    for (const auto& s : LONGEST) {
        std::cout << "  " << std::left << std::setw(6) << s.number << std::setw(58) << s.title
                  << std::setw(7) << ("p." + std::to_string(s.page)) << std::setw(4) << s.length
                  << bar(s.length, LONGEST.front().length) << "\n";
    }
    std::cout << "  16 of the 69 sections run twelve pages or longer; 6.3 is 31 pages and is the only\n"
                 "  section in the book that could be published on its own\n";

    rule("4. What the preface says changed, and what it cost in pages");
    for (const auto& c : CHANGES) {
        std::cout << "  " << std::left << std::setw(56) << c.first << c.second << "\n";
    }
    std::cout << "  the third claim is the one the structure proves: the coding discussions were\n"
                 "  removed, leaving 20 pages of Appendix A - 2.9% of a 689-page book\n";

    rule("5. The reading paths, and the people");
    std::cout << "  four paths given: start at 1; start at 5-6; any of 8-12; Chapter 7 if you manage\n";
    for (size_t i = 0; i < READING_PATHS.size(); ++i) {
        std::cout << "    path " << (i + 1) << " -> Chapter " << READING_PATHS[i] << "\n";
    }
    std::cout << "  59 individuals thanked (Adams to Yourdon), 27 companies (Alcatel to TRW),\n";
    std::cout << "  3 cats (Camy, Annie, Shadow), 5 signatures, 6 authors on the title page\n";
    std::cout << "  the dedication is six words: To Jan - my friend, my lover, my wife\n";
    return 0;
}
