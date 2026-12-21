// crefs.cpp — the book pointing at itself.
//
// Companion program for § K of the Booch companion. It prints the census of the
// book's 418 internal references: what they point at, how they are spread across
// the sixteen sections, which chapter points at which, how many look backward,
// and which figures no sentence ever names.
//
// Build:  g++ -std=c++17 -O2 -Wall -Wextra -o crefs crefs.cpp
// Run:    ./crefs | tee crefs-output.txt

#include <algorithm>
#include <array>
#include <iomanip>
#include <iostream>
#include <map>
#include <string>
#include <vector>

namespace {

struct Kind {
    const char* name;
    int pointers;
    const char* distinct;
    const char* example;
};

const std::vector<Kind> KINDS = {
    {"figures",    309, "196 of 217 figures", "the icons we summarize in Figure 5-35 (p. 194)"},
    {"chapters",    86, "all 12 chapters",    "as described in Chapter 3 (p. 185)"},
    {"tables",      14, "8 tables",           "Table 8-1 on page 347 (p. 345)"},
    {"appendices",   8, "both appendices",    "six to Appendix B, two to Appendix A"},
    {"pages",        1, "page 347",           "the only page pointer in the book"},
};

// section -> {figure, chapter, table, appendix, page}
struct Sec {
    const char* name;
    std::array<int, 5> c;
};

const std::vector<Sec> SECTIONS = {
    {"Chapter 1",  {  5,  4, 0, 0, 0}},
    {"Chapter 2",  { 11,  8, 0, 1, 0}},
    {"Chapter 3",  { 20,  7, 0, 0, 0}},
    {"Chapter 4",  {  1,  0, 0, 0, 0}},
    {"Chapter 5",  {137, 12, 2, 5, 0}},
    {"Chapter 6",  { 10,  8, 3, 0, 0}},
    {"Chapter 7",  {  0,  9, 0, 0, 0}},
    {"Chapter 8",  { 31,  9, 8, 0, 1}},
    {"Chapter 9",  { 23,  1, 1, 0, 0}},
    {"Chapter 10", { 16,  0, 0, 0, 0}},
    {"Chapter 11", { 28,  0, 0, 0, 0}},
    {"Chapter 12", { 27,  2, 0, 0, 0}},
    {"Appendix A", {  0,  2, 0, 0, 0}},
    {"Appendix B", {  0, 13, 0, 0, 0}},
    {"Notes",      {  0, 11, 0, 1, 0}},
    {"Bibliography", { 0, 0, 0, 1, 0}},
};

// The chapter-reference matrix: source row -> counts for target chapters 1..12.
struct Row {
    const char* label;
    std::array<int, 12> v;
};

const std::vector<Row> MATRIX = {
    {"Chapter 1",   {0, 2, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0}},
    {"Chapter 2",   {4, 0, 0, 2, 1, 0, 1, 0, 0, 0, 0, 0}},
    {"Chapter 3",   {1, 0, 0, 1, 5, 0, 0, 0, 0, 0, 0, 0}},
    {"Chapter 4",   {0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0}},
    {"Chapter 5",   {2, 2, 7, 0, 0, 1, 0, 0, 0, 0, 0, 0}},
    {"Chapter 6",   {1, 0, 2, 3, 2, 0, 0, 0, 0, 0, 0, 0}},
    {"Chapter 7",   {0, 1, 2, 1, 0, 0, 0, 1, 1, 1, 1, 1}},
    {"Chapter 8",   {1, 0, 1, 1, 2, 3, 1, 0, 0, 0, 0, 0}},
    {"Chapter 9",   {0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0}},
    {"Chapter 10",  {0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0}},
    {"Chapter 11",  {0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0}},
    {"Chapter 12",  {0, 0, 0, 0, 0, 2, 0, 0, 0, 0, 0, 0}},
    {"Appendix A",  {0, 2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0}},
    {"Appendix B",  {1, 2, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1}},
    {"Notes",       {1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 0, 1}},
};

// Figure -> (pointers, direction counts: back, same page, forward).
struct Fig {
    const char* f;
    int n;
    int back, same, fwd;
    int first, last;
};

const std::vector<Fig> TOP = {
    {"5-35", 8, 6, 2, 0, 194, 204},
    {"5-77", 7, 7, 0, 0, 239, 241},
    {"5-50", 6, 5, 1, 0, 215, 217},
    {"8-3", 6, 5, 1, 0, 340, 364},
    {"8-7", 6, 4, 1, 1, 354, 360},
    {"8-5", 5, 4, 1, 0, 344, 354},
    {"8-8", 5, 2, 3, 0, 361, 364},
    {"5-11", 4, 4, 0, 0, 166, 173},
    {"5-39", 4, 4, 0, 0, 200, 238},
    {"5-49", 4, 2, 2, 0, 213, 215},
    {"5-56", 4, 4, 0, 0, 223, 230},
    {"5-76", 4, 3, 1, 0, 236, 238},
    {"5-9", 4, 4, 0, 0, 164, 169},
    {"9-2", 4, 2, 2, 0, 385, 392},
};

// Figures that have a caption and no prose reference: figure, chapter, caption.
struct Unnamed {
    const char* f;
    int chapter;
    const char* caption;
};

const std::vector<Unnamed> UNNAMED = {
    {"2-1",   2, "Subprograms sharing global data"},
    {"2-5",   2, "The topology of large applications"},
    {"5-14",  5, "Realization Dependencies"},
    {"5-44",  5, "Execution Specification"},
    {"5-68",  5, "A Submachine State"},
    {"5-74",  5, "Messages Instead of Events"},
    {"8-10",  8, "The white-box activity diagram for Control Launch"},
    {"8-12",  8, "The logical architecture of the LaunchSegment"},
    {"8-13",  8, "The logical architecture of the SatelliteSegment"},
    {"9-9",   9, "The Message-Passing Mechanism"},
    {"10-3", 10, "Dependency and Affirmation Classes"},
    {"10-11",10, "The refined design of the KnowledgeSource class diagram"},
    {"11-1", 11, "The deployment diagram for the Weather Monitoring System"},
    {"11-5", 11, "The display for the Weather Monitoring System"},
    {"11-6", 11, "The timer interaction diagram"},
    {"11-24",11, "The design of the TemperatureSensor class"},
    {"11-25",11, "The design of the DisplayManager interface"},
    {"11-27",11, "The design of the Keypad class"},
    {"12-1", 12, "The top-level use case model"},
    {"12-16",12, "Making restrictions easier to manage programmatically"},
    {"12-23",12, "Entity and session beans for primary key generation"},
};

std::string bar(int n, int max, int width = 30) {
    if (max <= 0) return "";
    const int len = (n * width + max - 1) / max;
    return std::string(len, '#');
}

const char* pad(const std::string& s, std::size_t w) {
    static std::string buf;
    buf = s;
    if (buf.size() < w) buf.append(w - buf.size(), ' ');
    return buf.c_str();
}

}  // namespace

