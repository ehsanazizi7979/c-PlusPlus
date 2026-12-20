// ---------------------------------------------------------------------------
// Appendix B - Further Reading
//
// The appendix is a pointer list: twelve chapters, 225 bracketed citations, and
// a one-page explanation of a scheme in which [H 1975] means "section H of the
// Classified Bibliography, 1975". A bibliography is data, so the useful thing to
// do with it is query it. This program holds the appendix's own citations and
// answers the questions the appendix leaves implicit:
//
//   1  The scheme, and the thirteen sections it points into
//   2  Chapter by chapter: how much reading, and of what kind
//   3  The chapter-by-section matrix
//   4  What the appendix never recommends
//   5  Works that follow you across chapters
//   6  One chapter, one section, on request
//
// The citation lists are transcribed from Appendix B (pages 557-565); the
// cross-chapter table in section 5 is assembled by hand, because the appendix
// presents its list chapter-major and never indexes it the other way round.
//
// Build:  g++ -std=c++17 -O2 -Wall -Wextra -o reading_map reading_map.cpp
// ---------------------------------------------------------------------------

#include <algorithm>
#include <iomanip>
#include <iostream>
#include <map>
#include <set>
#include <string>
#include <vector>

struct Section { const char* letter; const char* name; };
struct ChapterKeys { int chapter; std::vector<std::string> keys; };   // keys as "H1975"
struct Work { const char* author; std::vector<int> chapters; const char* keys; };

static const std::vector<Section> SECTIONS = {
    {"A", "Classification"},
    {"B", "Object-Oriented Analysis"},
    {"C", "Object-Oriented Applications"},
    {"D", "Object-Oriented Architectures"},
    {"E", "Object-Oriented Databases"},
    {"F", "Object-Oriented Design"},
    {"G", "Object-Oriented Programming"},
    {"H", "Software Engineering"},
    {"I", "Special References"},
    {"J", "Theory"},
    {"K", "Tools and Environments"},
    {"L", "The Unified Modeling Language"},
    {"M", "Web-Based Modeling"},
};

static const std::vector<ChapterKeys> CHAPTERS = {
    {1, {"H1975", "H1987", "H1982", "H1987", "H1982", "H1991", "H1987", "H1992", "A1962", "A1982", "A1985", "I1979", "I1986", "I1985", "A1982", "A1988", "A1992", "A1956", "H1980", "H1978", "H1979", "H1989", "H1984", "H1980", "H1992", "H1990", "H1991", "H1990", "H1979", "H1983", "F1991", "H1993", "I1987"}},
    {2, {"F1979", "F1986", "F1969", "J1984", "H1986", "J1980", "J1982", "F1979", "J1973", "H1990", "C1992", "H1993", "C1993", "C1990", "G1987", "G1987", "E1990", "G1990", "G2000", "G2005", "G1992", "G2001"}},
    {3, {"G1987", "J1987", "G1983", "A1982", "J1983", "G1987", "J1988", "J1989", "G1986", "J1987", "G1986", "G1989", "G1992", "G1988", "G1988", "J1985", "B1992", "F1990", "F1991", "G1986", "G1988a", "G1987"}},
    {4, {"I1979", "I1980", "C1992", "A1969", "A1977", "A1972", "A1982", "I1979", "A1982", "A1987", "A1987", "A1986", "A1983", "A1986", "J1988", "A1984", "A1991", "B1988", "B1989", "B1988", "B1989", "I1990", "A1993", "G1992", "A1992", "A1992", "A1989", "A1990", "A1991", "C1991", "I1979", "A1946", "A1954"}},
    {5, {"L2004", "L2005", "L2005", "L2005", "L2005", "L2003"}},
    {6, {"F1982", "F1986", "F1986a", "F1986b", "F1987", "F1988", "F1988", "F1987", "G1991", "F2003", "F1988", "F1987", "F1984", "F1987", "F1990", "F1992", "F1992", "F1987a", "F1987b", "F1986", "F1993", "G1986", "F1985", "F1984", "F1986", "F1988", "F1988", "F1986", "F1987", "F1987", "F1991", "H1984", "B1991a", "B1991b", "F1992", "F1992", "F1986", "F1987", "F1992", "F1988", "F1991", "F1992", "H1992", "H1988", "H1987", "H1992", "H1986"}},
    {7, {"H1991", "H1992", "H1991", "H1988", "H1989", "H1982", "H1986", "H1989", "H1987", "H1989b", "H1990", "H1990", "H1992", "H1991", "H1992", "H2005", "H2002", "H1994", "H1996", "C1978", "G1977", "G1987", "H2005", "H1989", "H2002", "H1995"}},
    {8, {"C2003", "C2006", "D2000", "D2004", "D1995", "D2003", "H1996", "H1997a", "H1997b", "H2005", "I2006"}},
    {9, {"C1988", "C1989"}},
    {10, {"A1991", "C1988", "J1985", "J1986", "J1981", "J1985", "J1983", "G1989", "I1982", "D1991", "D2002"}},
    {11, {"H1977", "H1982", "H1978", "H1983", "H1983", "H1981", "H1972"}},
    {12, {"M2002", "M1999", "M2001", "M2004", "M2004"}},
};

