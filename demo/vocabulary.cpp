// vocabulary.cpp -- companion program 31 for section S, "The Grain".
//
// The units below the sentence: how long Booch's paragraphs run, how wide his
// vocabulary is, and how much of it he uses only once.
//
//   g++ -std=c++17 -O2 -Wall -Wextra -o vocabulary vocabulary.cpp && ./vocabulary
//
// The corpus is the running text of chapters 1-12: the lines set in 10.5-point
// Times (Roman, Italic, Bold) on pages 3-536. Heads, captions, tables, code and
// margin notes are excluded, so these are the numbers of the argument alone:
// 2,408 paragraphs and 132,335 word tokens.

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

void bars(int n, int total) {
    const double pct = 100.0 * n / total;
    std::printf(" %6.1f%%  ", pct);
    for (int i = 0; i < int(pct + 0.5); i++) std::printf("#");
    std::printf("\n");
}

}  // namespace

int main() {
    std::printf("THE GRAIN - 2,408 paragraphs, 132,335 words, 6,898 forms\n");

    // ---------------------------------------------------------------- 1
    rule("1. The paragraph");
    std::printf("  %-34s %8s\n", "paragraphs", "2408");
    std::printf("  %-34s %8.1f\n", "mean length, words", 55.5);
    std::printf("  %-34s %8d\n", "median", 44);
    std::printf("  %-34s %8d\n", "longest", 307);
    std::printf("  %-34s %8d\n", "one sentence only", 766);
    std::printf("  %-34s %7.1f%%\n", "one-sentence share", 31.8);

    const std::vector<Row> pb = {
        {"1\u201325 words", 814}, {"26\u201350", 506}, {"51\u201375", 411},
        {"76\u2013100", 287},     {"101\u2013150", 298}, {"151\u2013307", 92},
    };
    std::printf("\n  %-14s %8s  %s\n", "length", "count", "share");
    for (const auto& b : pb) {
        std::printf("  %-14s %8d", b.label, b.n);
        bars(b.n, 2408);
    }
    std::printf("\n  814 paragraphs are twenty-five words or shorter -- a third of the book --\n");
    std::printf("  and 92 run past 150. Unlike the sentence distribution this one has no\n");
    std::printf("  single hump: it falls, then holds a flat shelf from twenty-five to a\n");
    std::printf("  hundred and fifty words. A third of the book is written in paragraphs too\n");
    std::printf("  short to argue in, and a third in paragraphs long enough for three points\n");

    const char* names[12] = {"Complexity", "The Object Model", "Classes and Objects", "Classification",
                             "Notation", "Process", "Pragmatics", "System Architecture",
                             "Control System", "Artificial Intelligence", "Data Acquisition",
                             "Web Application"};
    const int pn[12] = {112, 192, 189, 135, 391, 314, 169, 140, 157, 200, 209, 200};
    const double pm[12] = {66.9, 68.5, 59.1, 56.2, 56.4, 53.0, 56.3, 64.0, 61.6, 37.5, 37.2, 61.0};
    const int ps[12] = {28, 50, 50, 49, 85, 120, 65, 37, 39, 89, 93, 61};
    std::printf("\n  %-24s %6s %8s %13s\n", "chapter", "paras", "mean", "one-sentence");
    for (int i = 0; i < 12; i++)
        std::printf("  %-24s %6d %8.1f %12.1f%%\n", names[i], pn[i], pm[i], 100.0 * ps[i] / pn[i]);
    std::printf("\n  here the chapters do differ: 68.5 words a paragraph in chapter 2, 37.5 in\n");
    std::printf("  chapter 10, and the one-sentence share runs from 21.7%% in chapter 5 to\n");
    std::printf("  44.5%% in chapters 10 and 11. The two chapters that document a system being\n");
    std::printf("  built write nearly half their paragraphs as a single sentence -- one claim\n");
    std::printf("  to a diagram -- while the notation chapter, with 391 paragraphs, breaks a\n");
    std::printf("  paragraph only when the subject changes. The unit of thought is the break\n");

    // ---------------------------------------------------------------- 2
    rule("2. The vocabulary");
    std::printf("  %-34s %8d\n", "word tokens", 132335);
    std::printf("  %-34s %8d\n", "distinct forms", 6898);
    std::printf("  %-34s %7.2f%%\n", "type-token ratio", 100.0 * 6898 / 132335);
    std::printf("  %-34s %8.2f\n", "mean letters a word", 5.2);
    std::printf("  %-34s %8d\n", "rank of the first content word", 16);

    std::printf("\n  the sixteen most frequent words, in order:\n");
    const std::vector<Row> fn = {{"the", 9916},  {"of", 5444},  {"a", 3726},   {"to", 3573},
                                 {"and", 3351}, {"is", 2384},  {"in", 2353},  {"that", 2008},
                                 {"we", 1764},  {"as", 1406},  {"for", 1354}, {"this", 1281},
                                 {"are", 1197}, {"an", 1073},  {"be", 1057},  {"system", 992}};
    for (size_t i = 0; i < fn.size(); i++)
        std::printf("  %2zu. %-8s %6d\n", i + 1, fn[i].label, fn[i].n);
    std::printf("\n  fifteen pieces of plumbing come before the first word with a subject\n");
    std::printf("  in it. The book is about systems, and it says so sixteenth\n");

    std::printf("\n  %-16s %7s %7s\n", "top content words", "count", "per 10k");
    const std::vector<Row> top = {{"system", 992},   {"class", 727},      {"design", 623},
                                  {"use", 562},      {"object", 516},     {"analysis", 430},
                                  {"elements", 410}, {"classes", 399},    {"development", 397},
                                  {"process", 388},  {"objects", 384},    {"software", 331},
                                  {"behavior", 300}, {"abstraction", 287}, {"architecture", 272}};
    for (const auto& t : top)
        std::printf("  %-16s %7d %7.0f\n", t.label, t.n, 10000.0 * t.n / 132335);
    std::printf("\n  system 992, class 727, object 516: the noun the book is about is the\n");
    std::printf("  system, and it appears twice as often as object. But add the plurals and\n");
    std::printf("  the count reverses at the bottom: class + classes = 1,126, object +\n");
    std::printf("  objects = 900. The vocabulary talks about classes one and a quarter times\n");
    std::printf("  as often as about objects, and about systems more than either\n");
    std::printf("\n  design 623 against analysis 430: the book says design 45%% more often than\n");
    std::printf("  analysis, in a book whose title puts analysis first\n");

    // ---------------------------------------------------------------- 3
    rule("3. The long tail");
    std::printf("  %-34s %8d\n", "used exactly once", 2580);
    std::printf("  %-34s %7.1f%%\n", "share of the vocabulary", 37.4);
    std::printf("  %-34s %7.1f%%\n", "share of the text", 1.9);
    std::printf("  %-34s %8d\n", "used exactly twice", 923);
    std::printf("  %-34s %8d\n", "used six times or more", 2179);
    std::printf("\n  %-14s %8s\n", "frequency", "forms");
    const std::vector<Row> tf = {{"once", 2580}, {"twice", 923}, {"3-5 times", 1216}, {"6+ times", 2179}};
    const int total_forms = 6898;
    for (const auto& t : tf)
        std::printf("  %-14s %8d %7.1f%%\n", t.label, t.n, 100.0 * t.n / total_forms);
    std::printf("\n  2,580 forms appear once and never again: 37.4%% of the vocabulary, 1.9%% of\n");
    std::printf("  the text. A further 923 appear twice. Two thirds of the book's dictionary\n");
    std::printf("  is scenery -- words reached for once because no general word would do:\n");
    std::printf("  afferent in chapter 4, adornments in chapter 5, abstractionist and\n");
    std::printf("  abdicate in chapter 7, aesthetics in chapter 12\n");
    std::printf("\n  %-22s %6s\n", "those five words", "1 each");
    std::printf("  %-22s %6d\n", "their total occurrences", 5);
    std::printf("  %-22s %5.3f%%\n", "of the text", 100.0 * 5 / 132335);
    return 0;
}
