// Item 4 - members initialize in DECLARATION order, whatever the init list says.
#include <iostream>

struct Member {
    const char* name;
    Member(const char* n) : name(n) { std::cout << "    construct " << n << '\n'; }
};

class Widget {
public:
    Widget() : b("b"), a("a") {}   // init list deliberately reversed
    Member a, b;                 // declaration order: a first, then b
};

int main() {
    std::cout << "Init list order is (b, a); declaration order is (a, b):\n";
    Widget w;
    std::cout << "Actual construction followed declaration order.\n";
    (void)w;
}
