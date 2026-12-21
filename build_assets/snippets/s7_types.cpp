// Types, conversion, and arithmetic operators
#include <iostream>
#include <iomanip>
using namespace std;

int main()
{
    const double PI = 3.14159;      // const: assigned once, read-only after that
    char ch = 'A';                  // character constant in single quotes
    int n = 7, sum = 0;
    float f = 2.5f;                 // single-precision floating point
    double d = 0.0;                 // double precision (the usual default)

    d = n / 2;                      // integer division: 7 / 2 is 3, not 3.5
    d = double(n) / 2;              // cast: force floating-point math -> 3.5
    f += 1.5f;                      // arithmetic assignment operator
    n++;                            // increment: n becomes 8
    sum = n % 3;                    // remainder operator: 8 % 3 is 2

    cout << fixed << setprecision(2);
    cout << "d = " << d << "  f = " << f << "  n = " << n
         << "  n % 3 = " << sum << "\n";
    cout << "PI = " << PI << ", ch = " << ch
         << ", next char: " << char(ch + 1) << "\n";
    return 0;
}
