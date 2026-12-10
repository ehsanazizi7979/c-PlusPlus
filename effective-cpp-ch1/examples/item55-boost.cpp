// Item 55 - Familiarize yourself with Boost.
// Boost (boost.org) is a peer-reviewed open-source library community whose
// work seeded >2/3 of TR1. This sandbox has no Boost headers, so the example
// demos the MODERN std descendants of famous Boost libraries instead.
#include <iostream>
#include <memory>
#include <optional>        // <- Boost.Optional
#include <regex>           // <- Boost.Regex
#include <sstream>
#include <string>
#include <variant>         // <- Boost.Any / Boost.Variant
#include <vector>

template<typename T>
std::string lexical_cast(const T& v) {        // <- Boost.Conversion idea
    std::ostringstream os; os << v; return os.str();
}

class FixedPool {                              // <- Boost.Pool idea (Item 50)
public:
    explicit FixedPool(std::size_t n) : chunk(new double[n]), cap(n) {}
    double* acquire() { return used < cap ? chunk.get() + used++ : nullptr; }
private:
    std::unique_ptr<double[]> chunk;
    std::size_t cap, used = 0;
};

int main() {
    std::cout << "Boost.Optional  -> std::optional:\n";
    std::optional<int> maybe = 41;
    std::cout << "    value_or: " << maybe.value_or(-1) << ", "
              << std::optional<int>{}.value_or(-1) << "\n";
    std::cout << "Boost.Variant/Any -> std::variant:\n";
    std::variant<int, std::string> v = "hello";
    std::cout << "    holds string: " << std::get<std::string>(v) << "\n";
    std::cout << "Boost.Conversion -> lexical_cast-style helper:\n";
    std::cout << "    " << lexical_cast(3.5) << " / " << lexical_cast(42) << "\n";
    std::cout << "Boost.Regex -> std::regex:\n";
    std::cout << "    match: " << std::boolalpha
              << std::regex_search("peer reviewed", std::regex("peer.*reviewed")) << "\n";
    std::cout << "Boost.Pool -> fixed-size allocator sketch:\n";
    FixedPool pool(4);
    std::cout << "    acquired: " << (pool.acquire() ? "ok" : "null") << "\n";
    std::cout << "Boost.Lib (Lambda->lambdas, MPL->TMP, scoped_array->unique_ptr[],\n"
                 "tuple, random, unordered...) shaped TR1 and C++11: read its\n"
                 "docs, mine it for tools, and watch where C++ goes next.\n";
}
