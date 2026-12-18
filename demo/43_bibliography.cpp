// Demo 43: Appendix B — Annotated Bibliography. The appendix's reading list
// as a small runnable catalog: entries stored in a vector of structs, grouped
// by category and sorted with STL algorithms, then printed deterministically.
#include <algorithm>
#include <iostream>
#include <string>
#include <vector>
using namespace std;

struct Reference {
    string category;
    string authors;
    string title;
    int year;
};

void printCatalog(const vector<Reference>& refs)
{
    string current;
    for (const auto& ref : refs) {
        if (ref.category != current) {
            current = ref.category;
            cout << current << ":\n";
        }
        cout << "  " << ref.authors << ". " << ref.title
             << " (" << ref.year << ").\n";
    }
}

int main()
{
    vector<Reference> catalog {
        { "Beginner C++", "Ivor Horton and Peter Van Weert",
          "Beginning C++23: From Beginner to Pro", 2023 },
        { "Beginner C++", "Bjarne Stroustrup",
          "Programming: Principles and Practice Using C++", 2014 },
        { "General C++", "Bjarne Stroustrup", "A Tour of C++", 2022 },
        { "General C++", "Stanley B. Lippman, Josée Lajoie, and Barbara E. Moo",
          "C++ Primer", 2012 },
        { "Design Patterns", "Erich Gamma, Richard Helm, Ralph Johnson, and John Vlissides",
          "Design Patterns: Elements of Reusable Object-Oriented Software", 1994 },
        { "Design Patterns", "Klaus Iglberger", "C++ Software Design", 2022 },
        { "Standard Library", "Peter Van Weert and Marc Gregoire",
          "C++17 Standard Library Quick Reference", 2019 },
        { "Software Engineering", "Steve McConnell", "Code Complete", 2004 },
    };

    cout << "Annotated bibliography catalog (" << catalog.size() << " entries)\n";

    // Stable sort: first by category, then by descending year within it.
    stable_sort(catalog.begin(), catalog.end(),
        [](const Reference& a, const Reference& b) {
            if (a.category != b.category) { return a.category < b.category; }
            return a.year > b.year;
        });
    cout << "\nBy category, newest first within each:\n";
    printCatalog(catalog);

    // Filter: only books from the last decade.
    vector<Reference> recent;
    copy_if(catalog.begin(), catalog.end(), back_inserter(recent),
        [](const Reference& r) { return r.year >= 2014; });
    cout << "\nPublished 2014 or later (" << recent.size() << " of "
         << catalog.size() << "):\n";
    for (const auto& ref : recent) {
        cout << "  [" << ref.category << "] " << ref.title << '\n';
    }

    // Count per category.
    cout << "\nEntries per category:\n";
    for (const auto& ref : catalog) {
        size_t count { static_cast<size_t>(count_if(
            catalog.begin(), catalog.end(),
            [&](const Reference& r) { return r.category == ref.category; })) };
        if (count && &ref == &*find_if(catalog.begin(), catalog.end(),
                [&](const Reference& r) { return r.category == ref.category; })) {
            cout << "  " << ref.category << ": " << count << '\n';
        }
    }
    return 0;
}
