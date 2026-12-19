// Demo 44: Standard Library header inventory (Appendix C).
// The appendix's header catalog as a runnable inventory: the 107 C++23
// headers grouped into the appendix's eight categories, the C subset,
// the headers added in C++23, and the C headers removed since C++20.

#include <algorithm>
#include <array>
#include <numeric>
#include <string>
#include <vector>
#include <iostream>

struct Category {
    std::string name;
    int headers;
};

struct Addition {
    std::string header;
    std::string note;
};

int main()
{
    // The appendix's eight categories and their header counts (107 total).
    const std::array<Category, 8> categories {{
        {"The C Standard Library", 21},
        {"Containers", 16},
        {"Algorithms, iterators, ranges, and allocators", 10},
        {"General utilities", 30},
        {"Mathematical utilities", 4},
        {"Exceptions", 2},
        {"I/O streams", 12},
        {"Threading support library", 12},
    }};

    const int total = std::accumulate(categories.begin(), categories.end(), 0,
        [](int sum, const Category& c) { return sum + c.headers; });

    std::cout << "C++23 Standard Library header inventory\n";
    std::cout << "=======================================\n\n";
    std::cout << "Categories (" << categories.size() << "), headers: " << total << "\n\n";
    for (const Category& c : categories) {
        std::cout << "  " << c.headers << "\t" << c.name << '\n';
    }

    std::cout << "\nSanity checks\n";
    std::cout << "  total is 107:            " << (total == 107 ? "yes" : "no") << '\n';
    std::cout << "  C subset is 21:          "
              << (categories[0].headers == 21 ? "yes" : "no") << '\n';
    std::cout << "  C++-only headers:        " << total - categories[0].headers << '\n';

    // Headers added with C++23 (the appendix flags these in the margin).
    const std::array<Addition, 9> added {{
        {"<expected>",  "expected and unexpected class templates"},
        {"<flat_map>",  "flat_map and flat_multimap"},
        {"<flat_set>",  "flat_set and flat_multiset"},
        {"<generator>", "generator awaitable class"},
        {"<mdspan>",    "multidimensional view over a contiguous sequence"},
        {"<print>",     "print(), println(), vprint_unicode()"},
        {"<spanstream>", "ispanstream, ospanstream, spanstream"},
        {"<stacktrace>", "stacktrace class"},
        {"<stdfloat>",  "float16_t, float32_t, float64_t, bfloat16_t"},
    }};

    std::vector<std::string> sorted;
    for (const Addition& a : added) {
        sorted.push_back(a.header);
    }
    std::sort(sorted.begin(), sorted.end());

    std::cout << "\nAdded with C++23 (" << added.size() << "):\n";
    for (const std::string& h : sorted) {
        auto it = std::find_if(added.begin(), added.end(),
            [&h](const Addition& a) { return a.header == h; });
        std::cout << "  " << it->header << "\t" << it->note << '\n';
    }

    // C Standard Library headers removed since C++20.
    const std::array<std::string, 5> removed {{
        "<ccomplex>", "<ciso646>", "<cstdalign>", "<cstdbool>", "<ctgmath>",
    }};

    std::cout << "\nRemoved since C++20 (" << removed.size() << "):\n";
    for (const std::string& h : removed) {
        std::cout << "  " << h << '\n';
    }

    std::cout << "\nRemember: with C++23 use import std; and forget the list.\n";
    return 0;
}
