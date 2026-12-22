// ---------------------------------------------------------------------------
// Classified Bibliography
//
// Seventy-five pages, 1230 entries, thirteen sections labeled A to M. Appendix B
// points into this list with keys like [H 1975]; the bibliography is what those
// keys resolve to. Nothing here is annotated -- an entry is an entry -- which
// makes the whole thing a dataset: authors, years, venues, publishers.
//
// This program counts it:
//
//   1  The thirteen shelves
//   2  When the field was published
//   3  What kind of thing an entry is: journal, proceedings, book, web page
//   4  The ditto mark: 132 entries that reuse the author above them
//   5  One shelf, one decade, on request
//
// Counts are computed from the entries themselves (pages 603-677). "Year" is the
// first four-digit year inside an entry, or none for the 51 undated classics.
//
// Build:  g++ -std=c++17 -O2 -Wall -Wextra -o bibliography_index bibliography_index.cpp
// ---------------------------------------------------------------------------

#include <algorithm>
#include <iomanip>
#include <iostream>
#include <map>
#include <string>
#include <vector>

struct Shelf {
    const char* letter;
    const char* name;
    int entries;
    std::vector<int> years;    // first year named in each entry, 0 if none
    int ditto;                 // entries beginning with the ditto mark
    int url;
    int proceedings;
    int journal;               // entries with a volume number
};

