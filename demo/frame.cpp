// frame.cpp -- companion program 28 for section P, "Opening and Closing".
//
// The book's frame: the twelve passages every chapter opens with (set in a
// different face from the rest of the prose), the seven summaries it closes
// chapters with, and the five chapters that have no summary at all.
//
//   g++ -std=c++17 -O2 -Wall -Wextra -o frame frame.cpp && ./frame
//
// Counts are words in the opening passage between the chapter title and the
// first numbered section, and words in the bullets under each "Summary"
// heading, read from the PDF text layer.

#include <algorithm>
#include <cstdio>
#include <numeric>
#include <string>
#include <vector>

namespace {

struct Opening {
    int ch;
    const char* title;
    int words;
    const char* firstSection;
    const char* firstWord;
};

struct Summary {
    int ch;
    int bullets;
    int words;
};

void rule(const char* t) {
    std::printf("\n%s\n", t);
    std::printf("%s\n", std::string(std::char_traits<char>::length(t), '-').c_str());
}

}  // namespace

int main() {
    std::printf("THE FRAME - how a chapter begins and how it ends\n");
    std::printf("twelve openings, seven summaries, and the last words of the book\n");

    const std::vector<Opening> opens = {
        {1,  "Complexity",            351, "The Structure of Complex Systems",      "A"},
        {2,  "The Object Model",      108, "The Evolution of the Object Model",     "Object-oriented"},
        {3,  "Classes and Objects",   166, "The Nature of an Object",               "Both"},
        {4,  "Classification",        151, "The Importance of Proper Classification","Classification"},
        {5,  "Notation",               92, "The Unified Modeling Language",         "The"},
        {6,  "Process",               202, "First Principles",                      "The"},
        {7,  "Pragmatics",            344, "Management and Planning",               "Software"},
        {8,  "System Architecture",   327, "Inception",                             "The"},
        {9,  "Control System",        408, "Inception",                             "The"},
        {10, "Artificial Intelligence",441, "Inception",                            "Sentient"},
        {11, "Data Acquisition",      215, "Inception",                             "For"},
        {12, "Web Application",       303, "Inception",                             "For"},
    };

    // ---------------------------------------------------------------- 1
    rule("1. Twelve openings");
    std::printf("  %-3s %-24s %6s  %-6s %s\n", "ch", "title", "words", "first", "the section that ends it");
    int total = 0;
    for (const auto& o : opens) {
        total += o.words;
        std::printf("  %-3d %-24s %6d  %-6s %s\n", o.ch, o.title, o.words, o.firstWord, o.firstSection);
    }
    std::printf("  %-28s %6d words\n", "all twelve", total);
    std::printf("  %-28s %6.0f words\n", "mean", total / 12.0);
    auto mm = std::minmax_element(opens.begin(), opens.end(),
                                  [](const Opening& a, const Opening& b) { return a.words < b.words; });
    std::printf("  %-28s %6d words (chapter %d)\n", "shortest", mm.first->words, mm.first->ch);
    std::printf("  %-28s %6d words (chapter %d)\n", "longest", mm.second->words, mm.second->ch);

    std::printf("\n  every one of the twelve is set in 10.5-point Helvetica, and the body text\n");
    std::printf("  is 10.5-point Times: the opening passage is the only prose in the book set\n");
    std::printf("  in the sans face, and it stops exactly where the first numbered section\n");
    std::printf("  begins\n");
    std::printf("  five of the twelve end at a section called Inception -- chapters 8, 9, 10,\n");
    std::printf("  11 and 12, the five applications, which all begin again at the beginning\n");
    std::printf("  of the method\n");

    // ---------------------------------------------------------------- 2
    rule("2. Seven summaries");
    const std::vector<Summary> sums = {
        {1, 7, 169}, {2, 9, 189}, {3, 10, 157}, {4, 7, 142},
        {5, 16, 622}, {6, 7, 465}, {7, 10, 205},
    };
    std::printf("  %-3s %8s %7s %10s\n", "ch", "bullets", "words", "words each");
    int bullets = 0, words = 0;
    for (const auto& s : sums) {
        bullets += s.bullets; words += s.words;
        std::printf("  %-3d %8d %7d %10.1f\n", s.ch, s.bullets, s.words, double(s.words) / s.bullets);
    }
    std::printf("  %-3s %8d %7d %10.1f\n", "all", bullets, words, double(words) / bullets);
    std::printf("\n  each summary is introduced by a heading set in the display italic and\n");
    std::printf("  consists of square-bullet claims: an object has state, behavior, and\n");
    std::printf("  identity; classification is fundamentally a problem of clustering; the\n");
    std::printf("  quality of an abstraction may be measured by its coupling, cohesion,\n");
    std::printf("  sufficiency, completeness, and primitiveness\n");
    std::printf("  chapter 5's summary is the largest (16 bullets, 622 words) because the\n");
    std::printf("  notation chapter has thirteen diagrams to account for; chapter 4's is the\n");
    std::printf("  smallest at 142 words\n");

    // ---------------------------------------------------------------- 3
    rule("3. The five that stop");
    std::printf("  chapters 8, 9, 10, 11 and 12 carry no Summary heading at all.\n");
    std::printf("  they end in the middle of the argument, on a paragraph about change:\n");
    std::printf("  a new requirement, a replaced subsystem, a wider user base. Chapter 8\n");
    std::printf("  ends on the target hardware becoming obsolete; chapter 9 on political\n");
    std::printf("  and social risk; chapter 10 on a maintenance task that is tedious but\n");
    std::printf("  by no means rocket science\n");
    std::printf("\n  %-34s %6d words in 12 openings\n", "front matter of the chapters", total);
    std::printf("  %-34s %6d words in 7 summaries\n", "back matter of the chapters", words);
    std::printf("  %-34s %6.1f%%\n", "chapters that have both", 100.0 * 7 / 12);
    std::printf("  a chapter opens with %.0f words of welcome and, if it is one of the seven,\n", total / 12.0);
    std::printf("  closes with %.0f words in %d claims of %.0f words each\n", words / 7.0, bullets / 7, double(words) / bullets);

    // ---------------------------------------------------------------- 4
    rule("4. The last words");
    std::printf("  the book's final sentence, on page 535:\n");
    std::printf("    \"This set of issues becomes an ongoing challenge as technologies\n");
    std::printf("     evolve over time.\"\n");
    std::printf("\n  %-34s %6s\n", "last page with text", "535");
    std::printf("  %-34s %6s\n", "page 536", "blank");
    std::printf("  %-34s %6s\n", "chapters with a conclusion", "none");
    std::printf("\n  there is no conclusion. The book ends inside section 12.7, on a paragraph\n");
    std::printf("  about bandwidth and weak client configurations, and the last page of the\n");
    std::printf("  text is followed by a blank. Chapter 1 opens with a joke about the oldest\n");
    std::printf("  profession in the world and the book closes with a note on browser\n");
    std::printf("  compatibility: the frame is a joke at one end and a caveat at the other,\n");
    std::printf("  and neither of them is a thesis\n");
    return 0;
}
