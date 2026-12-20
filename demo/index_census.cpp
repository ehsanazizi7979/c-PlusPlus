// index_census.cpp — companion program for the Index (book pages 677-691)
//
// The index is the one part of the book that is already a data structure:
// headings, subheadings, and page references carrying an f (figure), t (table)
// or n (note) suffix. This program counts it.
//
// Build: g++ -std=c++17 -O2 -Wall -Wextra -o index_census index_census.cpp
// Run:   ./index_census

#include <algorithm>
#include <iomanip>
#include <iostream>
#include <string>
#include <vector>

namespace {

struct Letter { char ch; int heads; int subs; };

struct Chapter {
    std::string name;
    int first;
    int last;
    int refs;
};

struct PageHit { int page; int hits; };

// Census of the fifteen printed pages.
const std::vector<Letter> LETTERS = {
    {'A', 35, 70}, {'B', 16, 13}, {'C', 62, 102}, {'D', 44, 71},
    {'E', 17, 28}, {'F', 21, 3},  {'G', 5, 0},    {'H', 8, 19},
    {'I', 28, 36}, {'J', 7, 0},   {'K', 2, 13},   {'L', 11, 7},
    {'M', 30, 47}, {'N', 7, 4},   {'O', 22, 64},  {'P', 54, 64},
    {'Q', 2, 0},   {'R', 16, 18}, {'S', 64, 80},  {'T', 23, 41},
    {'U', 8, 27},  {'V', 6, 27},  {'W', 5, 26},   {'X', 1, 0},
    {'Z', 1, 0},
};

const std::vector<Chapter> CHAPTERS = {
    {"Chapter 1", 3, 28, 156},    {"Chapter 2", 29, 74, 215},
    {"Chapter 3", 75, 120, 180},  {"Chapter 4", 121, 144, 41},
    {"Chapter 5", 147, 246, 165}, {"Chapter 6", 247, 302, 91},
    {"Chapter 7", 303, 329, 28},  {"Chapter 8", 333, 373, 45},
    {"Chapter 9", 375, 412, 33},  {"Chapter 10", 413, 448, 27},
    {"Chapter 11", 449, 488, 26}, {"Chapter 12", 489, 536, 76},
    {"Appendix A", 537, 556, 11},{"Appendix B", 557, 565, 0},
    {"Notes", 567, 590, 0},       {"Glossary", 591, 602, 0},
    {"Bibliography", 603, 675, 0},
};

const std::vector<PageHit> BUSIEST = {
    {66, 14}, {98, 13}, {21, 12}, {46, 11}, {91, 11}, {35, 11},
    {36, 11}, {10, 10}, {17, 10}, {89, 10}, {101, 9}, {5, 9},
};

const int TOTAL_HEADS = 495;
const int TOTAL_SUBS = 760;
const int TOTAL_REFS = 1096;
const int DISTINCT_PAGES = 345;
const int FIG_REFS = 143;
const int TAB_REFS = 21;
const int NOTE_REFS = 4;
const int SEE_REFS = 23;

std::string bar(int n, int peak) {
    return std::string(static_cast<size_t>(n * 40 / peak), '#');
}

void rule(const std::string& title) {
    std::cout << "\n" << title << "\n" << std::string(title.size(), '-') << "\n";
}

} // namespace

int main() {
    std::cout << "INDEX CENSUS — Booch, Object-Oriented Analysis and Design with Applications, 3rd ed.\n";
    std::cout << "Book pages 677-691 (fifteen pages, two columns, 1255 lines)\n";

    rule("1. The index at a glance");
    std::cout << "  headings              " << TOTAL_HEADS << "\n";
    std::cout << "  subheadings           " << TOTAL_SUBS << "\n";
    std::cout << "  index lines           " << TOTAL_HEADS + TOTAL_SUBS << "\n";
    std::cout << "  page references       " << TOTAL_REFS << "\n";
    std::cout << "  distinct pages cited  " << DISTINCT_PAGES << " of the 543 in range 4-546\n";
    std::cout << "  figures (f)           " << FIG_REFS << "\n";
    std::cout << "  tables (t)            " << TAB_REFS << "\n";
    std::cout << "  notes (n)             " << NOTE_REFS << "\n";
    std::cout << "  \"See\" references      " << SEE_REFS << "\n";

    rule("2. Entries per letter (25 letters - there is no Y)");
    std::vector<Letter> sorted = LETTERS;
    std::sort(sorted.begin(), sorted.end(),
              [](const Letter& a, const Letter& b) { return a.heads > b.heads; });
    const int peak = sorted.front().heads;
    for (const auto& l : sorted) {
        std::cout << "  " << l.ch << " " << std::setw(4) << l.heads << "  "
                  << std::left << std::setw(41) << bar(l.heads, peak) << std::right;
        if (l.subs) std::cout << " +" << l.subs << " subs";
        std::cout << "\n";
    }
    int heads = 0, subs = 0;
    for (const auto& l : sorted) { heads += l.heads; subs += l.subs; }
    std::cout << "  ---- " << heads << " headings and " << subs << " subheadings on 25 letters\n";
    std::cout << "  S (64) and C (62) carry a quarter of the headings; G, J, Q, X and Z have\n"
                 "  five or fewer, and X and Z have one each with no subheadings at all\n";

    rule("3. Where the index points: references per page of text");
    std::vector<size_t> order(CHAPTERS.size());
    for (size_t i = 0; i < order.size(); ++i) order[i] = i;
    auto density = [](const Chapter& c) {
        return double(c.refs) / (c.last - c.first + 1);
    };
    std::sort(order.begin(), order.end(), [&](size_t a, size_t b) {
        return density(CHAPTERS[a]) > density(CHAPTERS[b]);
    });
    std::cout << "  " << std::left << std::setw(14) << "section" << std::setw(9) << "refs"
              << std::setw(8) << "pages" << "refs/page\n";
    for (size_t i : order) {
        const auto& c = CHAPTERS[i];
        std::cout << "  " << std::left << std::setw(14) << c.name << std::setw(9) << c.refs
                  << std::setw(8) << (c.last - c.first + 1) << std::fixed << std::setprecision(2)
                  << density(c) << "\n";
    }
    std::cout << "  the index never points past page 546: Appendix B, the Notes, the Glossary\n"
                 "  and the Bibliography are not indexed at all\n";

    rule("4. The busiest pages");
    for (const auto& b : BUSIEST) {
        std::cout << "  p. " << std::setw(4) << b.page << " " << std::setw(3) << b.hits << "  "
                  << bar(b.hits, BUSIEST.front().hits) << "\n";
    }
    std::cout << "  page 66 carries the most: fourteen lines - Static typing, Strong typing,\n"
                 "  Weak typing, Late binding, Polymorphism, Monomorphism - the two pages where\n"
                 "  the book sets out typing and binding, and every shade of each is indexed\n";

    rule("5. What the index cannot say");
    std::cout << "  The index answers \"where is this word discussed\" and nothing else. It cannot\n"
                 "  say what an entry means, which of its pages is the defining one, or whether a\n"
                 "  reference is a passing mention or a whole section. Every one of the twelve\n"
                 "  chapters is cited more densely than either appendix; Appendix B, which turns\n"
                 "  the bibliography into a citation scheme, is cited zero times. The apparatus\n"
                 "  that tells you what the book means is not itself worth indexing.\n";
    return 0;
}