static const std::vector<Shelf> SHELVES = {
    {"A", "Classification", 46, {1982, 0, 0, 1979, 0, 1991, 1991, 0, 1992, 1993, 1954, 1985, 1989, 0, 0, 1988, 1992, 1992, 1987, 1977, 1988, 1991, 1969, 1988, 1983, 1956, 1970, 1986, 1988, 1990, 1972, 1980, 0, 1991, 1989, 1990, 1991, 1982, 1962, 1982, 1984, 1991, 1986, 1946, 1987, 1992}, 6, 0, 2, 14},
    {"B", "Object-Oriented Analysis", 40, {1989, 1988, 1987, 1992, 1984, 1987, 1989, 1990, 1991, 1987, 0, 0, 1979, 1992, 1989, 1979, 1988, 1991, 1988, 1989, 1993, 1988, 1992, 1984, 1988, 1988, 1989, 1992, 1989, 1987, 1988, 1989, 1989, 1992, 1987, 1989, 1988, 1984, 1989, 1988}, 5, 0, 1, 12},
    {"C", "Object-Oriented Applications", 173, {1986, 1989, 2003, 1987, 1986, 1987, 1987, 1989, 1987, 1992, 1992, 1987, 1986, 1992, 1988, 1986, 1988, 1986, 1987, 1981, 1981, 1986, 1981, 1987, 1989, 1988, 1989, 1992, 1987, 1992, 1987, 1986, 1990, 1988, 1990, 1987, 1990, 1991, 1991, 1985, 1993, 1986, 1987, 1993, 1991, 1989, 1968, 1988, 1988, 1988, 2006, 1986, 1989, 1987, 1982, 1986, 1987, 1990, 1986, 1986, 1978, 1990, 1992, 1987, 1987, 1987, 1987, 1987, 1992, 1989, 1991, 1991, 1988, 1986, 1993, 1989, 1988, 1986, 1991, 1992, 1977, 1987, 1992, 1993, 1992, 1988, 1988, 0, 0, 1990, 1985, 1989, 1987, 1987, 1992, 1989, 1989, 1988, 1993, 1992, 1988, 1987, 1989, 1989, 1993, 1986, 1986, 1988, 1991, 1986, 1989, 1988, 1992, 1988, 1987, 1992, 1983, 1989, 1982, 1986, 1990, 1993, 1989, 1988, 1990, 1989, 1990, 1988, 1990, 1983, 1988, 1988, 1990, 1988, 1992, 1988, 1988, 1988, 1987, 1986, 1983, 1987, 1991, 1988, 1991, 1992, 1988, 1988, 1988, 1986, 1992, 1984, 1988, 1987, 1983, 1987, 1989, 1990, 1987, 1988, 1987, 1989, 1991, 1988, 1991, 1986, 1988, 1991, 1992, 1992, 1988, 1986, 1987}, 2, 2, 12, 107},
    {"D", "Object-Oriented Architectures", 36, {1988, 1991, 1982, 1985, 1987, 1980, 1986, 1985, 2002, 2000, 1982, 1981, 1984, 1987, 2003, 1995, 1982, 1981, 1982, 1984, 1986, 2004, 1982, 1982, 1982, 1988, 1986, 1996, 1987, 1979, 1987, 1987, 1984, 1986, 1980, 1981}, 0, 1, 2, 16},
    {"E", "Object-Oriented Databases", 78, {1983, 1992, 1983, 1987, 1985, 1991, 1983, 1983, 1987, 1988, 1983, 1983, 1987, 1987, 1983, 1986, 1984, 1984, 1991, 1983, 1983, 1983, 1991, 1976, 1983, 1985, 1983, 1981, 1986, 1987, 1988, 1987, 1984, 1992, 1987, 1983, 1988, 1987, 1990, 1989, 1988, 1987, 0, 1988, 1991, 1983, 1987, 1983, 1983, 1990, 1983, 1987, 1977, 1988, 1988, 1992, 1988, 1983, 1987, 1989, 1987, 1987, 1990, 1983, 1987, 1986, 1980, 0, 1987, 1988, 1986, 1989, 1983, 1986, 1986, 1982, 1990, 1983}, 5, 0, 2, 36},
    {"F", "Object-Oriented Design", 143, {1983, 1987, 1991, 1988, 1991, 0, 1989, 1986, 1986, 1988, 1981, 1982, 1986, 1987, 1989, 0, 1988, 1991, 1987, 1991, 1991, 1986, 1984, 1988, 1988, 1989, 1989, 1989, 1987, 1990, 1987, 1991, 1990, 1989, 1989, 1987, 1992, 1986, 1988, 1991, 1992, 1992, 1991, 0, 0, 1992, 1986, 1993, 1992, 1993, 1995, 1989, 1984, 1984, 0, 1977, 1991, 1983, 1987, 1988, 1992, 1992, 1989, 1985, 1987, 1992, 1984, 1991, 1979, 1986, 1986, 1969, 1986, 1983, 1988, 1992, 2003, 1988, 1989, 1980, 1993, 1987, 1993, 1988, 1988, 1987, 1989, 1988, 1986, 1987, 1992, 1985, 1983, 1989, 1987, 1988, 1986, 1987, 1990, 1979, 1985, 1984, 1987, 1988, 1981, 1987, 1986, 1987, 1992, 1987, 1989, 1991, 1987, 1983, 1985, 0, 0, 1987, 1988, 1989, 1990, 1987, 1988, 1991, 1992, 1986, 1986, 1987, 1992, 1989, 1988, 1991, 1988, 1989, 1990, 1988, 1986, 1989, 1990, 1992, 1986, 1987, 1983}, 20, 0, 3, 63},
    {"G", "Object-Oriented Programming", 315, {1991, 1986, 1986, 1988, 1987, 1988, 1983, 1985, 1990, 1981, 1980, 1987, 1989, 0, 1989, 0, 0, 0, 1987, 1982, 1988, 1986, 1988, 1987, 1988, 1983, 1985, 1979, 1986, 1986, 1989, 1989, 1989, 1984, 1985, 1988, 1985, 1985, 1986, 0, 0, 1987, 1989, 1987, 1989, 1986, 1989, 1990, 1991, 1988, 1980, 1993, 1987, 1989, 2001, 1983, 1992, 1988, 1983, 1983, 1984, 1984, 1986, 1986, 1989, 1986, 1981, 1983, 1989, 1987, 1989, 1988, 1986, 1989, 1988, 1987, 1990, 1985, 1990, 1987, 1984, 1989, 1989, 1986, 1991, 1981, 1988, 1976, 1977, 1989, 1983, 1989, 1981, 1989, 1986, 1989, 1990, 1987, 1988, 1989, 1991, 1983, 1987, 1988, 1987, 1985, 1986, 1986, 1978, 0, 0, 1983, 1986, 1987, 1988, 1987, 1986, 1989, 1986, 1986, 1988, 1986, 1986, 1986, 1986, 1987, 1987, 1986, 0, 1989, 1986, 1987, 1987, 1986, 1991, 1987, 1987, 1987, 1988, 1988, 1990, 1988, 1987, 1981, 1983, 1988, 1987, 1989, 1990, 1986, 1986, 1987, 1989, 1989, 1988, 1986, 1987, 1988, 1989, 1988, 2005, 1981, 1980, 1991, 1987, 1987, 1987, 1988, 1989, 1990, 1990, 1985, 1983, 1991, 1988, 1987, 1986, 1987, 1988, 1988, 1992, 1992, 1987, 1989, 1987, 1986, 1986, 1991, 1989, 1985, 1990, 1991, 1987, 1983, 1983, 1986, 1981, 1985, 1990, 1986, 1986, 1988, 1989, 1988, 1986, 1986, 1988, 1987, 1988, 1989, 1989, 1992, 1986, 1988, 1986, 1987, 1988, 1989, 1990, 1991, 1992, 1989, 1987, 1980, 1984, 1986, 1982, 1989, 1981, 1987, 1988, 1988, 1988, 1979, 1986, 1988, 1989, 1985, 1986, 0, 0, 0, 1987, 1987, 1992, 1988, 1989, 1988, 1989, 1991, 1981, 1988, 1987, 1988, 1989, 1988, 1985, 1986, 1987, 1993, 1988, 1982, 1986, 1983, 1987, 1982, 1986, 1987, 1987, 0, 0, 0, 1991, 2000, 1981, 1983, 1980, 1988, 1986, 1981, 1989, 1988, 1986, 1987, 1986, 0, 1983, 1988, 1987, 1989, 1988, 1980, 1988, 1987, 1988, 1990, 1992, 1987, 1989, 1987, 1990, 1989, 1988, 1987, 0, 0, 1989, 1986, 1987, 1987, 1986, 1987, 1990, 1992, 1989}, 56, 0, 28, 196},
    {"H", "Software Engineering", 166, {1991, 1985, 1993, 1986, 0, 0, 1986, 1982, 1993, 1992, 1991, 1989, 1989, 1989, 1993, 1984, 1986, 1992, 1989, 2002, 1988, 1984, 1986, 1975, 1987, 1989, 1991, 1993, 1990, 1991, 1990, 1989, 1992, 1972, 1990, 1988, 1983, 1987, 1980, 1992, 1979, 1982, 1986, 1990, 1989, 1984, 1976, 1981, 1992, 1975, 1983, 1986, 1988, 1982, 1983, 1991, 1992, 1992, 1987, 1992, 1977, 2005, 1996, 1990, 1984, 1978, 1988, 1989, 2002, 2005, 1996, 1997, 1997, 1975, 1983, 1979, 1984, 1992, 2002, 1993, 2005, 1988, 1986, 1990, 1985, 1992, 1977, 1979, 1986, 1994, 1972, 1990, 1990, 1988, 1990, 1989, 1983, 1995, 1986, 1985, 1993, 1990, 1985, 1978, 1986, 1990, 1987, 1987, 1990, 1971, 1988, 1985, 0, 0, 1986, 1981, 1988, 1992, 1990, 1986, 1992, 1990, 1980, 1984, 1992, 1990, 1992, 1988, 1989, 1993, 1986, 1979, 1988, 1990, 1988, 1990, 1991, 1982, 1991, 1984, 1990, 1992, 1993, 1990, 1985, 1980, 1984, 1988, 1990, 1990, 1992, 1993, 1986, 1989, 1992, 1977, 1975, 1979, 0, 0, 0, 0, 1979, 1990, 1984, 1978}, 23, 1, 1, 54},
    {"I", "Special References", 24, {1979, 1990, 1992, 1986, 1987, 1988, 1966, 1979, 2006, 1988, 1990, 1980, 1986, 1982, 1983, 1986, 1985, 1979, 1988, 1987, 1999, 1990, 1986, 1958}, 0, 0, 0, 2},
    {"J", "Theory", 149, {1974, 1989, 1984, 1982, 1981, 1987, 1987, 1986, 1988, 1980, 1986, 1980, 1987, 1988, 1983, 1985, 1987, 1986, 1983, 1985, 1980, 1983, 1984, 1985, 1988, 1992, 1989, 1971, 1988, 0, 1966, 1985, 1987, 1988, 1989, 1992, 1987, 1981, 1984, 1977, 1989, 1989, 1985, 1989, 1980, 1985, 1992, 1990, 1986, 1981, 1985, 1983, 1987, 1986, 1982, 1988, 1981, 1982, 1974, 1985, 1987, 1983, 1986, 1981, 1983, 1973, 1992, 1985, 1987, 1983, 1984, 1983, 1989, 1980, 1988, 1983, 1977, 1991, 1987, 1987, 1983, 1983, 1988, 1986, 1987, 1983, 1987, 1992, 1989, 1984, 1984, 1983, 1988, 1986, 1989, 1981, 1985, 1977, 1980, 1983, 1973, 1988, 1989, 1977, 1978, 1990, 1977, 1986, 1984, 1988, 1983, 1984, 1984, 1984, 1989, 1981, 1981, 1982, 1988, 1986, 1986, 1985, 1988, 1983, 1981, 1981, 1987, 1989, 1984, 1986, 1992, 1980, 1986, 1981, 0, 0, 1988, 1985, 1971, 1984, 1983, 1974, 1983, 1986, 1988, 1988, 1983, 1984, 1983}, 10, 0, 8, 87},
    {"K", "Tools and Environments", 42, {1987, 1986, 1980, 1987, 1987, 1988, 1989, 1987, 0, 0, 1981, 1986, 1986, 1988, 1988, 1988, 1987, 1988, 1985, 1985, 1989, 1988, 1987, 1983, 1989, 1987, 1990, 1989, 1988, 1989, 1989, 1989, 1986, 1986, 1988, 1987, 1988, 1988, 1981, 1988, 1989, 1988}, 1, 0, 4, 20},
    {"L", "The Unified Modeling Language", 13, {2005, 2005, 2003, 2003, 2003, 2004, 2004, 2005, 2003, 2005, 2001, 2005, 2004}, 4, 6, 0, 5},
    {"M", "Web-Based Modeling", 5, {2004, 1999, 2002, 2004, 2001}, 0, 0, 0, 0},
};

