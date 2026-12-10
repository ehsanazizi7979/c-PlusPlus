// Item 30 - Understand the ins and outs of inlining.
#include <iostream>
#include <string>

struct Log { static int ctors; };
int Log::ctors = 0;
struct S { std::string tag; S() { ++Log::ctors; } };   // stands in for std::string

class Base { public: Base() {} private: S bm1, bm2; };
class Derived : public Base { public: Derived() {} private: S dm1, dm2, dm3; };

class Person {
public:
    explicit Person(int a) : theAge(a) {}
    int age() const { return theAge; }      // implicit inline request (in-class def)
private:
    int theAge;
};
template<typename T>
inline const T& myMax(const T& a, const T& b) { return a < b ? b : a; }  // explicit

int main() {
    std::cout << "the 'empty' Derived() constructor really does work:\n";
    Log::ctors = 0;
    { Derived d; (void)d; }
    std::cout << "    base+member constructions inside: " << Log::ctors
              << " (2 inherited + 3 own)\n";
    std::cout << "inline Base::Base and S::S, and every call site of Derived's\n"
                 "'trivial' ctor absorbs copies of all that code (x5 strings!).\n";
    Person p(30);
    std::cout << "implicit inline age()=" << p.age()
              << "; explicit inline template myMax(3,5)=" << myMax(3, 5) << "\n";
    std::cout << "inline is a REQUEST: virtual/recursive/big bodies are refused;\n"
                 "debuggers struggle; library inlines block binary upgrades;\n"
                 "start with no inlines, then optimize the measured 20%.\n";
}
