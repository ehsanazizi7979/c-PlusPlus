// s23_unary.cpp — Overloading unary operators (Lafore Ch.8)
#include <iostream>
using namespace std;

class Counter {
private:
  int n;
public:
  Counter(int v = 0) : n(v) {}
  int get() const { return n; }

  Counter operator-() const { return Counter(-n); }   // unary minus:   -c
  Counter& operator++()     { ++n; return *this; }     // prefix:        ++c  (returns ref)
  Counter operator++(int)   {                          // postfix:       c++
    Counter t = *this;      // dummy int parameter distinguishes it from prefix
    ++n;
    return t;               // returns the OLD value
  }
};

int main() {
  Counter c(5);
  cout << "c        = " << c.get() << "\n";            // 5
  cout << "-c       = " << (-c).get() << "\n";         // -5
  cout << "++c      = " << (++c).get() << "\n";        // 6  (c is now 6)
  Counter d = c++;
  cout << "d = c++  : d = " << d.get() << ", c = " << c.get() << "\n";  // 6, 7
  cout << "++(++c)  = " << (++(++c)).get() << "\n";    // 9  — chaining works (ref return)
  return 0;
}
