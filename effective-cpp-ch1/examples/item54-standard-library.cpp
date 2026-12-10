// Item 54 - Familiarize yourself with the standard library, including TR1.
// TR1 (2005) became C++11/17 std; this tour shows the components Meyers lists.
#include <array>
#include <functional>
#include <iostream>
#include <memory>
#include <random>
#include <regex>
#include <string>
#include <tuple>
#include <type_traits>
#include <unordered_map>

struct Node {
    std::string name;
    std::shared_ptr<Node> partner;    // would cycle if both were shared
    std::weak_ptr<Node> back;         // weak_ptr breaks the cycle
    explicit Node(std::string n) : name(std::move(n)) {}
};
std::string describe(int code) { return "code-" + std::to_string(code * 2); }
struct Functor { std::string operator()(int i) const { return describe(i + 1); } };

class Empty {};
class WithVirtual { public: virtual ~WithVirtual() = default; };

int main() {
    std::cout << "smart pointers (TR1 shared_ptr/weak_ptr):\n";
    auto a = std::make_shared<Node>("a");
    auto b = std::make_shared<Node>("b");
    a->partner = b; b->back = a;      // cycle-safe: weak doesn't count
    std::cout << "    use_count a=" << a.use_count()
              << " b=" << b.use_count() << " (weak adds none)\n";

    std::cout << "function + bind (generalized callbacks):\n";
    std::function<std::string(int)> cb = describe;
    std::function<std::string(int)> cb2 = Functor{};
    auto bound = std::bind(describe, std::placeholders::_1);
    std::cout << "    " << cb(1) << ", " << cb2(1) << ", " << bound(3) << "\n";

    std::cout << "hash containers, tuple, array:\n";
    std::unordered_map<std::string, int> um{{"x", 1}, {"y", 2}};
    std::tuple<int, std::string, double> t{1, "one", 1.0};
    std::array<int, 3> arr{4, 5, 6};   // STLified fixed array, no heap
    std::cout << "    um[y]=" << um["y"] << ", tuple<1>=" << std::get<1>(t)
              << ", array[2]=" << arr[2] << "\n";

    std::cout << "regex, random, reference_wrapper:\n";
    std::string s = "warn: 42 errors: 7";
    std::regex re(R"((\w+): (\d+))");
    std::cout << "    regex matches: " << std::distance(
        std::sregex_iterator(s.begin(), s.end(), re), std::sregex_iterator()) << "\n";
    std::mt19937 rng(12345);
    std::uniform_int_distribution<int> dist(1, 6);
    std::cout << "    d6 roll: " << dist(rng) << "\n";

    std::cout << "type traits & result_of successor (compile-time info):\n";
    std::cout << "    is_empty<Empty>=" << std::is_empty<Empty>::value
              << " has_virtual_dtor<WithVirtual>="
              << std::has_virtual_destructor<WithVirtual>::value
              << " alignment_of<double>=" << std::alignment_of<double>::value
              << " invoke_result=" << typeid(std::invoke_result_t<decltype(describe), int>).name()
              << "\n";
    std::cout << "C++98 gave STL/iostreams/locales/C89; TR1 added 14 components;\n"
                 "today they all live in std — know them, they are the toolbox.\n";
}
