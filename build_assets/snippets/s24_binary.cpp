// s24_binary.cpp — Overloading binary operators (Lafore Ch.8)
#include <iostream>
#include <iomanip>
using namespace std;

class Money {
private:
  long cents;
  void print() const {                              // helper for output
    cout << "$" << cents / 100 << "." << (cents % 100 < 10 ? "0" : "") << cents % 100;
  }
public:
  Money(long c = 0) : cents(c) {}
  long get() const { return cents; }

  Money operator+(const Money& b) const {           // a + b  — member fn, one param
    return Money(cents + b.cents);
  }
  bool operator==(const Money& b) const { return cents == b.cents; }
  bool operator< (const Money& b) const { return cents <  b.cents; }
  Money& operator+=(const Money& b) {               // a += b — returns *this to chain
    cents += b.cents;
    return *this;
  }
  friend ostream& operator<<(ostream& os, const Money& m);   // friend: 2 operands, not a member
};

ostream& operator<<(ostream& os, const Money& m) {  // declared above, defined here
  os << "$" << m.cents / 100 << "." << (m.cents % 100 < 10 ? "0" : "") << m.cents % 100;
  return os;                                        // return the stream for chaining
}

int main() {
  Money a(350), b(175);                             // $3.50 and $1.75
  cout << "a = " << a << ", b = " << b << "\n";
  cout << "a + b = " << a + b << "\n";              // $5.25
  cout << "a == b ? " << (a == b ? "yes" : "no") << "\n";   // no
  cout << "a <  b ? " << (a <  b ? "yes" : "no") << "\n";   // no
  a += b;
  cout << "a += b  ->  a = " << a << "\n";          // $5.25
  cout << "b <  a  ? " << (b <  a ? "yes" : "no") << "\n";  // yes
  return 0;
}
