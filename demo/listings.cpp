// listings.cpp — the code the book prints.
//
// Companion program for § M of the Booch companion. The book prints 386 lines
// of code on 24 of its 553 pages, in five languages and one pseudocode script.
// This program prints that census: the pages, the languages, the section
// totals, the same program written three times in Appendix A, the keywords the
// code leans on, and the holes — eight elisions, one main(), thirteen comments.
//
// Build:  g++ -std=c++17 -O2 -Wall -Wextra -o listings listings.cpp
// Run:    ./listings | tee listings-output.txt

#include <algorithm>
#include <iomanip>
#include <iostream>
#include <map>
#include <string>
#include <vector>

namespace {

struct Page {
    int folio;
    const char* section;
    const char* lang;
    int lines;
};

const std::vector<Page> PAGES = {
    {432, "Ch 10", "pseudocode",  2}, {442, "Ch 10", "pseudocode",  3},
    {475, "Ch 11", "C++",        13}, {477, "Ch 11", "C++",         8},
    {484, "Ch 11", "C++",         9}, {485, "Ch 11", "C++",        11},
    {486, "Ch 11", "C++",        14},
    {521, "Ch 12", "XML",        15}, {522, "Ch 12", "XML",        23},
    {526, "Ch 12", "JSP",        17}, {531, "Ch 12", "JSF",        34},
    {532, "Ch 12", "JSF",         2}, {533, "Ch 12", "JSF",        13},
    {542, "App A", "Smalltalk",   6}, {543, "App A", "Smalltalk",  16},
    {544, "App A", "Smalltalk",  19}, {545, "App A", "Smalltalk",   9},
    {547, "App A", "C++",        17}, {548, "App A", "C++",        35},
    {549, "App A", "C++",        35},
    {552, "App A", "Java",        8}, {553, "App A", "Java",       33},
    {554, "App A", "Java",       33}, {555, "App A", "Java",       11},
};

struct Lang {
    const char* name;
    int lines;
    int pages;
    const char* note;
};

const std::vector<Lang> LANGS = {
    {"C++",        142, 8, "Chapter 11's system and Appendix A's shapes"},
    {"Java",        85, 4, "Appendix A's shapes, package test"},
    {"Smalltalk",   50, 4, "Appendix A's shapes, messages only"},
    {"JSF",         49, 3, "the Web chapter's faces pages"},
    {"XML",         38, 2, "the EJB deployment descriptor"},
    {"JSP",         17, 1, "the Web chapter's page template"},
    {"pseudocode",   5, 2, "the cryptanalysis algorithm, in words"},
};

const std::map<std::string, int> KEYWORDS = {
    {"int", 52}, {"void", 29}, {"public", 29}, {"class", 15}, {"return", 11},
    {"if", 9}, {"private", 9}, {"case", 8}, {"const", 8}, {"this", 8},
    {"new", 6}, {"for", 5}, {"break", 5}, {"char", 4},
};

// Appendix A prints the same four shapes three times: Shape, Circle,
// Rectangle, SolidRectangle.
struct Shape {
    const char* lang;
    const char* pages;
    int lines;
    int classes;
    int comments;
};

const std::vector<Shape> SHAPES = {
    {"Smalltalk", "542-545", 50, 0, 13},
    {"C++",       "547-549", 87, 4, 0},
    {"Java",      "552-555", 85, 5, 0},
};

const char* pad(const std::string& s, std::size_t w) {
    static std::string buf;
    buf = s;
    if (buf.size() < w) buf.append(w - buf.size(), ' ');
    return buf.c_str();
}

std::string bar(int n, int max, int width = 30) {
    if (max <= 0) return "";
    return std::string((n * width + max - 1) / max, '#');
}

}  // namespace

