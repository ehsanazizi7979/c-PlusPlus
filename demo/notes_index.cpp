// ---------------------------------------------------------------------------
// Notes
//
// Twenty-four pages of numbered endnotes, 424 of them, and the only part of the
// book that shows its working. Each note is a full citation on first use and a
// short form after that -- "Brooks. No Silver Bullet, p. 11." -- or plain
// "Ibid." when the page number is the only thing that changed.
//
// The notes are data, and this program interrogates them the way the printed
// page cannot:
//
//   1  What a note looks like, quoted
//   2  A census: entries, highest number, holes in the numbering
//   3  When the cited works were published
//   4  The conventions: Ibid., short forms, URLs, entries with no year at all
//   5  The two silences: Chapter 11, and the four dividers
//   6  One section, one decade, on request
//
// Counts and year lists are transcribed from the Notes section (pages 567-590).
// The note texts themselves are not reproduced here; the appendix's own words
// are quoted verbatim in section 1.
//
// Build:  g++ -std=c++17 -O2 -Wall -Wextra -o notes_index notes_index.cpp
// ---------------------------------------------------------------------------

#include <algorithm>
#include <iomanip>
#include <iostream>
#include <map>
#include <string>
#include <vector>

struct Section {
    const char* title;
    int entries;                 // notes printed
    int highest;                 // highest number printed
    std::vector<int> missing;    // numbers skipped inside the range
    std::vector<int> years;      // every year named in a citation, in order
    int ibid;                    // entries that begin with "Ibid"
    int url;                     // entries that give a URL
};

static const std::vector<Section> SECTIONS = {
    {"Preface", 1, 1, {}, {1985}, 0, 0},
    {"Section I: Concepts", 1, 1, {}, {1986}, 0, 0},
    {"Chapter 1: Complexity", 43, 43, {}, {1987, 1981, 1985, 1986, 1992, 1985, 1982, 1992, 1986, 1956, 1979, 1985, 1988, 1988, 1986, 1987, 1985, 1979, 1978, 1988, 1983, 1986, 1972, 1986, 1975, 1983, 1971, 1982, 1981, 1984, 1985, 1993, 1985, 1991, 1984}, 2, 0},
    {"Chapter 2: The Object Model", 76, 85, {1, 13, 14, 15, 16, 17, 55, 70, 75}, {1981, 1987, 1984, 1986, 1983, 1986, 1987, 1984, 1988, 1982, 1968, 1982, 1979, 1977, 1980, 1984, 1981, 1987, 1988, 1976, 1981, 1987, 1979, 1986, 1979, 1988, 1985, 1979, 1989, 1979, 1985, 1988, 1986, 1986, 1972, 1986, 1985, 1986, 1988, 1989, 1987, 1986, 1988, 1981, 1988, 1978, 1980, 1978, 1985, 1983, 1986, 1988, 1984, 1982, 1992, 1981, 1989, 1989, 1986, 1989, 1983, 1986, 1987, 1987, 1981}, 2, 1},
    {"Chapter 3: Classes and Objects", 44, 63, {5, 15, 23, 24, 26, 27, 28, 35, 36, 37, 38, 39, 42, 43, 46, 47, 48, 49, 50}, {1977, 1981, 1988, 1988, 1982, 1989, 1993, 1990, 1993, 1986, 1986, 1981, 1986, 1991, 1986, 1991, 1987, 1986, 1989, 1988, 1983, 1985, 1986, 1983, 1986, 1988, 1988, 1988, 1986, 1981, 1979, 1988, 1988, 1988, 1988, 1986, 1989, 1992, 1989}, 2, 1},
    {"Chapter 4: Classification", 58, 65, {1, 6, 7, 14, 43, 46, 62}, {1983, 1979, 1984, 1985, 1988, 1984, 1989, 1989, 1954, 1979, 1966, 1984, 1987, 1986, 1987, 1984, 1969, 1986, 1984, 1992, 1980, 1988, 1988, 1987, 1990, 1992, 1990, 1992, 1989, 1989, 1988, 1994, 1990, 1989, 1983, 1984, 1985, 1986, 1990, 1984, 1989, 1986, 1988, 1986, 1991, 1989, 1990, 1992, 1986, 1988, 1992, 2006}, 1, 1},
    {"Section II: Method", 1, 1, {}, {1985}, 0, 0},
    {"Chapter 5: Notation", 91, 101, {6, 7, 8, 9, 10, 11, 12, 13, 14, 15}, {1988, 1958, 1987, 1988, 1988, 1992, 2005, 2005, 2005, 2004}, 42, 0},
    {"Chapter 6: Process", 32, 56, {3, 4, 5, 7, 8, 10, 11, 12, 14, 17, 18, 19, 20, 21, 22, 23, 25, 26, 27, 28, 36, 37, 49, 50}, {1975, 1991, 1984, 1986, 1988, 1988, 1992, 1990, 1989, 2004, 2007, 2007, 2004, 2004, 1999, 1999, 2002, 2006, 2007, 2000, 2000, 1995, 2001, 2007, 2003, 2004, 2002, 2006, 2001, 1996, 2001, 1995, 2000}, 0, 6},
    {"Chapter 7: Pragmatics", 30, 30, {}, {2005, 2006, 2007, 2005, 1984, 1991, 1988, 1978, 1989, 1988, 1993, 1992, 1994, 1993, 2002, 2005, 2002, 2002, 2004, 1986, 1992, 1990, 2005, 2007, 1995, 1989, 2002, 2005}, 1, 2},
    {"Section III: Applications", 1, 1, {}, {1970}, 0, 0},
    {"Chapter 8: System Architecture: Satellite-Based Navigation", 12, 12, {}, {2006, 2003, 2004, 2003, 2003, 2007, 2005, 2004, 2003, 1994}, 5, 1},
    {"Chapter 9: Control System: Traffic Management", 3, 3, {}, {1988, 1989, 1981}, 0, 0},
    {"Chapter 10: Artificial Intelligence: Cryptanalysis", 10, 10, {}, {1988, 1991, 1982, 1986, 1988}, 3, 0},
    {"Chapter 12: Web Application: Vacation Tracking System", 5, 5, {}, {2003, 2003, 1995, 2003, 2002}, 0, 0},
    {"Appendix A: Object-Oriented Programming Languages", 20, 20, {}, {1980, 1979, 1982, 1989, 1984, 1983, 1990, 2000, 1989, 1990, 2003, 1991, 1994, 2007, 1998, 1998}, 0, 5},
};

