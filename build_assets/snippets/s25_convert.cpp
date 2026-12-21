// s25_convert.cpp — Conversions between objects and basic types (Lafore Ch.8)
#include <iostream>
using namespace std;

class Money {
private:
  long cents;
public:
  Money(double d = 0) : cents(static_cast<long>(d * 100 + 0.5)) {}  // basic -> object
  operator double() const {                          // object -> basic
    return static_cast<double>(cents) / 100.0;
  }
  void show() const {
    cout << "$" << cents / 100 << "." << (cents % 100 < 10 ? "0" : "") << cents % 100;
  }
};

int main() {
  Money price(12.50);
  cout << "price = "; price.show(); cout << "\n";    // $12.50

  double d = price;                                  // object -> double (operator double)
  cout << "price as double = " << d << "\n";          // 12.5

  Money sale = 4.99;                                 // double -> Money (conversion ctor)
  cout << "sale = "; sale.show(); cout << "\n";       // $4.99

  double total = sale + 1.50;                        // 1.50 -> Money, Money + Money, -> double
  cout << "sale + 1.50 = " << total << "\n";          // 6.49
  return 0;
}
