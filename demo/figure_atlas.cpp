// figure_atlas.cpp — companion program for The Figures (§ H)
//
// Every other program in this companion counted words. This one counts the 219
// pictures: how many per chapter, how big they are in pixels, how heavy they are
// in kilobytes, and how much caption each one carries.
//
// Build: g++ -std=c++17 -O2 -Wall -Wextra -o figure_atlas figure_atlas.cpp
// Run:   ./figure_atlas

#include <algorithm>
#include <iomanip>
#include <iostream>
#include <cstdio>
#include <string>
#include <vector>

namespace {

struct Chapter {
    std::string name;
    int pages;
    int figures;
    int kilobytes;
};

struct Figure {
    std::string tag;
    int width;
    int height;
    int kilobytes;
    int caption;
};

// Census taken from the 219 figures embedded in this companion.
const std::vector<Chapter> CHAPTERS = {
    {"1  Complexity", 26, 4, 133},
    {"2  The Object Model", 46, 13, 228},
    {"3  Classes and Objects", 46, 12, 275},
    {"4  Classification", 24, 1, 48},
    {"5  Notation", 100, 80, 1455},
    {"6  Process", 56, 7, 98},
    {"7  Pragmatics", 27, 0, 0},
    {"8  Satellite Navigation", 41, 14, 512},
    {"9  Traffic Management", 38, 13, 419},
    {"10 Cryptanalysis", 36, 16, 467},
    {"11 Weather Station", 40, 31, 448},
    {"12 Vacation Tracking", 48, 26, 690},
    {"A  Languages", 20, 2, 45},
    {"B  Further Reading", 9, 0, 0},
};

const std::vector<Figure> HEAVIEST = {
    {"Figure 8-6", 588, 1017, 93, 231},
    {"Figure 8-7", 672, 1039, 76, 323},
    {"Figure 9-1", 723, 953, 75, 275},
    {"Figure 12-26", 792, 644, 74, 279},
    {"Figure 12-20", 763, 583, 66, 444},
    {"Figure 9-3", 779, 828, 62, 242},
    {"Figure 10-8", 798, 760, 60, 242},
};

const std::vector<Figure> EXTREMES = {
    {"Figure 1-3", 1180, 591, 28, 272},
    {"Figure 4-1", 1046, 1272, 48, 367},
    {"Figure 11-26", 130, 316, 8, 242},
    {"Figure 12-13", 654, 83, 11, 254},
    {"Figure 5-2", 231, 119, 3, 104},
    {"Figure 2-10", 682, 474, 14, 56},
    {"Figure 9-13", 574, 469, 25, 531},
};

std::string pct(int n, int total) {
    char buf[16];
    std::snprintf(buf, sizeof buf, "%.1f%%", 100.0 * n / total);
    return std::string(buf);
}

std::string bar(int n, int peak) {
    return std::string(static_cast<size_t>(n * 34 / peak), '#');
}

void rule(const std::string& title) {
    std::cout << "\n" << title << "\n" << std::string(title.size(), '-') << "\n";
}

} // namespace

int main() {
    std::cout << "FIGURE ATLAS — the 219 figures of Booch et al., OOAD with Applications, 3rd ed.\n";
    std::cout << "Book pages 3-556; every image the book's own, cropped from the printed page\n";

    int figs = 0, kb = 0, pages = 0;
    for (const auto& c : CHAPTERS) { figs += c.figures; kb += c.kilobytes; pages += c.pages; }

    rule("1. Figures per chapter");
    int peak = 0;
    for (const auto& c : CHAPTERS) peak = std::max(peak, c.figures);
    std::cout << "  " << std::left << std::setw(24) << "section" << std::setw(6) << "figs"
              << std::setw(9) << "of 219" << std::setw(8) << "KB" << "per 10 pp\n";
    for (const auto& c : CHAPTERS) {
        std::cout << "  " << std::left << std::setw(24) << c.name << std::setw(6) << c.figures
                  << std::setw(9) << pct(c.figures, figs)
                  << std::setw(8) << c.kilobytes << std::fixed << std::setprecision(1)
                  << (c.pages ? double(c.figures) * 10 / c.pages : 0.0) << "  "
                  << bar(c.figures, peak) << "\n";
    }
    std::cout << "  " << std::left << std::setw(24) << "all 219" << std::setw(6) << figs << std::setw(9)
              << "100%" << std::setw(8) << kb << std::fixed << std::setprecision(1)
              << (double(figs) * 10 / 689) << "  (figure density over the whole 689-page book)\n";
    (void)pages;
    std::cout << "  Chapter 5 holds 80 of 219 - 36.5%, one figure every 1.25 pages. Chapter 7 holds\n"
                 "  none: management, staffing, metrics and release planning are argued in words\n";

    rule("2. Shape");
    std::cout << "  landscape (wider than tall)   172\n";
    std::cout << "  portrait  (taller than wide)   47\n";
    std::cout << "  square                          0\n";
    std::cout << "  mean aspect ratio            1.76 : 1\n";

    rule("3. The heaviest figures (dense, not merely large)");
    for (const auto& f : HEAVIEST) {
        std::cout << "  " << std::left << std::setw(14) << f.tag << std::setw(12)
                  << (std::to_string(f.width) + "x" + std::to_string(f.height))
                  << std::setw(5) << (" " + std::to_string(f.kilobytes) + "K")
                  << bar(f.kilobytes, HEAVIEST.front().kilobytes) << "\n";
    }
    std::cout << "  the seven heaviest are the dense ones: four are portrait, three landscape, and no\n"
                 "  figure under 588 px wide gets above 66 KB. Weight follows ink, not area - the three\n"
                 "  lightest figures are 3 KB notation sketches in the chapter with eighty of them\n";

    rule("4. Extremes and captions");
    for (const auto& f : EXTREMES) {
        std::cout << "  " << std::left << std::setw(14) << f.tag << std::setw(12)
                  << (std::to_string(f.width) + "x" + std::to_string(f.height))
                  << std::setw(7) << (std::to_string(f.kilobytes) + " KB")
                  << "caption " << f.caption << " chars\n";
    }
    std::cout << "  captions average 239 characters over all 219 figures: 52,284 characters of caption,\n"
                 "  more than the whole index (28,150) and twice the glossary (22,600)\n";

    rule("5. What a figure cannot say");
    std::cout << "  None of the 219 explains itself. Figure 4-1 shows ten trains and the caption says\n"
                 "  \"no right answer\"; the argument is in the sentence, not the drawing. This is the\n"
                 "  only section of the companion that reproduces rather than summarises - and the\n"
                 "  reason it is an index, not a gallery.\n";
    return 0;
}