static void heading(const std::string& text) {
    std::cout << "\n" << text << "\n" << std::string(text.size(), '-') << "\n";
}

static int total(const std::vector<Section>& v, int Section::*field) {
    int n = 0;
    for (const Section& s : v) n += s.*field;
    return n;
}

int main() {
    std::cout << "Notes - companion program\n";
    std::cout << "=========================\n";

    const int notes = total(SECTIONS, &Section::entries);
    std::vector<int> allYears;
    for (const Section& s : SECTIONS)
        allYears.insert(allYears.end(), s.years.begin(), s.years.end());
    std::sort(allYears.begin(), allYears.end());

    heading("1.  What a note looks like");
    std::cout << "  Chapter 1, first three notes, as printed:\n\n";
    std::cout << "    [1] Brooks, F. April 1987. No Silver Bullet: Essence and Accidents of\n";
    std::cout << "        Software Engineering. IEEE Computer vol. 20(4), p. 12.\n";
    std::cout << "    [2] Peters, L. 1981. Software Design. New York, NY: Yourdon Press, p. 22.\n";
    std::cout << "    [3] Brooks. No Silver Bullet, p. 11.\n\n";
    std::cout << "  Note [3] is the whole point of a note section: same work, same year, and\n";
    std::cout << "  a different page, so the book prints a short form rather than repeat the\n";
    std::cout << "  citation. When even the work is unchanged it prints \"" << "Ibid." << "\", which is\n";
    std::cout << "  what " << total(SECTIONS, &Section::ibid) << " of the " << notes << " notes begin with.\n";

    heading("2.  A census");
    std::cout << "  " << std::setw(46) << std::left << "section" << std::setw(8) << "notes"
              << std::setw(8) << "highest" << "holes\n";
    for (const Section& s : SECTIONS) {
        std::string title = s.title;
        if (title.size() > 44) title = title.substr(0, 43) + "~";
        std::cout << "  " << std::setw(46) << std::left << title << std::setw(8) << s.entries
                  << std::setw(8) << s.highest << s.missing.size() << "\n";
    }
    std::cout << "  " << std::setw(46) << std::left << "total" << notes << "\n";
    std::cout << "\n  Preface and the three section dividers carry a single unnumbered note each,\n";
    std::cout << "  which is why their highest number is 1 rather than 0.\n";

    heading("3.  When the cited works were published");
    std::map<int, int> decades;
    for (int y : allYears) decades[(y / 10) * 10] += 1;
    int peak = 0;
    for (const auto& kv : decades) peak = std::max(peak, kv.second);
    for (const auto& kv : decades) {
        std::cout << "  " << kv.first << "s  " << std::setw(4) << std::right << kv.second
                  << "  " << std::left << std::string(kv.second * 60 / peak, '#') << "\n";
    }
    std::cout << "\n  " << allYears.size() << " years are named across the " << notes
              << " notes (" << allYears.front() << " to " << allYears.back() << "). The 1980s\n";
    std::cout << "  dominate, and the 2000s are almost all in the last three chapters and\n";
    std::cout << "  Appendix A -- the book was revised, not rewritten.\n";

    heading("4.  The conventions");
    std::cout << "  " << std::setw(34) << std::left << "entries beginning \"Ibid.\"" << total(SECTIONS, &Section::ibid) << "\n";
    std::cout << "  " << std::setw(34) << std::left << "entries giving a URL" << total(SECTIONS, &Section::url) << "\n";
    std::cout << "  " << std::setw(34) << std::left << "years named" << allYears.size() << "\n";
    std::cout << "  " << std::setw(34) << std::left << "entries naming no year" << notes - allYears.size() << "\n\n";
    std::cout << "  An entry that names no year is not an omission: it is a short form, an\n";
    std::cout << "  \"Ibid.\", or a page reference into a work cited earlier in the same chapter.\n";
    for (const Section& s : SECTIONS) {
        if (std::string(s.title).rfind("Chapter 5", 0) == 0) {
            std::cout << "  Chapter 5 is the extreme case: " << s.entries << " notes, only "
                      << s.years.size() << " years named,\n  and " << s.ibid
                      << " of them \"Ibid.\" -- a plate list for eighty figures rather than\n";
            std::cout << "  a bibliography.\n";
        }
    }

    heading("5.  The silences");
    std::cout << "  There is no Chapter 11 in the notes. The chapter on the weather station,\n";
    std::cout << "  which cites seven works in Appendix B, is footnoted nowhere.\n";
    for (const Section& s : SECTIONS) {
        if (s.entries == 1)
            std::cout << "  " << std::setw(28) << std::left << s.title << "one unnumbered note\n";
    }
    std::cout << "\n  Section dividers get a note of their own when the book quotes something\n";
    std::cout << "  on the divider page -- Wagner on Section I, Minsky on Section III.\n";

    heading("6.  One section, one decade");
    const std::string wanted = "Chapter 6: Process";
    const int decade = 2000;
    std::cout << "  " << wanted << " in the " << decade << "s:\n\n";
    for (const Section& s : SECTIONS) {
        if (wanted != s.title) continue;
        std::vector<int> hits;
        for (int y : s.years) if (y / 10 * 10 == decade) hits.push_back(y);
        std::sort(hits.begin(), hits.end());
        std::cout << "    " << hits.size() << " of " << s.years.size() << " named years: ";
        for (int y : hits) std::cout << y << " ";
        std::cout << "\n\n";
        std::cout << "  That is the largest 2000s share of any chapter, and " << s.missing.size()
                  << " of its numbers\n";
        std::cout << "  -- holes between [1] and [" << s.highest << "] -- are missing from the printed\n";
        std::cout << "  sequence. Chapter 6 is where the third edition's revision shows most plainly:\n";
        std::cout << "  the process chapter reads the agile literature, and its older notes did not\n";
        std::cout << "  survive the rewrite.\n";
    }

    heading("What the notes ask you to notice");
    std::cout << "  A note section is usually apparatus. This one is evidence. It records what\n";
    std::cout << "  the book was reading while it was being revised -- INCOSE handbooks (2004,\n";
    std::cout << "  2006), the UML 2.0 Superstructure Specification, agilemanifesto.org -- beside\n";
    std::cout << "  what it was reading in 1986: Brooks 1975, Parnas and Clements on faking a\n";
    std::cout << "  rational design process, Gilb 1988. The decade histogram is that seam: 173 of\n";
    std::cout << "  the 305 named years are in the 1980s, and the 2000s cluster in Chapters 6, 7\n";
    std::cout << "  and 8 -- process, pragmatics and system architecture.\n";
    return 0;
}