int main() {
    std::cout << "THE POINTERS - the book's references to itself\n";
    std::cout << "662 pages (3-675), caption lines excluded; leaf folios as printed\n\n";

    int total = 0;
    for (const auto& k : KINDS) total += k.pointers;

    std::cout << "1. The census\n";
    std::cout << "--------------\n";
    for (const auto& k : KINDS) {
        std::cout << "  " << pad(k.name, 12) << std::setw(5) << k.pointers << "   "
                  << pad(k.distinct, 22) << k.example << "\n";
    }
    std::cout << "  " << pad("all", 12) << std::setw(5) << total << "   "
              << "0.63 per page\n\n";

    std::cout << "2. Who points where (chapter references)\n";
    std::cout << "---------------------------------------\n";
    std::cout << "  " << pad("source", 12);
    for (int t = 1; t <= 12; ++t) std::cout << std::setw(4) << t;
    std::cout << "   total\n";
    std::array<int, 12> received{};
    for (const auto& r : MATRIX) {
        int sum = 0;
        std::cout << "  " << pad(r.label, 12);
        for (int i = 0; i < 12; ++i) {
            received[i] += r.v[i];
            sum += r.v[i];
            if (r.v[i]) std::cout << std::setw(4) << r.v[i];
            else        std::cout << "   .";
        }
        std::cout << "   " << sum << "\n";
    }
    std::cout << "  " << pad("received", 12);
    int all = 0;
    for (int i = 0; i < 12; ++i) { std::cout << std::setw(4) << received[i]; all += received[i]; }
    std::cout << "   " << all << "\n";
    int early = 0;
    for (int i = 0; i < 6; ++i) early += received[i];
    std::cout << "  " << early << " of " << all << " point into chapters 1-6; "
              << (all - early) << " into chapters 7-12\n";
    std::cout << "  chapter 3 is the most cited (" << received[2]
              << "), chapter 11 the least (" << received[10] << ")\n\n";

    std::cout << "3. The spread by section\n";
    std::cout << "------------------------\n";
    std::cout << "  " << pad("section", 14) << std::setw(7) << "figs" << std::setw(9) << "chaps"
              << std::setw(8) << "tables" << std::setw(6) << "apps" << std::setw(6) << "pages"
              << std::setw(7) << "all" << "\n";
    for (const auto& s : SECTIONS) {
        int sum = s.c[0] + s.c[1] + s.c[2] + s.c[3] + s.c[4];
        std::cout << "  " << pad(s.name, 14) << std::setw(7) << s.c[0] << std::setw(9) << s.c[1]
                  << std::setw(8) << s.c[2] << std::setw(6) << s.c[3] << std::setw(6) << s.c[4]
                  << std::setw(7) << sum << "  " << bar(sum, 156) << "\n";
    }
    std::cout << "  chapter 5 issues 156 of the 418 - 37% of the pointing in the book;\n"
                 "  chapter 4 issues one, in 24 pages; chapter 7 issues nine and has no figures\n\n";

    std::cout << "4. The most-named figures\n";
    std::cout << "-------------------------\n";
    std::cout << "  " << pad("figure", 9) << std::setw(5) << "uses" << "   "
              << pad("pages", 11) << "back same fwd   bar\n";
    for (const auto& f : TOP) {
        const std::string pages = std::to_string(f.first) + "-" + std::to_string(f.last);
        std::cout << "  " << pad(f.f, 9) << std::setw(5) << f.n << "   " << pad(pages, 11)
                  << std::setw(4) << f.back << std::setw(5) << f.same << std::setw(4) << f.fwd
                  << "   " << bar(f.n, 8) << "\n";
    }
    std::cout << "  136 of the 196 named figures are named exactly once; these fourteen are\n"
                 "  the whole of the figures named four times or more\n\n";

    std::cout << "5. Direction, and the figures nobody names\n";
    std::cout << "------------------------------------------\n";
    std::cout << "  backward   219   the figure is behind you\n";
    std::cout << "  same page   84   text and picture share a page\n";
    std::cout << "  forward      6   the figure is on the next page\n";
    std::cout << "  across       0   no figure is named outside its own chapter\n\n";
    std::cout << "  never named in the prose (21 of 217):\n";
    for (const auto& u : UNNAMED) {
        std::cout << "    " << pad(u.f, 7) << "ch " << std::setw(2) << u.chapter << "  "
                  << u.caption << "\n";
    }
    std::cout << "  chapter 11 owns six of them, chapter 5 four; 11-1 and 12-1 open their\n"
                 "  chapters and are never named again\n";
    return 0;
}