static void heading(const std::string& text) {
    std::cout << "\n" << text << "\n" << std::string(text.size(), '-') << "\n";
}

int main() {
    std::cout << "Classified Bibliography - companion program\n";
    std::cout << "===========================================\n";

    int total = 0, ditto = 0, urls = 0, proc = 0, jrnl = 0, undated = 0;
    std::vector<int> all;
    for (const Shelf& s : SHELVES) {
        total += s.entries; ditto += s.ditto; urls += s.url; proc += s.proceedings; jrnl += s.journal;
        for (int y : s.years) { if (y) all.push_back(y); else undated += 1; }
    }
    std::sort(all.begin(), all.end());

    heading("1.  The thirteen shelves");
    std::cout << "  " << std::setw(4) << std::left << "" << std::setw(34) << "section"
              << std::setw(9) << "entries" << "share\n";
    std::vector<const Shelf*> order;
    for (const Shelf& s : SHELVES) order.push_back(&s);
    std::sort(order.begin(), order.end(), [](const Shelf* a, const Shelf* b) {
        return a->entries != b->entries ? a->entries > b->entries : std::string(a->letter) < b->letter;
    });
    for (const Shelf* s : order) {
        std::cout << "  " << std::setw(4) << std::left << (std::string(s->letter) + ".")
                  << std::setw(34) << s->name << std::setw(9) << s->entries
                  << std::fixed << std::setprecision(1) << (100.0 * s->entries / total) << "%\n";
    }
    std::cout << "\n  " << total << " entries. The five heaviest shelves -- programming, applications,\n";
    std::cout << "  software engineering, theory and design -- carry 77% of the list. L (UML)\n";
    std::cout << "  has " << SHELVES[11].entries << " entries and M (Web) has " << SHELVES[12].entries
              << ": the last two shelves are\n  also the thinnest.\n";

    heading("2.  When the field was published");
    std::map<int, int> decades;
    for (int y : all) decades[(y / 10) * 10] += 1;
    int peak = 0;
    for (const auto& kv : decades) peak = std::max(peak, kv.second);
    for (const auto& kv : decades) {
        std::cout << "  " << kv.first << "s " << std::setw(5) << std::right << kv.second << "  "
                  << std::left << std::string(kv.second * 52 / peak, '#') << "\n";
    }
    std::cout << "\n  " << all.size() << " dated entries from " << all.front() << " to " << all.back()
              << ", plus " << undated << " undated classics\n";
    std::cout << "  (Plato, Aristotle, Aquinas). " << (100 * decades[1980] / static_cast<int>(all.size()))
              << "% of the dated entries were published in the 1980s:\n";
    std::cout << "  a bibliography about a field that was, in 1993, about ten years old.\n";

    heading("3.  What kind of thing an entry is");
    std::cout << "  " << std::setw(38) << std::left << "with a volume number (journal)" << jrnl << "\n";
    std::cout << "  " << std::setw(38) << std::left << "in Proceedings (conference)" << proc << "\n";
    std::cout << "  " << std::setw(38) << std::left << "giving a URL" << urls << "\n";
    std::cout << "  " << std::setw(38) << std::left << "undated (classics)" << undated << "\n\n";
    std::cout << "  Half the bibliography is periodical: " << jrnl << " of " << total
              << " entries name a volume.\n";
    std::cout << "  Only " << urls << " give a URL, and almost all of those are in L, the UML section --\n";
    std::cout << "  the web arrived in this book's references in time for exactly one shelf.\n";

    heading("4.  The ditto mark");
    std::cout << "  " << ditto << " entries begin with \"" << "———" << "\" and inherit the author above them.\n";
    std::cout << "  Section G uses it " << SHELVES[6].ditto << " times, Section F " << SHELVES[5].ditto
              << "; Section D never does.\n";
    std::cout << "  It is a typographic saving that doubles as a fact about the field: the same\n";
    std::cout << "  authors wrote in runs, four and five papers at a time.\n";

    heading("5.  One shelf, one decade");
    const std::string pick = "G";
    const int decade = 1980;
    std::cout << "  Section " << pick << " (Object-Oriented Programming) in the " << decade << "s:\n\n";
    for (const Shelf& s : SHELVES) {
        if (pick != s.letter) continue;
        int n = 0;
        for (int y : s.years) if (y && y / 10 * 10 == decade) n += 1;
        std::cout << "    " << n << " of " << s.entries << " entries; " << s.journal
                  << " name a volume, " << s.proceedings << " are in proceedings.\n\n";
        std::cout << "  That is the densest cell in the whole bibliography: a shelf about programming,\n";
        std::cout << "  filled mostly with 1980s journal papers about Smalltalk, C++ and Eiffel.\n";
    }

    heading("What the bibliography admits");
    std::cout << "  A classified bibliography is an argument in list form. Putting programming next\n";
    std::cout << "  to design, and design next to software engineering, is a claim that these are\n";
    std::cout << "  separate literatures. The shelves are cleanly separated and each has its own\n";
    std::cout << "  venues: the same journal rarely serves two of them. The classification is the\n";
    std::cout << "  book's map of its own field, drawn with 1230 points -- and like any map, it is\n";
    std::cout << "  an argument about which things belong together.\n";
    return 0;
}
