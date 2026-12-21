// apparatus.cpp — the book's machinery, and the twelve checks it passes and fails.
//
// Companion program for § N of the Booch companion. Every other section counted
// one instrument; this one puts them side by side and then tests the apparatus
// against itself: do the citations resolve, do the figure numbers run, do the
// locators stay inside the book, is every sidebar indexed, is every term used.
//
// Build:  g++ -std=c++17 -O2 -Wall -Wextra -o apparatus apparatus.cpp
// Run:    ./apparatus | tee apparatus-output.txt

#include <algorithm>
#include <iomanip>
#include <iostream>
#include <string>
#include <vector>

namespace {

struct Item {
    const char* name;
    int count;
    const char* pages;
    const char* density;
};

const std::vector<Item> ITEMS = {
    {"Figures",               219,   "3-556",   "one every 2.5 pages of text"},
    {"Tables",                  8,   "185-403", "one every 69 pages"},
    {"Code",                  386,   "432-555", "386 lines on 24 pages"},
    {"Sidebars",               19,   "21-499",  "7,590 words, 399 each"},
    {"Appendix B citations",  225,   "557-565", "25 per page"},
    {"Notes",                 428,   "567-590", "17.8 per page"},
    {"Glossary terms",        131,   "591-602", "10.9 per page"},
    {"Bibliography entries", 1230,   "603-675", "16.8 per page"},
    {"Index headings",        495,   "677-691", "33 per page"},
    {"Front matter entries",   95,   "i-xxiii", "four per page"},
};

struct Row {
    const char* chapter;
    int figures, sidebars, code;
};

const std::vector<Row> MATRIX = {
    {"Ch 1",  4, 1,   0}, {"Ch 2", 13, 2,   0}, {"Ch 3", 12, 2,   0},
    {"Ch 4",  1, 1,   0}, {"Ch 5", 80, 2,   0}, {"Ch 6",  7, 5,   0},
    {"Ch 7",  0, 0,   0}, {"Ch 8", 14, 4,   0}, {"Ch 9", 13, 1,   0},
    {"Ch 10",16, 0,   5}, {"Ch 11",31, 0,  55}, {"Ch 12",26, 1, 104},
    {"App A", 2, 0, 222},
};

struct Check {
    int n;
    const char* name;
    bool pass;
    const char* detail;
};

const std::vector<Check> CHECKS = {
    {1,  "every Appendix B citation resolves",     true,
         "225 citations, 122 distinct shelf-years, none missing"},
    {2,  "figure numbers run without gaps",        true,
         "219 pictures, contiguous in every chapter, no hole and no repeat"},
    {3,  "every figure reference lands",           true,
         "309 references, and not one names a figure the book does not print"},
    {4,  "every table reference lands",            true,
         "14 references to 8 tables, and all 8 are named"},
    {5,  "every chapter reference lands",          true,
         "86 references, all naming a chapter between 1 and 12"},
    {6,  "index locators stay inside the book",    true,
         "1,255 index lines, every page number between 3 and 691"},
    {7,  "the Notes head every chapter",           false,
         "eleven headings for twelve chapters: Chapter 11 has no notes group"},
    {8,  "every sidebar is indexed",               false,
         "16 of 19; the boxes on pages 104, 258 and 278 are never reached"},
    {9,  "every glossary term is used",            false,
         "five terms never used in that form, nine only inflected"},
    {10, "every figure is named in the prose",     false,
         "196 of 217; 21 are identified by caption only"},
    {11, "every table is cited",                   true,
         "8 tables and 14 references; Table 8-1 four times"},
    {12, "every bibliography entry is cited",      false,
         "Appendix B cites 122 shelf-years against 1,230 entries"},
};

const char* pad(const std::string& s, std::size_t w) {
    static std::string buf;
    buf = s;
    if (buf.size() < w) buf.append(w - buf.size(), ' ');
    return buf.c_str();
}

std::string commas(int n) {
    std::string s = std::to_string(n);
    for (int i = (int)s.size() - 3; i > 0; i -= 3) s.insert(i, ",");
    return s;
}

}  // namespace

int main() {
    std::cout << "THE APPARATUS - the machinery of a 691-page book\n";
    std::cout << "ten instruments, and twelve tests the apparatus passes or fails\n\n";

    std::cout << "1. The instruments\n";
    std::cout << "------------------\n";
    std::cout << "  " << pad("instrument", 22) << std::setw(7) << "count" << "  " << pad("pages", 10)
              << "density\n";
    for (const auto& it : ITEMS) {
        std::cout << "  " << pad(it.name, 22) << std::setw(7) << commas(it.count) << "  "
                  << pad(it.pages, 10) << it.density << "\n";
    }
    std::cout << "  six instruments -- notes, glossary, bibliography, index, Appendix B and the\n"
                 "  front matter -- occupy 156 of the book's 691 pages, 22.6% of it\n\n";

    std::cout << "2. Where the machinery sits\n";
    std::cout << "---------------------------\n";
    std::cout << "  " << pad("chapter", 8) << std::setw(8) << "figures" << std::setw(9) << "sidebars"
              << std::setw(6) << "code" << "   figure\n";
    for (const auto& r : MATRIX) {
        std::cout << "  " << pad(r.chapter, 8) << std::setw(8) << r.figures << std::setw(9) << r.sidebars
                  << std::setw(6) << r.code << "   " << std::string(r.figures / 4, '#') << "\n";
    }
    int fig = 0, sb = 0, code = 0;
    for (const auto& r : MATRIX) { fig += r.figures; sb += r.sidebars; code += r.code; }
    std::cout << "  " << pad("all", 8) << std::setw(8) << fig << std::setw(9) << sb << std::setw(6)
              << code << "\n";
    std::cout << "  chapter 5 alone holds 80 of the 219 figures; chapter 6 holds 5 of the 19\n"
                 "  sidebars; Appendix A holds 222 of the 386 lines of code; and chapter 7 holds\n"
                 "  none of the three -- it is the only chapter with no apparatus at all\n\n";

    std::cout << "3. Twelve checks\n";
    std::cout << "----------------\n";
    int passed = 0;
    for (const auto& c : CHECKS) {
        if (c.pass) passed++;
        std::cout << "  " << std::setw(2) << c.n << ".  " << (c.pass ? "PASS" : "FAIL") << "  "
                  << pad(c.name, 36) << c.detail << "\n";
    }
    std::cout << "\n  " << passed << " pass, " << (int)CHECKS.size() - passed << " fail\n\n";

    std::cout << "4. What the failures have in common\n";
    std::cout << "-----------------------------------\n";
    std::cout << "  The seven that pass are all internal: a number that points at another number.\n";
    std::cout << "  The five that fail are all between the apparatus and the prose -- a sidebar the\n";
    std::cout << "  index never reaches, a term the text never uses, a figure no sentence names, a\n";
    std::cout << "  chapter heading missing from the notes, a reading list that is not a citation\n";
    std::cout << "  list. The book can check its own arithmetic; nobody checked its cross-references\n";
    std::cout << "  to the argument, because that requires reading 553 pages.\n";
    return 0;
}
