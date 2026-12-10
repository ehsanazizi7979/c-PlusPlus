// Item 1 - C++ is a federation of sublanguages; the "best" rule changes per part.
#include <algorithm>
#include <iostream>
#include <vector>

struct Widget {                                  // Object-Oriented C++
    Widget()            { std::cout << "    [ctor] Widget()\n"; }
    Widget(const Widget&){ std::cout << "    [ctor] Widget(copy)\n"; }
    ~Widget()           { std::cout << "    [dtor] ~Widget()\n"; }
};

void takeByValue(int i)        { (void)i; }      // C part: pass-by-value is cheap
void takeByValue(Widget w)     { (void)w; }      // OO part: copy ctor + dtor!
void takeByRef(const Widget& w){ (void)w; }      // OO part: no temporaries

int main() {
    std::cout << "C sublanguage: pass an int by value\n";
    takeByValue(42);

    std::cout << "Object-Oriented sublanguage: pass a Widget by value\n";
    Widget w;
    takeByValue(w);

    std::cout << "Object-Oriented sublanguage: pass a Widget by reference-to-const\n";
    takeByRef(w);

    std::cout << "STL sublanguage: iterators act like C pointers, so by value is fine\n";
    std::vector<int> v{3, 1, 2};
    std::sort(v.begin(), v.end());               // iterators passed by value
    std::cout << "    sorted:";
    for (int x : v) std::cout << ' ' << x;
    std::cout << '\n';
}
