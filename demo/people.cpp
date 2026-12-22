// people.cpp -- companion program 33 for section U, "The People".
//
// Who this book is in conversation with. The bibliography lists 1,230 entries by
// 1,193 surnames; the running text names 128 of them, 233 times, in 536 pages.
//
//   g++ -std=c++17 -O2 -Wall -Wextra -o people people.cpp && ./people
//
// A "mention" is a surname from the classified bibliography occurring in the
// running text of chapters 1-12 (10.5-point Times only), matched whole and
// case-sensitively. Four surnames that collide with ordinary English were
// removed after inspection: Over, Page (always Page-Jones), Block, York.

#include <algorithm>
#include <cstdio>
#include <string>
#include <vector>

namespace {

void rule(const char* t) {
    std::printf("\n%s\n%s\n", t, std::string(std::char_traits<char>::length(t), '-').c_str());
}

struct Name {
    const char* surname;
    int mentions;
    int entries;
    const char* because;
};

void bars(int n, int max, int width) {
    const int k = max ? (n * width + max - 1) / max : 0;
    for (int i = 0; i < k; i++) std::printf("#");
    std::printf("\n");
}

}  // namespace

int main() {
    std::printf("THE PEOPLE - 1,193 surnames in the bibliography, 128 in the text\n");

    // ---------------------------------------------------------------- 1
    rule("1. The bench");
    std::printf("  %-40s %8d\n", "bibliography entries", 1230);
    std::printf("  %-40s %8d\n", "distinct author surnames", 1193);
    std::printf("  %-40s %8d\n", "named in the running text", 128);
    std::printf("  %-40s %7.1f%%\n", "share of the bibliography named", 100.0 * 128 / 1193);
    std::printf("  %-40s %8d\n", "mentions in 536 pages", 233);
    std::printf("  %-40s %8.2f\n", "pages per mention", 536.0 / 233);
    std::printf("  %-40s %8.2f\n", "mentions per name", 233.0 / 128);
    std::printf("  %-40s %8d\n", "names used exactly once", 77);
    std::printf("\n  nine surnames in ten appear in the bibliography and nowhere else: the\n");
    std::printf("  book cites 1,230 works, mostly by bracketed number, and puts a name to\n");
    std::printf("  one in nine of them. A reader who wants to know who said a thing has to\n");
    std::printf("  turn to the notes, where the numbers are resolved\n");

    // ---------------------------------------------------------------- 2
    rule("2. The regulars");
    const std::vector<Name> top = {
        {"Meyer", 9, 7, "the contract model, Design by Contract"},
        {"Parnas", 8, 8, "information hiding, modularization criteria"},
        {"Stroustrup", 7, 2, "what an object-oriented language is"},
        {"Boehm", 6, 4, "the spiral model, cost of change"},
        {"Jacobson", 6, 8, "use cases"},
        {"Kemerer", 6, 3, "the CK metrics"},
        {"Simon", 6, 2, "the architecture of complexity"},
        {"Chidamber", 5, 1, "the CK metrics"},
        {"Brooks", 4, 4, "essential and accidental complexity"},
        {"Mellor", 4, 5, "real-time extensions, Shlaer-Mellor"},
        {"Hantos", 4, 1, "object technology as insurance risk"},
        {"Kan", 4, 1, "applying the design metrics"},
        {"Lorenz", 4, 2, "eleven design metrics"},
    };
    std::printf("  %-14s %8s %9s  %s\n", "surname", "mentions", "entries", "cited for");
    for (const auto& n : top)
        std::printf("  %-14s %8d %9d  %s\n", n.surname, n.mentions, n.entries, n.because);
    std::printf("\n  the most-named person in a book about object-oriented design is Bertrand\n");
    std::printf("  Meyer, nine times, for the contract model: the outside view of an object\n");
    std::printf("  as an obligation to other objects. Second is David Parnas, eight times,\n");
    std::printf("  for information hiding -- a 1972 idea the book treats as the foundation\n");
    std::printf("  everything else stands on\n");
    std::printf("\n  the ratio column is the interesting one. Chidamber is named five times and\n");
    std::printf("  contributes one entry to the bibliography; Bobrow contributes thirteen and\n");
    std::printf("  is named twice; Johnson contributes thirteen and is named once, in company\n");
    std::printf("  (\"Kaplan and Johnson\", \"Lakoff and Johnson\"). The bibliography is a\n");
    std::printf("  complete record; the prose is a short list of people who changed the\n");
    std::printf("  argument\n");

    // ---------------------------------------------------------------- 3
    rule("3. Who is named where");
    const int named[12] = {10, 37, 25, 47, 9, 5, 15, 4, 0, 6, 0, 0};
    const int ment[12] = {20, 50, 28, 65, 10, 7, 41, 4, 0, 8, 0, 0};
    const char* chname[12] = {"Complexity", "The Object Model", "Classes and Objects", "Classification",
                              "Notation", "Process", "Pragmatics", "System Architecture",
                              "Control System", "Artificial Intelligence", "Data Acquisition",
                              "Web Application"};
    std::printf("  %-24s %8s %9s  %s\n", "chapter", "names", "mentions", "");
    for (int i = 0; i < 12; i++) {
        std::printf("  %-24s %8d %9d  ", chname[i], named[i], ment[i]);
        bars(named[i], 47, 47);
    }
    std::printf("\n  chapter 4, Classification, names 47 different people in 24 pages --\n");
    std::printf("  Aristotle, Darwin, Aquinas, Lakoff, Minsky -- because classification is\n");
    std::printf("  the one subject the book cannot argue from software alone. It is the most\n");
    std::printf("  crowded chapter in the book and it has a single figure\n");
    std::printf("\n  chapters 9, 11 and 12 name nobody at all, and chapter 8 names four. In the\n");
    std::printf("  204 pages of applications the book names ten people, twelve times in all:\n");
    std::printf("  four in chapter 8, six in chapter 10, none in 9, 11 or 12. The systems are\n");
    std::printf("  built without quoting anybody, by a process that by then is supposed to be\n");
    std::printf("  doing the work\n");
    std::printf("\n  chapter 7 is the other extreme of the applied half: 41 mentions of 15\n");
    std::printf("  people, all of them about measurement and management -- Kan, Lorenz,\n");
    std::printf("  Chidamber and Kemerer, Boehm. Where the book talks about how a project is\n");
    std::printf("  run, it names names\n");

    // ---------------------------------------------------------------- 4
    rule("4. The two Booch mentions");
    std::printf("  the author appears in his own running text exactly twice, both in the\n");
    std::printf("  third person and both late:\n\n");
    std::printf("    \"In the mid-1990s, Booch, Rumbaugh, and Jacobson joined forces at\n");
    std::printf("     Rational Software Corporation\"\n\n");
    std::printf("    \"...Rumbaugh, Jacobson, and Booch state that 'An activity diagram is\n");
    std::printf("     helpful in understanding the high-level...'\"\n\n");
    std::printf("  the same 233 mentions, sorted another way: 128 named people, 77 of them\n");
    std::printf("  once, 2 self-citations, and 1,065 surnames that exist only in the\n");
    std::printf("  bibliography. The bibliography is the book's memory; the prose is its\n");
    std::printf("  conversation, and the conversation is short\n");
    return 0;
}
