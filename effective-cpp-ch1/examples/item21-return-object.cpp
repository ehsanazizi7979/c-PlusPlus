// Item 21 - Don't try to return a reference when you must return an object.
#include <iostream>

class Rational {
public:
    Rational(int n = 0, int d = 1) : n_(n), d_(d) {}
    int n() const { return n_; }
    int d() const { return d_; }
private:
    int n_, d_;
};
bool operator==(const Rational& l, const Rational& r) {
    return l.n() == r.n() && l.d() == r.d();
}

inline const Rational mulByValue(const Rational& l, const Rational& r) {
    return Rational(l.n() * r.n(), l.d() * r.d());   // correct: return a new object
}
const Rational& mulByStatic(const Rational& l, const Rational& r) {
    static Rational result;                          // ONE object shared by all calls
    result = Rational(l.n() * r.n(), l.d() * r.d());
    return result;
}
// const Rational& mulByLocal(...)  { Rational t(...); return t; }  // UB: t is dead
// const Rational& mulByHeap(...)   { return *new Rational(...); }  // who deletes?

int main() {
    Rational a(1, 2), b(3, 5), c(2, 7), e(1, 21);
    std::cout << std::boolalpha;
    std::cout << "by value    : (a*b) == (c*e)? "
              << (mulByValue(a, b) == mulByValue(c, e))
              << "   (3/10 vs 2/147 - correctly different)\n";
    std::cout << "static ref  : (a*b) == (c*e)? "
              << (mulByStatic(a, b) == mulByStatic(c, e))
              << "  <- ALWAYS true: both sides alias one static object\n";
    std::cout << "references to locals/heap/statics are all broken here;\n"
                 "return an object and let the compiler optimize the copies.\n";
}
