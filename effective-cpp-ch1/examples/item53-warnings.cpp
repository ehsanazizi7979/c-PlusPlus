// Item 53 - Pay attention to compiler warnings.
// This file DELIBERATELY contains four classic mistakes; compile it with
// g++ -std=c++17 -Wall (as the live runner does) and read stderr: the
// compiler catches every one of them before any bug can run.
#include <iostream>
#include <vector>

class B {
public:
    virtual ~B() = default;
    virtual void f() const { std::cout << "    B::f (const)\n"; }
};
class D : public B {
public:
    virtual void f() { std::cout << "    D::f (NOT const: hides B::f!)\n"; }
};

class Polymorphic {                 // virtuals but no virtual destructor
public:
    virtual ~Polymorphic() = default;   // (fixed here; see WithBrokenDtor below)
    virtual void act() { std::cout << "    acting\n"; }
};
class WithBrokenDtor {              // -Wnon-virtual-dtor bait
public:
    virtual void act() { std::cout << "    broken dtor class acting\n"; }
    ~WithBrokenDtor() = default;    // non-virtual destructor on purpose
};

int compute(bool ok) {              // missing return on one path
    if (ok) return 42;
}                                   // warning: no return value

int main() {
    int forgotten = 7;              // warning: unused variable
    std::vector<int> v{1, 2, 3};
    std::cout << "signed/unsigned comparison in the loop below:\n";
    for (int i = 0; i < v.size(); ++i)   // warning: signed vs unsigned
        std::cout << "    v[" << i << "]=" << v[i] << "\n";
    D d;
    B* pb = &d;
    pb->f();                        // calls B::f: D::f hid it (const mismatch)
    std::cout << "compute(true) = " << compute(true) << "\n";
    Polymorphic p; p.act();
    WithBrokenDtor w; w.act();
    std::cout << "the stderr panel above is the point: every one of these\n"
                 "mistakes was announced at compile time. Understand a warning\n"
                 "before dismissing it, compile warning-free at max level, and\n"
                 "never DEPEND on warnings: another compiler may stay silent.\n";
}
