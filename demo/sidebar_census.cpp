// sidebar_census.cpp — companion program for The Sidebars (§ I)
//
// Nineteen boxed asides, 7,590 words. This program counts them by chapter,
// ranks them by length, and — the point of the whole section — checks each one
// against the book's index, which cites sixteen of the nineteen pages and
// flattens every one of them into a single locator.
//
// Build: g++ -std=c++17 -O2 -Wall -Wextra -o sidebar_census sidebar_census.cpp
// Run:   ./sidebar_census

#include <algorithm>
#include <cstdio>
#include <iomanip>
#include <iostream>
#include <string>
#include <vector>

namespace {

struct Sidebar {
    int chapter;
    std::string title;
    int page;
    int words;
    bool indexed;   // does the index cite this page?
};

const std::vector<Sidebar> SIDEBARS = {
    {1,  "Categories of Analysis and Design Methods", 21, 762, true},
    {2,  "Foundations—The Object Model", 39, 821, true},
    {2,  "Separation of Concerns", 52, 125, true},
    {3,  "Visibility and Friendship", 95, 186, true},
    {3,  "Invoking a Method", 104, 1040, false},
    {4,  "A Problem of Classification", 128, 340, true},
    {5,  "Refinement of Class Relationships", 204, 157, true},
    {5,  "Scripts", 209, 88, true},
    {6,  "Post-Transition Software Evolution and Maintenance", 258, 531, false},
    {6,  "Prototyping in the Software Development Process", 260, 448, true},
    {6,  "Phases in Agile Methods", 267, 198, true},
    {6,  "Analysis and Design and Iterative Development", 269, 260, true},
    {6,  "Documenting the Software Architecture", 278, 954, false},
    {8,  "An Introduction to the Global Positioning System", 335, 440, true},
    {8,  "Creating Architectural Descriptions", 349, 205, true},
    {8,  "Allocation of Functionality", 353, 269, true},
    {8,  "Similar Architectural Analysis Techniques", 365, 128, true},
    {9,  "Interaction Overview Diagram", 388, 118, true},
    {12, "Client State Management", 499, 520, true},
};

std::string bar(int n, int peak) {
    return std::string(static_cast<size_t>(n * 30 / peak), '#');
}

std::string pct(int n, int total) {
    char buf[16];
    std::snprintf(buf, sizeof buf, "%.1f%%", 100.0 * n / total);
    return std::string(buf);
}

void rule(const std::string& title) {
    std::cout << "\n" << title << "\n" << std::string(title.size(), '-') << "\n";
}

} // namespace

int main() {
    std::cout << "SIDEBAR CENSUS — the 19 boxed asides of Booch et al., OOAD with Applications\n";
    std::cout << "Pages 21-499, 7,590 words, set in the book's sans-serif face and boxed\n";

    int words = 0;
    for (const auto& s : SIDEBARS) words += s.words;

    rule("1. The whole");
    std::cout << "  sidebars          " << SIDEBARS.size() << "\n";
    std::cout << "  words             " << words << "\n";
    std::cout << "  mean length       " << words / static_cast<int>(SIDEBARS.size()) << " words\n";
    std::cout << "  chapters with any 9 of 12 (none in 7, 10, 11)\n";

    rule("2. By chapter");
    for (int ch = 1; ch <= 12; ++ch) {
        int n = 0, w = 0;
        for (const auto& s : SIDEBARS) if (s.chapter == ch) { ++n; w += s.words; }
        std::cout << "  Chapter " << std::setw(3) << std::left << ch << std::right
                  << std::setw(4) << n << " sidebars" << std::setw(7) << w << " words  "
                  << pct(w, words) << "  " << bar(w, 2391) << "\n";
    }
    std::cout << "  Chapter 6 holds five of the nineteen and 2,391 words - 31.5% of every aside in\n"
                 "  the book - on 56 pages with only three numbered sections\n";

    rule("3. Ranked by length");
    std::vector<Sidebar> sorted = SIDEBARS;
    std::sort(sorted.begin(), sorted.end(),
              [](const Sidebar& a, const Sidebar& b) { return a.words > b.words; });
    for (const auto& s : sorted) {
        std::cout << "  " << std::setw(5) << s.words << "  Ch " << std::setw(3) << std::left << s.chapter
                  << std::right << "p." << std::setw(4) << s.page << " " << std::left
                  << std::setw(52) << s.title.substr(0, 50) << std::right << "\n";
    }
    std::cout << "  the range is 88 words (Scripts) to 1,040 (Invoking a Method): a factor of twelve\n";

    rule("4. The index, checked against every sidebar");
    int indexed = 0;
    for (const auto& s : SIDEBARS) if (s.indexed) ++indexed;
    std::cout << "  sidebars on a page the index cites   " << indexed << " of " << SIDEBARS.size() << "\n";
    std::cout << "  sidebars the index never reaches:    ";
    bool first = true;
    for (const auto& s : SIDEBARS) {
        if (s.indexed) continue;
        std::cout << (first ? "" : ", ") << "p." << s.page;
        first = false;
    }
    std::cout << "\n";
    for (const auto& s : SIDEBARS) {
        if (s.indexed) continue;
        std::cout << "    p." << s.page << "  " << s.words << " words  " << s.title << "\n";
    }
    std::cout << "  the three it misses are three of the four longest asides (1,040, 954 and 531\n"
                 "  words); dispatch is filed under \"Method-dispatch algorithm, 105-6\", which starts\n"
                 "  on the page after the sidebar\n";

    rule("5. What a sidebar cannot say");
    std::cout << "  The index can send a reader to page 499, where Client State Management runs for\n"
                 "  520 words in a box set in a different typeface - and it cannot say so. A locator\n"
                 "  is one number; a sidebar is a form. Nothing in the apparatus records that the\n"
                 "  page holds an aside, which is why this section had to quote all nineteen.\n";
    return 0;
}
