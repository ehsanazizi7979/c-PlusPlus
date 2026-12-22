// xrefs.cpp -- companion program 32 for section T, "The Cross-References".
//
// How a 691-page book navigates itself: what the running text points at, how far
// the pointing travels, and which of its 217 numbered figures it never names.
//
//   g++ -std=c++17 -O2 -Wall -Wextra -o xrefs xrefs.cpp && ./xrefs
//
// A cross-reference is a numeral in the running text of chapters 1-12: "Figure
// 5-39", "Chapter 3", "Section 5.9", "Table 8-1", "Appendix B". Figure pages are
// the pages their captions sit on; distances are in printed pages.

#include <algorithm>
#include <cstdio>
#include <string>
#include <vector>

namespace {

void rule(const char* t) {
    std::printf("\n%s\n%s\n", t, std::string(std::char_traits<char>::length(t), '-').c_str());
}

struct Row {
    const char* label;
    int n;
};

}  // namespace

int main() {
    std::printf("THE CROSS-REFERENCES - 324 figure pointers in 536 pages\n");

    // ---------------------------------------------------------------- 1
    rule("1. What the text points at");
    const std::vector<Row> kinds = {
        {"Figure n-m", 324}, {"Chapter n", 50}, {"Table n-m", 13}, {"Appendix A/B", 5}, {"Section n.m", 3},
    };
    std::printf("  %-16s %7s %8s\n", "pointer", "uses", "per 100 pp");
    for (const auto& k : kinds)
        std::printf("  %-16s %7d %8.1f\n", k.label, k.n, 100.0 * k.n / 534);
    std::printf("\n  three uses of a section number in the whole book -- 5.2, 5.9 and\n");
    std::printf("  5.10, all inside chapter 5 -- against 324 uses of a figure number.\n");
    std::printf("  The book has 65 numbered sections and points at one of them three times\n");
    std::printf("  in 536 pages: once per 178 pages. It points at a figure once every\n");
  std::printf("  one and two-thirds pages\n");

    std::printf("\n  %-24s %6s\n", "chapter", "refs to it");
    const int chr[12] = {7, 5, 13, 9, 7, 7, 2, 0, 0, 0, 0, 0};
    for (int i = 0; i < 12; i++)
        std::printf("  chapter %-2d %14d\n", i + 1, chr[i]);
    std::printf("\n  every chapter pointer lands in chapters 1 to 7. Chapters 8 to 12 --\n");
    std::printf("  the five applications, 204 pages, a third of the reading -- are never\n");
    std::printf("  named by number once. Chapter 3 is named 13 times, more than any other:\n");
    std::printf("  it is the chapter the rest of the book keeps sending the reader back to\n");

    // ---------------------------------------------------------------- 2
    rule("2. How far the pointing travels");
    const std::vector<Row> dist = {{"same page", 131}, {"1 page", 145},   {"2 pages", 9},
                                   {"3-5 pages", 9},   {"6-10 pages", 15}, {"11-20 pages", 8},
                                   {"21-38 pages", 7}};
    std::printf("  %-14s %7s %7s  %s\n", "distance", "count", "share", "");
    for (const auto& d : dist) {
        const double pct = 100.0 * d.n / 324;
        std::printf("  %-14s %7d %6.1f%%  ", d.label, d.n, pct);
        for (int i = 0; i < int(pct / 2 + 0.5); i++) std::printf("#");
        std::printf("\n");
    }
    std::printf("\n  131 references sit on the same page as the figure, 145 on the page next\n");
    std::printf("  to it, 9 within two. That is 88%% of all references inside a two-page\n");
    std::printf("  window: the book points at the diagram beside it\n");
    std::printf("\n  forward 119, backward 74, same page 131. The text more often announces a\n");
    std::printf("  figure it has not reached than recalls one it has passed: \"Figure 5-77\n");
    std::printf("  shows ...\" before the reader has seen it\n");
    std::printf("\n  median distance 1 page, 90th percentile 4, maximum 38: Figure 5-39 is\n");
    std::printf("  named on page 238 and printed on page 200. Nothing in the book points\n");
    std::printf("  further than 38 pages\n");

    // ---------------------------------------------------------------- 3
    rule("3. The diagonal");
    std::printf("  %-8s %10s %12s %14s\n", "chapter", "figures", "citations", "most cited");
    const int figs[12] = {4, 13, 12, 1, 80, 7, 0, 14, 13, 16, 31, 26};
    const int cits[12] = {5, 13, 11, 0, 140, 10, 0, 35, 25, 18, 37, 30};
    const char* top[12] = {"1-1", "2-1", "3-5", "-", "5-35", "6-3", "-", "8-3", "9-2", "10-1", "11-12", "12-2"};
    const int topn[12] = {1, 1, 3, 0, 6, 2, 0, 7, 4, 2, 3, 2};
    for (int i = 0; i < 12; i++) {
        char buf[64];
        if (figs[i] == 0)
            std::snprintf(buf, sizeof buf, "%s", "no figures");
        else if (cits[i] == 0)
            std::snprintf(buf, sizeof buf, "%s", "none cited");
        else
            std::snprintf(buf, sizeof buf, "Figure %s (%d)", top[i], topn[i]);
        std::printf("  %-8d %10d %12d %14s\n", i + 1, figs[i], cits[i], buf);
    }
    std::printf("\n  of 324 figure references, 324 point inside the chapter that makes them.\n");
    std::printf("  Not one crosses a chapter boundary: the chapters do not read each other.\n");
    std::printf("  The five applications rehearse the method of chapter 5 without ever\n");
    std::printf("  saying \"as in Figure 5-77\", and chapter 5 never looks forward to the\n");
    std::printf("  systems that use its notation\n");

    // ---------------------------------------------------------------- 4
    rule("4. The figures nobody names");
    const std::vector<const char*> orphans = {"3-1", "3-2", "3-3", "3-4", "3-7",
                                              "3-8", "3-10", "4-1", "5-45", "9-4"};
    std::printf("  %-8s %-10s %s\n", "figure", "page", "chapter");
    const int op[10] = {80, 80, 80, 86, 98, 100, 104, 123, 207, 412};
    const int oc[10] = {3, 3, 3, 3, 3, 3, 3, 4, 5, 9};
    for (int i = 0; i < 10; i++)
        std::printf("  %-8s %-10d %d\n", orphans[i], op[i], oc[i]);
    std::printf("\n  207 of 217 numbered figures are named in the text at least once. The\n");
    std::printf("  ten that are not are seven from chapter 3, the only figure of chapter 4,\n");
    std::printf("  one from chapter 5 and one from chapter 9: figures the layout placed at\n");
    std::printf("  the point where the sentence did not need to say \"Figure\"\n");
    std::printf("\n  most cited: Figure 8-3 seven times, Figures 5-35, 5-50 and 5-77 six\n");
    std::printf("  times each. The record is held by a satellite-navigation diagram\n");

    // ---------------------------------------------------------------- 5
    rule("5. The other way of pointing");
    const std::vector<Row> deixis = {{"\"earlier\"", 110},      {"\"this chapter\"", 36},
                                     {"\"in the previous\"", 16}, {"\"later in this\"", 11},
                                     {"\"the previous chapter\"", 9}, {"\"as we noted\"", 4},
                                     {"\"the next chapter\"", 1}};
    for (const auto& d : deixis)
        std::printf("  %-26s %5d\n", d.label, d.n);
    std::printf("\n  the prose mostly navigates by pointing with a finger rather than a\n");
    std::printf("  number: \"earlier\" 110 times, \"this chapter\" 36, \"in the previous\" 16.\n");
    std::printf("  The numbered address exists -- 65 sections, 219 figures, 24 running\n");
    std::printf("  heads -- and the sentences prefer the demonstrative\n");
    return 0;
}
