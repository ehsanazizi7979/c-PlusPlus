// s16_overload_recursion.cpp — Overloading, recursion, inline & default args (Lafore Ch.5)
#include <iostream>
using namespace std;

int    sq(int n);                 // overload: integer version
double sq(double n);              //        and floating version
int    fact(int n);               // recursion — needs a base case!
int    power(int base, int exp = 2);   // default argument

int main() {
  cout << "sq(5)        = " << sq(5)    << "\n";   // picks int overload
  cout << "sq(2.5)      = " << sq(2.5)  << "\n";   // picks double overload
  cout << "fact(5)      = " << fact(5)  << "\n";   // 5*4*3*2*1
  cout << "power(3)     = " << power(3)     << "\n";  // exp defaults to 2
  cout << "power(2, 10) = " << power(2, 10) << "\n";
  return 0;
}

int    sq(int n)       { return n * n; }
double sq(double n)    { return n * n; }
int    fact(int n)     { return (n <= 1) ? 1 : n * fact(n - 1); }   // base case: n <= 1
int    power(int b, int e) { int r = 1; for (int i = 0; i < e; i++) r *= b; return r; }