static const std::vector<Work> CROSS = {
{"Shaw", {2, 4, 10}, "J 1984 · A 1989, A 1990, A 1991"},
    {"Glass", {1, 7, 11}, "H 1982 · H 1982 · H 1983"},
    {"Stroustrup", {2, 3, 6}, "G 2000 · G 1988a · G 1991"},
    {"Meyer", {3, 7}, "J 1987, G 1988, G 1986 · H 1995"},
    {"Simon", {1, 4}, "A 1962, A 1982 · A 1982"},
    {"Alexander", {1, 4}, "I 1979 · I 1979"},
    {"Coad", {3, 4}, "F 1991 · A 1992, A 1993"},
    {"Wirfs-Brock", {3, 4}, "F 1990 · C 1991"},
    {"Booch", {5, 6}, "L 2005 · F 1982"},
    {"Fowler", {5, 6}, "L 2003 · F 1992"},
    {"Kruchten", {6, 8}, "F 2003 · D 1995"},
    {"Parnas", {2, 6}, "F 1979 · H 1986"},
    {"Jones", {1, 7}, "H 1992 · H 1992"},
    {"van Genuchten", {1, 7}, "H 1991 · H 1991"},
    {"Guindon", {1, 6}, "H 1987 · H 1987"},
    {"Allen and Starr", {1, 3}, "A 1982 · A 1982"},
};
static void heading(const std::string& text) {
    std::cout << "\n" << text << "\n" << std::string(text.size(), '-') << "\n";
}

static const Section& section(const std::string& letter) {
    for (const Section& s : SECTIONS) if (letter == s.letter) return s;
    return SECTIONS.front();
}

static std::string letterOf(const std::string& key) { return key.substr(0, 1); }
static std::string yearOf(const std::string& key) { return key.substr(1); }

// ---------------------------------------------------------------------------
// main
// ---------------------------------------------------------------------------

