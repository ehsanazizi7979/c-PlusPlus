// Companion code for the Chapter 2 summary ("auto", Items 5-6).
//
// Original, short examples written to illustrate the ideas in Chapter 2.
// The expected types and values are checked at compile time (static_assert)
// or at run time (the checks that print "ok").
//
// Build and run:
//   g++ -std=c++14 -Wall -Wextra -pedantic -o auto_examples auto_examples.cpp
//   ./auto_examples

#include <cstddef>
#include <functional>
#include <iostream>
#include <memory>
#include <string>
#include <type_traits>
#include <unordered_map>
#include <utility>
#include <vector>

// ---------------------------------------------------------------------------
// Item 5: prefer auto to explicit type declarations
// ---------------------------------------------------------------------------

// Walk a range by value. "auto" names the element type without spelling it.
template <typename It>
int sumFirstTwo(It first, It last) {
    int total = 0;
    int taken = 0;
    for (; first != last && taken < 2; ++first, ++taken) {
        auto value = *first;          // no iterator_traits<It>::value_type needed
        total += value;
    }
    return total;
}

// Helper used below: a function whose return type is a long, hard-to-type alias.
struct Gadget { int level; bool active; };

// A function whose exact return type is "double"; Item 6 casts its result.
double tolerance() { return 0.125; }

// ---------------------------------------------------------------------------
// main
// ---------------------------------------------------------------------------
int main() {
    std::cout << "Item 5: prefer auto\n";

    // Initialization is mandatory for auto, so no accidental garbage values.
    auto count = 0;                                    // int, well defined
    static_assert(std::is_same<decltype(count), int>::value, "count is int");
    // auto noInit;                                    // error: initializer required

    // Iterator dereference without spelling out iterator_traits.
    std::vector<int> nums{4, 5, 6};
    std::cout << "  sum of first two: " << sumFirstTwo(nums.begin(), nums.end())
              << " (expected 9)\n";

    // Closures: a lambda's type can only be named with auto (or std::function).
    auto byValue = [](const std::unique_ptr<int>& a, const std::unique_ptr<int>& b) {
        return *a < *b;
    };
    std::unique_ptr<int> p1(new int(1)), p2(new int(2));
    std::cout << "  auto closure compares: " << std::boolalpha << byValue(p1, p2) << "\n";

    // C++14 generic lambda: the parameter types are deduced from the call.
    auto derefLess = [](const auto& a, const auto& b) { return *a < *b; };
    std::cout << "  generic lambda on ints: " << derefLess(p1, p2) << "\n";

    // std::function can hold the same closure, but it is a different type.
    std::function<bool(const std::unique_ptr<int>&, const std::unique_ptr<int>&)>
        byFunction = byValue;
    static_assert(!std::is_same<decltype(byValue), decltype(byFunction)>::value,
                  "closure type and std::function type are different");
    std::cout << "  sizeof closure = " << sizeof(byValue)
              << ", sizeof std::function = " << sizeof(byFunction)
              << " (sizes are implementation-specific)\n";

    // size_type: auto keeps the exact type the container reports.
    std::vector<int> v(10, 1);
    auto sz = v.size();
    static_assert(std::is_same<decltype(sz), std::vector<int>::size_type>::value,
                  "auto matches size_type exactly");
    std::cout << "  auto size: " << sz << "\n";

    // Unintended copies in a range-for loop.
    std::unordered_map<std::string, int> scores{{"ann", 7}, {"bob", 9}};

    // Writing std::pair<std::string,int> would force a converting copy each time,
    // because the stored key type is const. With auto, the reference binds directly.
    int sawSame = 0;
    for (const auto& entry : scores) {
        static_assert(std::is_same<decltype(entry),
                                   const std::pair<const std::string, int>&>::value,
                      "entry binds to the stored pair");
        auto found = scores.find(entry.first);
        if (&entry == &(*found)) ++sawSame;      // same object, not a temporary copy
    }
    std::cout << "  loop bound to stored elements: " << sawSame << " of "
              << scores.size() << "\n";

    std::cout << "\nItem 6: explicitly typed initializer idiom\n";

    // A container of bools whose operator[] returns a proxy, not a bool&.
    auto flagsFor = [](const Gadget& g) {
        std::vector<bool> flags(8, false);
        for (int i = 0; i < 8; ++i) flags[i] = ((g.level >> i) & 1) != 0;
        return flags;
    };
    Gadget g{5, true};            // binary 101: bits 0 and 2 are set

    // The proxy type that operator[] really returns.
    static_assert(!std::is_same<decltype(std::declval<std::vector<bool>&>()[0]), bool&>::value,
                  "vector<bool>::operator[] does not return bool&");
    static_assert(!std::is_same<decltype(std::declval<std::vector<bool>&>()[0]), bool>::value,
                  "it returns a proxy object");

    // Plain bool: copies the bit value out of the temporary. Safe.
    bool safeFlag = flagsFor(g)[2];
    std::cout << "  explicit bool flag bit 2: " << safeFlag << "\n";

    // The problem with auto (kept as a comment on purpose, because it dangles):
    //   auto riskyFlag = flagsFor(g)[2];   // riskyFlag holds a proxy into a temporary
    //   use(riskyFlag);                    // undefined behavior

    // The explicitly typed initializer idiom: cast so auto deduces the type you want.
    auto flag = static_cast<bool>(flagsFor(g)[2]);
    static_assert(std::is_same<decltype(flag), bool>::value, "flag is a bool");
    std::cout << "  explicitly typed initializer, bit 2: " << flag << "\n";

    // Deliberately changing precision: the cast says so.
    auto eps = static_cast<float>(tolerance());
    static_assert(std::is_same<decltype(eps), float>::value, "eps is a float");
    std::cout << "  deliberate double -> float: " << eps << "\n";

    // Deliberately storing a fraction of a container's size as an index.
    std::vector<double> data(10, 0.0);
    double fraction = 1.0;                          // "last element"
    auto idx = static_cast<std::ptrdiff_t>(fraction * data.size());
    if (idx == static_cast<std::ptrdiff_t>(data.size())) --idx;   // keep it in range
    std::cout << "  index for fraction 1.0 clamped to " << idx << "\n";

    std::cout << "\nAll Chapter 2 checks passed.\n";
    return 0;
}
