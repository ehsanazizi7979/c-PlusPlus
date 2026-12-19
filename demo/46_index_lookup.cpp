// Demo 46: book index as a runnable lookup (Index).
// The index's job as a small runnable program: an inverted index over a
// slice of the book's own index entries, with page-range expansion,
// prefix lookup, and per-letter statistics.

#include <algorithm>
#include <map>
#include <string>
#include <vector>
#include <iostream>

struct IndexEntry {
    std::string term;
    std::vector<int> pages;
};

struct PageRef {
    int first;
    int last;   // inclusive; equals first for a single page
};

std::vector<int> expand(const std::vector<PageRef>& refs)
{
    std::vector<int> pages;
    for (const PageRef& r : refs) {
        for (int p = r.first; p <= r.last; ++p) {
            pages.push_back(p);
        }
    }
    std::sort(pages.begin(), pages.end());
    pages.erase(std::unique(pages.begin(), pages.end()), pages.end());
    return pages;
}

int main()
{
    // A verbatim slice of the index: term -> page references.
    const std::map<std::string, std::vector<PageRef>> raw {
        {"# character", {{109, 109}}},
        {"! operator", {{18, 18}, {28, 28}}},
        {"algorithms", {{792, 792}, {639, 648}}},
        {"accumulate() algorithm", {{648, 648}, {795, 796}}},
        {"binary_search()", {{645, 645}}},
        {"abstract classes", {{382, 383}}},
        {"Agile Manifesto", {{1050, 1050}}},
        {"bugs. See also debugging", {{1109, 1135}}},
        {"constexpr keyword", {{330, 331}, {332, 333}}},
        {"queue container", {{632, 633}, {637, 637}}},
        {"tuples", {{895, 900}}},
        {"zero-initialization constructs", {{690, 690}}},
    };

    // Inverted index: letter bucket -> sorted terms.
    std::map<char, std::vector<std::string>> byLetter;
    int totalRefs = 0;
    for (const auto& [term, refs] : raw) {
        const std::vector<int> pages = expand(refs);
        totalRefs += static_cast<int>(pages.size());
        char key = term[0] == '#' || term[0] == '!' ? '#' : term[0];
        byLetter[key].push_back(term);
    }

    std::cout << "Book index lookup (a verbatim slice)\n";
    std::cout << "====================================\n\n";

    std::cout << "Terms per letter bucket\n";
    for (const auto& [letter, terms] : byLetter) {
        std::cout << "  " << letter << "\t" << terms.size() << " terms\n";
    }

    std::cout << "\nExpanded page references (" << totalRefs << " pages total)\n";
    for (const auto& [term, refs] : raw) {
        const std::vector<int> pages = expand(refs);
        std::cout << "  " << term << " ->";
        for (int p : pages) {
            std::cout << ' ' << p;
        }
        std::cout << '\n';
    }

    // Prefix lookup, the way a reader scans the index.
    const std::string prefix = "a";
    std::vector<std::string> hits;
    for (const auto& [term, refs] : raw) {
        if (term.rfind(prefix, 0) == 0) {
            hits.push_back(term);
        }
    }
    std::sort(hits.begin(), hits.end());

    std::cout << "\nLookup \"" << prefix << "\" (" << hits.size() << " hits)\n";
    for (const std::string& h : hits) {
        std::cout << "  " << h << '\n';
    }
    return 0;
}
