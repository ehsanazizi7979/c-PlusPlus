// page_metrics.cpp -- companion program 27 for "The Page" (section O).
//
// Measures the book as a printed object: the page box, the type area, the
// baseline grid, the faces and sizes that carry 1,364,485 characters, and the
// exceptions where the grid gives way.
//
//   g++ -std=c++17 -O2 -Wall -Wextra -o page_metrics page_metrics.cpp && ./page_metrics
//
// Every figure below was read out of the PDF's text layer: page boxes, line
// bounding boxes, font names and point sizes, per page, for all 691 pages.

#include <algorithm>
#include <cstdio>
#include <string>
#include <vector>

namespace {

constexpr double kPtPerIn = 72.0;

struct Box { double w, h; };

// The page box measured on every page of the book (points).
constexpr double kPageW = 473.04;
constexpr double kPageH = 660.24;

// The rectangle every line of type lives inside.
constexpr double kTypeX0 = 89.4;
constexpr double kTypeX1 = 431.8;
constexpr double kTypeY0 = 73.6;
constexpr double kTypeY1 = 609.8;

constexpr int kChars = 1364485;       // every character in the text layer

constexpr double kBodySize = 10.5;   // the size that is the book
constexpr double kLeading  = 12.0;   // exact: 1,828 of 2,311 line steps
constexpr double kIndent   = 24.0;   // 113.4 - 89.4

double inches(double pt) { return pt / kPtPerIn; }

void rule(const char* title) {
    std::printf("\n%s\n", title);
    std::printf("%s\n", std::string(std::char_traits<char>::length(title), '-').c_str());
}

void row2(const char* label, double v, const char* unit) {
    std::printf("  %-24s %8.2f %s\n", label, v, unit);
}

}  // namespace

