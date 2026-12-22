// outline.cpp -- companion program 30 for section R, "The Outline".
//
// The book's skeleton: 65 numbered sections in 12 chapters, the four-phase
// template the five applications share, and the one section that exists only
// to say there is nothing to say.
//
//   g++ -std=c++17 -O2 -Wall -Wextra -o outline outline.cpp && ./outline
//
// Section headings are the lines set in 18-point Helvetica Bold; unnumbered
// subheads are the 16-point ones. Page counts are page-starts, so a section
// that begins mid-page is counted from that page.

#include <algorithm>
#include <cstdio>
#include <string>
#include <vector>

namespace {

struct Chapter {
    int ch;
    const char* title;
    int sections;
    int pages;
};

void rule(const char* t) {
    std::printf("\n%s\n", t);
    std::printf("%s\n", std::string(std::char_traits<char>::length(t), '-').c_str());
}

}  // namespace

int main() {
    std::printf("THE OUTLINE - the skeleton of a 691-page book\n");
    std::printf("65 numbered sections, 267 unnumbered subheads, one placeholder\n");

    const std::vector<Chapter> chapters = {
        {1,  "Complexity",              6, 26},
        {2,  "The Object Model",        4, 46},
        {3,  "Classes and Objects",     6, 46},
        {4,  "Classification",          3, 24},
        {5,  "Notation",               14, 100},
        {6,  "Process",                 3, 56},
        {7,  "Pragmatics",              9, 27},
        {8,  "System Architecture",     4, 41},
        {9,  "Control System",          4, 38},
        {10, "Artificial Intelligence", 4, 36},
        {11, "Data Acquisition",        4, 40},
        {12, "Web Application",         4, 48},
    };

    // ---------------------------------------------------------------- 1
    rule("1. Sixty-five sections");
    std::printf("  %-3s %-24s %9s %7s %10s\n", "ch", "title", "sections", "pages", "pages each");
    int sections = 0, pages = 0;
    for (const auto& c : chapters) {
        sections += c.sections;
        pages += c.pages;
        std::printf("  %-3d %-24s %9d %7d %10.1f\n", c.ch, c.title, c.sections, c.pages,
                    double(c.pages) / c.sections);
    }
    std::printf("  %-3s %-24s %9d %7d %10.1f\n", "all", "twelve chapters", sections, pages,
                double(pages) / sections);
    std::printf("\n  %-30s %8.1f pages\n", "mean section", double(pages) / sections);
    std::printf("  %-30s %8d pages\n", "median section", 6);
    std::printf("  %-30s %8.1f\n", "sections per chapter", double(sections) / 12);
    std::printf("  %-30s %8d\n", "unnumbered subheads", 267);
    std::printf("  %-30s %8.1f\n", "subheads per section", 267.0 / sections);
    std::printf("\n  the book numbers two levels and stops: x.y is the only numbered depth,\n");
    std::printf("  and everything below it is an unnumbered subhead four to a section. A\n");
    std::printf("  reader who wants an address for a paragraph never gets one\n");

    // ---------------------------------------------------------------- 2
    rule("2. The template");
    std::printf("  chapters 8 to 12 have four sections each, and they are the same four:\n\n");
    std::printf("  %-22s %-12s %-12s %-12s %s\n", "chapter", "1", "2", "3", "4");
    const std::vector<std::vector<std::string>> phase = {
        {"Inception", "Elaboration", "Construction", "Post-Transition"},
        {"Inception", "Elaboration", "Construction", "Post-Transition"},
        {"Inception", "Elaboration", "Construction", "Post-Transition"},
        {"Inception", "Elaboration", "Construction", "Post-Transition"},
        {"Inception", "Elaboration", "Construction", "Transition and Post"},
    };
    const char* names[5] = {"8  Satellite Nav.", "9  Control System", "10 AI: Cryptanalysis",
                            "11 Weather Station", "12 Vacation Track."};
    for (int i = 0; i < 5; i++) {
        std::printf("  %-22s", names[i]);
        for (const auto& p : phase[i]) std::printf(" %-12s", p.c_str());
        std::printf("\n");
    }
    std::printf("\n  the spans in chapter 8: Inception 334-346, Elaboration 347-370, and both\n");
    std::printf("  Construction and Post-Transition starting on 371. In chapter 12: 490-493,\n");
    std::printf("  494-505, 506-533, 534-535. Construction is where each system spends its\n");
    std::printf("  pages - 19 in chapter 10, 28 in chapter 12 - except in architecture,\n");
    std::printf("  where it gets one. The template is the method: four phases,\n");
    std::printf("  always in the same order, always named the same thing, five times over\n");
    std::printf("  this is what section P saw at the front of each chapter too: five\n");
    std::printf("  chapters that open with 8.1, 9.1, 10.1, 11.1, 12.1 Inception\n");

    // ---------------------------------------------------------------- 3
    rule("3. The extremes");
    std::printf("  %-40s %6d pages\n", "longest section: 6.3 The Micro Process", 30);
    std::printf("  %-40s %6d page\n", "shortest: 8.3 Construction", 1);
    std::printf("  %-40s %6.1f pages\n", "chapter 6 rate", 56.0 / 3);
    std::printf("  %-40s %6.1f pages\n", "chapter 7 rate", 27.0 / 9);
    std::printf("  %-40s %6d sections\n", "chapter 5", 14);
    std::printf("\n  chapter 6 has three sections and 56 pages: 6.3 alone runs from 273 to\n");
    std::printf("  302, thirty pages on the micro process, because the macro process had\n");
    std::printf("  been disposed of in the first two sections\n");
    std::printf("  chapter 7 has nine sections in 27 pages, three pages each. It is the\n");
    std::printf("  densest outline in the book, and section N found it had no figures, no\n");
    std::printf("  sidebars and no code: nine short arguments and nothing else\n");
    std::printf("  chapter 5 has fourteen sections: 5.1 for the language itself, then 5.2 to\n");
    std::printf("  5.14, one section for each of the thirteen diagram kinds -- package,\n");
    std::printf("  component, deployment, use case, activity, class, sequence, interaction\n");
    std::printf("  overview, composite structure, state machine, timing, object and\n");
    std::printf("  communication, in that order\n");

    // ---------------------------------------------------------------- 4
    rule("4. The placeholder");
    std::printf("  section 8.3 Construction exists to say there is nothing in it:\n\n");
    std::printf("    \"In line with the stated intent of this chapter ... we do not show any\n");
    std::printf("     architectural development activities in this phase.\"\n\n");
    std::printf("  it is one paragraph, about 110 words, on page 371, and it is the only\n");
    std::printf("  section of the 65 that is there to fill a hole in a template. The\n");
    std::printf("  template was more important than the content: a chapter with four\n");
    std::printf("  phases needed a Construction heading even if Construction had nothing\n");
    std::printf("  that architecture could show\n");
    std::printf("\n  %-34s %6d sections\n", "numbered", 65);
    std::printf("  %-34s %6d\n", "that are one paragraph", 1);
    std::printf("  %-34s %6.1f%%\n", "of the outline that is placeholder", 100.0 / 65);
    return 0;
}
