// Item 46 - Define non-member functions inside templates when conversions are desired.
#include <iostream>

template<typename T> class Rational;
template<typename T>
const Rational<T> doMultiply(const Rational<T>& lhs, const Rational<T>& rhs);

template<typename T>
class Rational {
public:
    Rational(const T& numerator = T(0), const T& denominator = T(1))
        : n(numerator), d(denominator) {}
    const T numerator()   const { return n; }
    const T denominator() const { return d; }
    // friend defined INSIDE the class template: a concrete (non-template)
    // function per instantiation, so implicit conversions apply to ALL args
    friend const Rational operator*(const Rational& lhs, const Rational& rhs) {
        return doMultiply(lhs, rhs);          // thin inline wrapper -> helper
    }
private:
    T n, d;
};

template<typename T>
const Rational<T> doMultiply(const Rational<T>& lhs, const Rational<T>& rhs) {
    return Rational<T>(lhs.numerator() * rhs.numerator(),
                       lhs.denominator() * rhs.denominator());
}

int main() {
    Rational<int> oneHalf(1, 2);
    Rational<int> r1 = oneHalf * 2;           // mixed mode: 2 converts to Rational<int>
    Rational<int> r2 = 3 * oneHalf;           // and on the left side too
    std::cout << "oneHalf*2 = " << r1.numerator() << "/" << r1.denominator() << "\n";
    std::cout << "3*oneHalf = " << r2.numerator() << "/" << r2.denominator() << "\n";
    std::cout << "deduction never considers implicit conversions, so an outside\n"
                 "operator* template cannot see T in 'oneHalf * 2'; the in-class\n"
                 "friend is declared once Rational<int> exists, and the friend's\n"
                 "body delegates to the doMultiply template helper.\n";
}