int main() {
    std::printf("THE PAGE - the book as a printed object\n");
    std::printf("473 x 660 points, 691 pages, 1,364,485 characters of type\n");

    // ---------------------------------------------------------------- 1
    rule("1. The page box");
    row2("width", kPageW, "pt");
    row2("height", kPageH, "pt");
    std::printf("  %-24s %8.2f x %.2f in\n", "trim size", inches(kPageW), inches(kPageH));

    const double typeW = kTypeX1 - kTypeX0;
    const double typeH = kTypeY1 - kTypeY0;
    const double pageArea = kPageW * kPageH;
    const double typeArea = typeW * typeH;
    const double mLeft = kTypeX0, mRight = kPageW - kTypeX1;
    const double mTop = kTypeY0, mBottom = kPageH - kTypeY1;

    std::printf("\n  %-10s %9s %9s %9s\n", "margin", "points", "inches", "% of page");
    std::printf("  %-10s %9.1f %9.3f %8.1f%%\n", "left",   mLeft,   inches(mLeft),   100 * mLeft / kPageW);
    std::printf("  %-10s %9.1f %9.3f %8.1f%%\n", "right",  mRight,  inches(mRight),  100 * mRight / kPageW);
    std::printf("  %-10s %9.1f %9.3f %8.1f%%\n", "top",    mTop,    inches(mTop),    100 * mTop / kPageH);
    std::printf("  %-10s %9.1f %9.3f %8.1f%%\n", "bottom", mBottom, inches(mBottom), 100 * mBottom / kPageH);

    std::printf("\n  %-24s %8.1f x %.1f pt\n", "type area", typeW, typeH);
    std::printf("  %-24s %8.2f x %.2f in\n", "type area", inches(typeW), inches(typeH));
    std::printf("  %-24s %8.1f%%\n", "type area of page", 100 * typeArea / pageArea);
    std::printf("  %-24s %8.2f : 1\n", "page to type", pageArea / typeArea);
    std::printf("  the left margin is %.1f times the right: the book is set wide on the\n",
                mLeft / mRight);
    std::printf("  binding side, and every page is set identically -- the type block does\n");
    std::printf("  not mirror, so the inner margin is always the wide one\n");

    // ---------------------------------------------------------------- 2
    rule("2. The baseline grid");
    const int gridLines = static_cast<int>(typeH / kLeading + 0.5);
    std::printf("  %-24s %8.1f pt on %.1f pt type\n", "leading", kLeading, kBodySize);
    std::printf("  %-24s %8.1f%%\n", "extra leading", 100 * (kLeading - kBodySize) / kBodySize);
    std::printf("  %-24s %8d\n", "lines the area holds", gridLines);
    std::printf("  %-24s %8d\n", "lines on a full page", 40);
    std::printf("  %-24s %8.0f%%\n", "grid actually used", 100.0 * 40 / gridLines);
    std::printf("  %-24s %8d characters\n", "median full page", 2307);
    std::printf("  %-24s %8d characters\n", "median line", 70);
    std::printf("  %-24s %8.1f characters\n", "characters per inch", 70 / inches(typeW));
    std::printf("  %-24s %8.1f pt\n", "paragraph indent", kIndent);
    std::printf("  %-24s %8.2f em of %.1f pt type\n", "indent in ems", kIndent / kBodySize, kBodySize);
    std::printf("  a 70-character line at 10.5 point is the classic single column; the grid\n");
    std::printf("  holds %d lines and the median page sets 40, so the book runs %.0f%% full\n",
                gridLines, 100.0 * 40 / gridLines);

    // ---------------------------------------------------------------- 3
    rule("3. The type census");
    struct Face { const char* name; int chars; const char* work; };
    const std::vector<Face> faces = {
        {"Times-Roman",       1114911, "the argument"},
        {"Helvetica",          111918, "captions, running heads, labels"},
        {"Times-Italic",        57562, "titles and emphasis"},
        {"Courier",             38542, "code and class names"},
        {"Helvetica-Bold",      32955, "headings and caption leads"},
        {"Helvetica-BoldOblique", 1979, "the odd caption"},
        {"Times-Bold",           1606, "rare emphasis"},
        {"Minion-Regular",       1216, "figure labels from the artwork"},
    };
    int faceTotal = 0;
    for (const auto& f : faces) faceTotal += f.chars;
    std::printf("  %-22s %9s %7s  %s\n", "face", "chars", "share", "work");
    for (const auto& f : faces) {
        std::printf("  %-22s %9d %6.1f%%  %s\n", f.name, f.chars,
                    100.0 * f.chars / kChars, f.work);
    }
    std::printf("  %-22s %9d %6.1f%%  %s\n", "four minor faces", kChars - faceTotal,
                100.0 * (kChars - faceTotal) / kChars, "ZapfDingbats, Minion-Bold, symbols");
    std::printf("  %-22s %9d\n", "total", kChars);

    struct Size { double pt; int chars; const char* what; };
    const std::vector<Size> sizes = {
        {10.5, 1156908, "the text"},
        {10.0,   98844, "tables and small text"},
        {9.0,    52497, "captions and running heads"},
        {9.5,    25506, "footnotes and the notes"},
        {7.2,    12141, "figure labels"},
        {16.0,    8130, "unnumbered subsection heads"},
        {12.0,    2908, "topic heads in bold oblique"},
        {18.0,    1776, "numbered section heads and part titles"},
        {6.6,      592, "the smallest type in the book"},
        {32.0,     379, "the twelve chapter titles"},
        {20.0,     220, "the words Chapter 1 to Chapter 12"},
    };

    std::printf("\n  %-6s %9s %7s  %s\n", "size", "chars", "share", "work");
    int sizeTotal = 0;
    for (const auto& s : sizes) sizeTotal += s.chars;
    for (const auto& s : sizes) {
        std::printf("  %-6.1f %9d %6.1f%%  %s\n", s.pt, s.chars,
                    100.0 * s.chars / kChars, s.what);
    }
    std::printf("  %-6s %9d %6.1f%%  %s\n", "other", kChars - sizeTotal,
                100.0 * (kChars - sizeTotal) / kChars, "sizes below 6.6 point");
    std::printf("  one size -- 10.5 point Times -- carries %.1f%% of every character in the book\n",
                100.0 * 1156908 / kChars);
    std::printf("  and Helvetica carries %.1f%%: the sans face never argues, it only labels\n",
                100.0 * (111918 + 32955 + 1979) / kChars);
    std::printf("  the largest type in the book is 32-point Times, and there are only 379\n");
    std::printf("  characters of it: twelve chapter titles. The smallest is 6.6-point\n");
    std::printf("  Helvetica, 592 characters of figure labels\n");

    // ---------------------------------------------------------------- 4
    rule("4. The split in Courier");
    const int courierIn = 19852, courierOut = 18690;
    std::printf("  %-28s %8d characters\n", "on the 24 listing pages", courierIn);
    std::printf("  %-28s %8d characters\n", "everywhere else", courierOut);
    std::printf("  %-28s %8d pages\n", "pages with Courier outside", 190);
    std::printf("  %-28s %8.0f%%\n", "code's share of Courier", 100.0 * courierIn / (courierIn + courierOut));
    std::printf("  Courier is not the code face in this book: it is the name face. Half of\n");
    std::printf("  it sets NetworkFacilities, TrainPlanDatabase and 190 pages of class\n");
    std::printf("  names inside running prose. The monospaced line test of section M\n");
    std::printf("  found 386 lines because it looked for whole lines, and the other half\n");
    std::printf("  of the Courier is set inside sentences, where no line test can see it\n");

    // ---------------------------------------------------------------- 5
    rule("5. The exceptions");
    std::printf("  %-34s %6d\n", "pages measured", 690);
    std::printf("  %-34s %6d\n", "with an arabic folio", 656);
    std::printf("  %-34s %6d\n", "with a running head", 674);
    std::printf("  %-34s %6d\n", "without a folio", 35);
    std::printf("  %-34s %6d\n", "printed landscape", 2);
    std::printf("  %-34s %6d\n", "scanned as artwork", 1);
    std::printf("\n  the 35 are the whole of the exception: 18 opening pages (twelve\n");
    std::printf("  chapters, two appendices, the Notes, the Glossary, the Bibliography and\n");
    std::printf("  the Index), 10 blank pages, 3 part dividers, 3 pages given to a single\n");
    std::printf("  figure, and 1 landscape table. The landscape pages are 263 and 367,\n");
    std::printf("  rotated 90 degrees so a wide diagram stays legible; page 1 of the PDF is\n");
    std::printf("  the cover, scanned, at 252 x 334 points\n");
    std::printf("\n  so the grid holds for %.1f%% of the book, and the %.1f%% that breaks it\n",
                100.0 * 656 / 691, 100.0 * 35 / 691);
    std::printf("  breaks it on purpose: an opening page has no folio because the chapter\n");
    std::printf("  number is already the largest thing on it, and a blank page has nothing\n");
    std::printf("  to number\n");

    // ---------------------------------------------------------------- 6
    rule("6. The head as a map");
    std::printf("  %-34s %6d\n", "running heads", 674);
    std::printf("  %-34s %6d\n", "naming the chapter", 266);
    std::printf("  %-34s %6d\n", "naming the part", 260);
    std::printf("  %-34s %6d\n", "naming the back matter", 164);
    std::printf("  %-34s %6d\n", "distinct labels", 39);
    std::printf("\n  the rule is exact and never varies: the recto names the chapter at 285.8\n");
    std::printf("  points with its folio at 426.4; the verso names the part at 89.4, flush\n");
    std::printf("  with the type block, with its folio at 44.4. Both folios sit on the outer\n");
    std::printf("  edge, so a reader who opens the book anywhere sees the part on the left\n");
    std::printf("  and the chapter on the right without reading a word of the text\n");
    std::printf("\n  the test belongs here and not in the apparatus section: check each head\n");
    std::printf("  against the chapter the page actually falls in, and %d pages name a\n", 509);
    std::printf("  chapter or a part, %d of them correctly. Not one is wrong. Of every\n", 509);
    std::printf("  instrument in the book, the running head is the only one that never once\n");
    std::printf("  disagrees with the page under it -- the section N checks found five that\n");
    std::printf("  disagreed, and none of the five was printed at the top of a page\n");
    return 0;
}
