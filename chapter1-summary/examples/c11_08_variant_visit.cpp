#include <iostream>
#include <string>
#include <variant>

struct Printer {
    void operator()(int n) const { std::cout << "integer " << n << '\n'; }
    void operator()(const std::string& s) const { std::cout << "text " << s << '\n'; }
};

int main() {
    std::variant<int, std::string> value{42};
    std::visit(Printer{}, value);
    value = std::string{"hello STL"};
    std::visit(Printer{}, value);
}
