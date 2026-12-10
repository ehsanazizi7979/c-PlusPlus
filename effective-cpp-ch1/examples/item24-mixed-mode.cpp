// Item 24 - Declare non-member functions when type conversions should apply
// to all parameters.
#include <iostream>

class Rational {
public:
    Rational(int numerator = 0, int denominator = 1)   // deliberately non-explicit
        : n_(numerator), d_(denominator) {}
    int numerator() const { return n_; }
    int denominator() const { return d_; }
    // const Rational operator*(const Rational& rhs) const;
    //   ^ as a member, "2 * oneHalf" could never compile: the implicit
    //     this parameter is never eligible for implicit conversions
private:
    int n_, d_;
};

const Rational operator*(const Rational& lhs, const Rational& rhs) {  // non-member, non-friend
    return Rational(lhs.numerator() * rhs.numerator(),
                    lhs.denominator() * rhs.denominator());
}
std::ostream& operator<<(std::ostream& os, const Rational& r) {
    return os << r.numerator() << "/" << r.denominator();
}

int main() {
    const Rational oneFourth(1, 4);
    Rational result;
    result = oneFourth * 2;          // fine: 2 converts to Rational (parameter)
    std::cout << "oneFourth * 2 = " << result << "\n";
    result = 2 * oneFourth;          // hooray: works, because operator* is non-member
    std::cout << "2 * oneFourth = " << result << "\n";
    std::cout << "implemented purely via the public interface: friend not needed.\n";
}
