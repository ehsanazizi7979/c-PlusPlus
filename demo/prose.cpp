// prose.cpp — the voice of the book.
//
// Companion program for § L of the Booch companion. It prints the census of the
// book's prose in the twelve chapters: 150,121 words, 6,306 sentences, the
// distribution of sentence lengths, the pronouns the book uses and the ones it
// does not, the modal verbs, and the punctuation — including the four
// exclamation marks and the single authorial "I".
//
// Build:  g++ -std=c++17 -O2 -Wall -Wextra -o prose prose.cpp
// Run:    ./prose | tee prose-output.txt

#include <algorithm>
#include <array>
#include <iomanip>
#include <iostream>
#include <string>
#include <vector>

namespace {

struct Chap {
    const char* name;
    int words;
    int sentences;
    double mean;
    int median;
    int we, you, must, should, may, can, q, semi, colon, paren;
};

const std::vector<Chap> CHAPS = {
    {"Chapter 1", 8999, 366, 23.8, 22, 156, 6, 21, 2, 22, 38, 7, 20, 29, 23},
    {"Chapter 2", 14257, 592, 22.6, 21, 128, 9, 33, 18, 55, 51, 16, 40, 75, 81},
    {"Chapter 3", 13257, 591, 21.5, 19, 190, 7, 42, 19, 64, 64, 14, 32, 55, 76},
    {"Chapter 4", 8181, 355, 21.5, 20, 79, 21, 9, 12, 31, 28, 15, 16, 26, 31},
    {"Chapter 5", 22019, 993, 20.8, 19, 229, 38, 39, 17, 128, 92, 16, 52, 154, 178},
    {"Chapter 6", 20597, 865, 22.4, 20, 67, 178, 29, 68, 69, 79, 7, 24, 57, 179},
    {"Chapter 7", 10302, 398, 23.4, 22, 71, 12, 31, 21, 27, 44, 2, 28, 28, 50},
    {"Chapter 8", 11542, 442, 24.8, 23, 256, 5, 30, 12, 17, 20, 15, 18, 57, 54},
    {"Chapter 9", 10805, 461, 22.5, 21, 206, 2, 44, 9, 35, 38, 13, 25, 68, 37},
    {"Chapter 10", 7999, 336, 20.6, 19, 154, 5, 19, 3, 28, 37, 17, 12, 58, 32},
    {"Chapter 11", 7844, 313, 23.7, 21, 200, 0, 23, 7, 17, 34, 5, 21, 93, 64},
    {"Chapter 12", 14319, 594, 22.9, 21, 43, 9, 17, 17, 29, 78, 2, 12, 59, 95},
};

// Sentence-length distribution, bins of ten words: 4-9, 10-19, ... 60+.
const std::vector<std::array<int, 7>> BINS = {
    { 23, 123, 125,  60,  24,   8,   3},
    { 47, 216, 196,  87,  33,   9,   4},
    { 54, 243, 189,  67,  26,   5,   7},
    { 32, 145, 105,  48,  21,   4,   0},
    { 72, 435, 327, 115,  34,   6,   4},
    { 79, 331, 259, 124,  45,  21,   6},
    { 21, 150, 127,  71,  22,   4,   3},
    { 23, 129, 167,  81,  28,   7,   7},
    { 36, 167, 168,  58,  24,   6,   2},
    { 55, 123,  99,  39,  11,   4,   5},
    { 30, 111,  86,  48,  23,   9,   6},
    { 28, 244, 178, 105,  22,  13,   4},
};

struct Bang {
    int page;
    const char* sentence;
};

const std::vector<Bang> BANGS = {
    {134, "...even more frightening is the prospect of letting an end user see a developer!"},
    {259, "Also, many operational problems must be resolved within 24 hours (or fewer!)"},
    {342, "Oops! It requests that we select another amount"},
    {416, "...record how you did it (no fair reading ahead!)"},
};

std::string bar(int n, int max, int width = 34) {
    if (max <= 0) return "";
    return std::string((n * width + max - 1) / max, '#');
}

const char* pad(const std::string& s, std::size_t w) {
    static std::string buf;
    buf = s;
    if (buf.size() < w) buf.append(w - buf.size(), ' ');
    return buf.c_str();
}

}  // namespace