int main() {
    int lines = 0;
    for (const auto& p : PAGES) lines += p.lines;

    std::cout << "THE LISTINGS - the code the book prints\n";
    std::cout << "monospaced lines only, on the pages that carry them\n\n";

    std::cout << "1. The census\n";
    std::cout << "-------------\n";
    std::cout << "  pages with code    " << PAGES.size() << " of 553\n";
    std::cout << "  lines of code      " << lines << "\n";
    std::cout << "  median page        " << 14 << " lines\n";
    std::cout << "  longest page       " << 35 << " lines (pp. 548 and 549, the C++ shapes)\n";
    std::cout << "  languages          6, plus one pseudocode script that is not a language\n\n";

    std::cout << "2. By language\n";
    std::cout << "--------------\n";
    std::cout << "  " << pad("dialect", 12) << std::setw(6) << "lines" << std::setw(7) << "pages"
              << "   what it prints\n";
    for (const auto& l : LANGS) {
        std::cout << "  " << pad(l.name, 12) << std::setw(6) << l.lines << std::setw(7) << l.pages
                  << "   " << l.note << "\n";
    }
    std::cout << "  C++ carries 37% of all the code in the book, and Appendix A carries most\n"
                 "  of that: the shapes are printed in three languages, not in one\n"
                 "  the 386 lines hold 1,034 words of code against 150,121 of prose: 145 words of\n"
                 "  prose for every word of code\n\n";

    std::cout << "3. By section\n";
    std::cout << "-------------\n";
    const char* secs[3] = {"Ch 10", "Ch 11", "Ch 12"};
    for (const char* s : secs) {
        int n = 0, pages = 0;
        for (const auto& p : PAGES) if (std::string(p.section) == s) { n += p.lines; pages++; }
        std::cout << "  " << pad(s, 8) << std::setw(5) << n << " lines on " << pages << " pages\n";
    }
    int a = 0, ap = 0;
    for (const auto& p : PAGES) if (std::string(p.section) == "App A") { a += p.lines; ap++; }
    std::cout << "  " << pad("App A", 8) << std::setw(5) << a << " lines on " << ap << " pages\n";
    std::cout << "  chapter 11 is 40 pages long and prints 60 lines: one line per page and a half,\n"
                 "  because its code is glue, not the system\n\n";

    std::cout << "4. One program, three languages\n";
    std::cout << "-------------------------------\n";
    std::cout << "  " << pad("language", 12) << pad("lines", 7) << pad("classes", 9)
              << pad("comments", 10) << "pages\n";
    for (const auto& s : SHAPES) {
        std::cout << "  " << pad(s.lang, 12) << pad(std::to_string(s.lines), 7)
                  << pad(std::to_string(s.classes), 9) << pad(std::to_string(s.comments), 10)
                  << s.pages << "\n";
    }
    std::cout << "  Smalltalk declares no classes in the text — it sends subclass: messages — so its\n"
                 "  zero is not a gap in the program but a fact about the language\n"
                 "  the book's nine class declarations are 5 in Java (which also declares a\n"
                 "  Point) and 4 in C++\n\n";

    std::cout << "5. Words the code uses\n";
    std::cout << "---------------------\n";
    std::vector<std::pair<std::string,int>> kw(KEYWORDS.begin(), KEYWORDS.end());
    std::sort(kw.begin(), kw.end(), [](const auto& a, const auto& b) {
        return a.second != b.second ? a.second > b.second : a.first < b.first;
    });
    int maxk = 0;
    for (const auto& kv : kw) maxk = std::max(maxk, kv.second);
    for (const auto& kv : kw) {
        std::cout << "  " << pad(kv.first, 8) << std::setw(4) << kv.second << "  "
                  << bar(kv.second, maxk) << "\n";
    }
    std::cout << "  int leads with 52, ahead of void and public at 29 each — the code is\n"
                 "  declarations and signatures, not algorithms\n\n";

    std::cout << "6. The holes\n";
    std::cout << "------------\n";
    std::cout << "  elisions       8   \"...\" inside listings, on pages 486, 521, 522, 531\n";
    std::cout << "  main()         1   eight lines on page 475, and the book never defines\n"
                 "                     Timer::setCallback or Timer::startTiming\n";
    std::cout << "  comments      13   all of them Smalltalk, all in quotation marks;\n"
                 "                     the C++, Java and markup listings have none\n";
    std::cout << "  identifiers  309   distinct names across 386 lines\n";
    std::cout << "  a reader who types in every listing in this book still has no program\n";
    return 0;
}