int main() {
    std::cout << "Further Reading - companion program\n";
    std::cout << "==================================\n";

    heading("1.  The scheme");
    std::cout << "  \"References here take the form [<label> <year>]. For example, Brooks\n";
    std::cout << "  [H 1975] refers to his 1975 book, The Mythical Man-Month, in section H\n";
    std::cout << "  (Software Engineering) of the bibliography.\"\n\n";
    std::cout << "  Section of the Classified Bibliography\n";
    for (const Section& s : SECTIONS)
        std::cout << "  " << std::setw(4) << std::left << (std::string(s.letter) + ".") << s.name << "\n";

    int total = 0;
    std::set<std::string> distinct;
    for (const ChapterKeys& c : CHAPTERS) {
        total += static_cast<int>(c.keys.size());
        for (const std::string& k : c.keys) distinct.insert(k);
    }
    std::cout << "\n  " << total << " citations in the appendix, on " << distinct.size()
              << " distinct [section year] labels, pointing into " << SECTIONS.size()
              << " sections of the bibliography.\n";

    heading("2.  Chapter by chapter");
    for (const ChapterKeys& c : CHAPTERS) {
        std::set<std::string> letters;
        for (const std::string& k : c.keys) letters.insert(letterOf(k));
        std::cout << "  Chapter " << std::setw(3) << std::left << c.chapter
                  << std::setw(4) << c.keys.size() << " citations   ";
        bool first = true;
        for (const std::string& l : letters) {
            std::cout << (first ? "" : ", ") << l << " (" << section(l).name << ")";
            first = false;
        }
        std::cout << "\n";
    }

    heading("3.  The chapter-by-section matrix");
    std::cout << "  " << std::setw(10) << std::left << "chapter";
    for (const Section& s : SECTIONS) std::cout << std::setw(4) << s.letter;
    std::cout << "  total\n";
    for (const ChapterKeys& c : CHAPTERS) {
        std::map<std::string, int> counts;
        for (const std::string& k : c.keys) ++counts[letterOf(k)];
        std::cout << "  " << std::setw(10) << std::left << c.chapter;
        for (const Section& s : SECTIONS) {
            auto it = counts.find(s.letter);
            std::cout << std::setw(4) << (it == counts.end() ? 0 : it->second);
        }
        std::cout << "  " << c.keys.size() << "\n";
    }
    std::cout << "  " << std::setw(10) << std::left << "total";
    int grand = 0;
    for (const Section& s : SECTIONS) {
        int n = 0;
        for (const ChapterKeys& c : CHAPTERS)
            for (const std::string& k : c.keys) if (letterOf(k) == s.letter) ++n;
        grand += n;
        std::cout << std::setw(4) << n;
    }
    std::cout << "  " << grand << "\n";

    heading("4.  What the appendix never recommends");
    for (const Section& s : SECTIONS) {
        int n = 0;
        std::vector<int> chapters;
        for (const ChapterKeys& c : CHAPTERS) {
            int here = 0;
            for (const std::string& k : c.keys) if (letterOf(k) == s.letter) ++here;
            if (here) { n += here; chapters.push_back(c.chapter); }
        }
        if (n == 0) {
            std::cout << "  " << s.letter << ". " << s.name
                      << " - cited by no chapter at all.\n";
        } else if (n == 1) {
            std::cout << "  " << s.letter << ". " << s.name
                      << " - a single citation, in chapter " << chapters.front() << ".\n";
        }
    }
    std::cout << "\n  Twelve of the thirteen sections carry at least one recommendation; E\n";
    std::cout << "  (databases) and D (architectures) are each reached from a single chapter.\n";
    std::cout << "  Tools and Environments [K] is recommended nowhere at all.\n";

    heading("5.  Works that follow you across chapters");
    std::cout << "  The appendix is chapter-major, so this index is assembled by hand from the\n";
    std::cout << "  same citations.\n\n";
    std::cout << "  " << std::setw(18) << std::left << "author" << std::setw(12) << "chapters"
              << "labels\n";
    for (const Work& w : CROSS) {
        std::string chs;
        for (std::size_t i = 0; i < w.chapters.size(); ++i)
            chs += (i ? ", " : "") + std::to_string(w.chapters[i]);
        std::cout << "  " << std::setw(18) << std::left << w.author
                  << std::setw(12) << chs << w.keys << "\n";
    }

    heading("6.  One chapter, one section");
    const int chapter = 3;
    const std::string letter = "G";
    std::cout << "  Chapter " << chapter << ", section " << letter << " ("
              << section(letter).name << "):\n\n";
    std::map<std::string, int> hits;
    std::vector<std::string> order;
    for (const ChapterKeys& c : CHAPTERS) {
        if (c.chapter != chapter) continue;
        for (const std::string& k : c.keys) {
            if (letterOf(k) != letter) continue;
            if (!hits.count(k)) order.push_back(k);
            ++hits[k];
        }
    }
    for (const std::string& k : order) {
        std::cout << "    [" << letterOf(k) << " " << yearOf(k) << "]";
        if (hits[k] > 1) std::cout << "   (cited " << hits[k] << " times in this chapter)";
        std::cout << "\n";
    }
    std::cout << "\n  The keys are what the appendix gives you; the entries themselves are in\n";
    std::cout << "  section " << letter << " of the Classified Bibliography. A key repeated inside one\n";
    std::cout << "  chapter is not an error - the appendix names several different works that\n";
    std::cout << "  happen to share a year, so [G 1987] is three separate entries there, and\n";
    std::cout << "  only one of them is Stein on delegation.\n";

    heading("What the appendix asks you to notice");
    std::cout << "  A reading list is an argument about where the field's knowledge lives, made\n";
    std::cout << "  without a single adjective. H, Software Engineering, takes 64 of the 225\n";
    std::cout << "  citations; F, Object-Oriented Design, 44; the two of them together are just\n";
    std::cout << "  under half the appendix. The three heaviest chapters are the process chapter\n";
    std::cout << "  (47) and the complexity and classification chapters (33 each), which are the\n";
    std::cout << "  chapters that argue hardest that this book's debts are older than C++.\n";
    return 0;
}