int main() {
    int words = 0, sent = 0;
    for (const auto& c : CHAPS) { words += c.words; sent += c.sentences; }

    std::cout << "THE VOICE - the prose of the twelve chapters\n";
    std::cout << "pages 3-536, running heads, captions, tables and code removed\n\n";

    std::cout << "1. The corpus\n";
    std::cout << "-------------\n";
    std::cout << "  words across twelve chapters   " << words << "\n";
    std::cout << "  sentences                      " << sent << "\n";
    double meanSum = 0;
    for (const auto& c : CHAPS) meanSum += c.mean * c.sentences;
    std::cout << "  mean sentence                  " << std::fixed << std::setprecision(1)
              << meanSum / sent << " words\n";
    std::cout << "  median sentence                " << 20 << " words\n";
    std::cout << "  sentences of 10-29 words       " << 4443 << "  ("
              << std::setprecision(1) << 100.0 * 4443 / sent << "%)\n";
    std::cout << "  sentences over 40 words        " << 415 << "\n\n";

    std::cout << "2. Chapter by chapter\n";
    std::cout << "---------------------\n";
    std::cout << "  " << pad("chapter", 12) << std::setw(8) << "words" << std::setw(7) << "sents"
              << std::setw(7) << "mean" << std::setw(8) << "median" << "\n";
    int maxw = 0;
    for (const auto& c : CHAPS) maxw = std::max(maxw, c.words);
    for (const auto& c : CHAPS) {
        std::cout << "  " << pad(c.name, 12) << std::setw(8) << c.words << std::setw(7) << c.sentences
                  << std::setw(7) << std::setprecision(1) << c.mean << std::setw(8) << c.median
                  << "  " << bar(c.words, maxw, 24) << "\n";
    }
    std::cout << "  chapter 8 has the longest sentences (24.8 words); chapter 10 the shortest\n"
                 "  (20.6); chapter 5 runs 993 sentences through 22,019 words, the most words of\n"
                 "  any chapter\n\n";

    std::cout << "3. Sentence lengths, all twelve chapters\n";
    std::cout << "----------------------------------------\n";
    std::array<int, 7> all{};
    for (const auto& b : BINS) for (int i = 0; i < 7; ++i) all[i] += b[i];
    const char* labels[7] = {" 4- 9", "10-19", "20-29", "30-39", "40-49", "50-59", "60+"};
    int maxb = *std::max_element(all.begin(), all.end());
    for (int i = 0; i < 7; ++i) {
        std::cout << "  " << labels[i] << std::setw(6) << all[i] << "  " << bar(all[i], maxb) << "\n";
    }
    std::cout << "  the distribution is tight: seven in ten of the book's sentences sit between\n"
                 "  ten and thirty words, and almost none pass sixty\n\n";

    std::cout << "4. Who is speaking\n";
    std::cout << "------------------\n";
    int t_we = 0, t_you = 0, t_must = 0, t_should = 0, t_may = 0, t_can = 0;
    for (const auto& c : CHAPS) {
        t_we += c.we; t_you += c.you; t_must += c.must; t_should += c.should;
        t_may += c.may; t_can += c.can;
    }
    std::cout << "  " << pad("chapter", 12) << std::setw(6) << "we" << std::setw(6) << "you"
              << std::setw(7) << "must" << std::setw(8) << "should" << std::setw(6) << "may" << "\n";
    for (const auto& c : CHAPS) {
        std::cout << "  " << pad(c.name, 12) << std::setw(6) << c.we << std::setw(6) << c.you
                  << std::setw(7) << c.must << std::setw(8) << c.should << std::setw(6) << c.may << "\n";
    }
    std::cout << "  " << pad("all", 12) << std::setw(6) << t_we << std::setw(6) << t_you
              << std::setw(7) << t_must << std::setw(8) << t_should << std::setw(6) << t_may << "\n";
    std::cout << "  we:you = " << std::setprecision(1) << (double)t_we / t_you
              << " to 1; must:should = " << (double)t_must / t_should << " to 1\n";
    std::cout << "  the author's first person singular appears once in " << words
              << " words, on page 3, in a joke the physician tells\n";
    std::cout << "  chapter 6 is the exception: 178 you against 67 we, and should (68) beats\n"
                 "  must (29); chapter 11 never addresses the reader at all\n\n";

    std::cout << "5. Punctuation\n";
    std::cout << "--------------\n";
    int colon = 0, semi = 0, paren = 0, q = 0;
    for (const auto& c : CHAPS) { colon += c.colon; semi += c.semi; paren += c.paren; q += c.q; }
    std::cout << "  colons        " << colon << "   one every " << words / colon << " words\n";
    std::cout << "  semicolons    " << semi << "   one every " << words / semi << " words\n";
    std::cout << "  parentheses   " << paren << "   one every " << words / paren << " words\n";
    std::cout << "  questions     " << q << "   the book asks, on average, one every "
              << sent / q << " sentences\n";
    std::cout << "  exclamations  4   and all four are jokes:\n";
    for (const auto& b : BANGS) std::cout << "      p. " << b.page << "  " << b.sentence << "\n";
    std::cout << "  (the only other '!' in the chapters is the factorial in 26! on page 416,\n"
                 "   which is arithmetic, not enthusiasm)\n";
    return 0;
}
