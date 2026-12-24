// Front matter (pp. xi-xviii) live demo: the book's C++ conventions & standards
// Compile: g++ -std=c++20 -O0 demo_frontmatter.cpp -o demo_frontmatter
#ifndef MYFILE_HPP            // preprocessor guard convention (book p. xvii)
#define MYFILE_HPP
#include <cstddef>
#include <iostream>
#include <memory>
#include <string>
#include <type_traits>
#include <vector>
#endif // MYFILE_HPP

static_assert(__cplusplus >= 201703L, "compiled as C++17 or later");

int main()
{
    std::cout << "=== Front Matter (pp. xi-xviii): Conventions & Standards ===\n\n";

    std::cout << "[How I Implement: brace / uniform initialization, p. xvi]\n";
    int i{42};
    std::string s{"hello"};
    std::vector<int> vals{1, 2, 3};
    int zero{};               // guaranteed 0
    bool flag{};              // guaranteed false
    int* ptr{};               // guaranteed nullptr
    std::cout << "  i=" << i << ", s=\"" << s << "\", vals.size()=" << vals.size()
              << ", zero=" << zero << ", flag=" << flag
              << ", ptr=" << (ptr == nullptr ? "nullptr" : "non-null") << '\n';

    std::cout << "\n[Error terminology: // ERROR = compile-time error, p. xvii]\n";
    // ERROR: copying a unique_ptr is not allowed (compile-time error)
    auto up = std::make_unique<int>(42);
    auto up2 = std::move(up); // OK: ownership transferred
    std::cout << "  std::move(up): up=" << (up ? "owns" : "null")
              << ", *up2=" << *up2 << '\n';

    std::cout << "\n[The C++ Standards: C++98/03, C++11, C++14, C++17, C++20, p. xvii]\n";
    std::cout << "  __cplusplus = " << __cplusplus << '\n';
    std::cout << "  C++11 move semantics: std::is_nothrow_move_constructible_v<std::string> = "
              << std::boolalpha << std::is_nothrow_move_constructible_v<std::string> << '\n';
    std::cout << "  C++14 std::decay_t<const int&> is int: "
              << std::is_same_v<std::decay_t<const int&>, int> << '\n';
    std::string src{"hello"};
    std::vector<std::string> dst;
    dst.emplace_back(std::move(src));  // C++11 perfect forwarding in containers
    std::cout << "  C++17 CTAD move_iterator: ";
    dst.emplace_back("world");
    std::vector<std::string> dst2{std::move_iterator{dst.begin()}, std::move_iterator{dst.end()}};
    std::cout << "dst2.size()=" << dst2.size() << ", dst[0]='" << dst[0] << "'\n";
    auto lam = []<typename T>(T&& v) { return sizeof(v); }; // C++20 templated lambda
    std::cout << "  C++20 templated lambda: sizeof(int)=" << lam(42) << '\n';

    std::cout << "\n[Code simplifications: '...' ellipsis vs. language feature, p. xvii]\n";
    std::cout << "  '...' in prose = omitted code; 'typename... Args' = real C++ pack\n";

    std::cout << "\nAll conventions verified.\n";
}
