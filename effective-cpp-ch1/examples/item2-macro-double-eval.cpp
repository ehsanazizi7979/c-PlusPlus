// Item 2 - function-like macros evaluate their arguments more than once.
#include <iostream>

void f(int x) { std::cout << "f(" << x << ")\n"; }

#define CALL_WITH_MAX(a, b) f((a) > (b) ? (a) : (b))

template<typename T>
inline void callWithMax(const T& a, const T& b) { f(a > b ? a : b); }

int main() {
    int a = 5, b = 0;

    std::cout << "macro  CALL_WITH_MAX(++a, b)    -> ";
    CALL_WITH_MAX(++a, b);                       // ++a evaluated TWICE
    std::cout << "       a is now " << a << "\n";

    a = 5;
    std::cout << "macro  CALL_WITH_MAX(++a, b+10) -> ";
    CALL_WITH_MAX(++a, b + 10);                  // ++a evaluated ONCE
    std::cout << "       a is now " << a << "\n";

    a = 5;
    std::cout << "inline callWithMax(++a, b)      -> ";
    callWithMax(++a, b);                         // evaluated exactly once
    std::cout << "       a is now " << a << "\n";

    std::cout << "The macro's side effects depend on its other argument!\n";
}
