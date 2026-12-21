// s15_reference.cpp — Reference arguments & returning by reference (Lafore Ch.5)
#include <iostream>
using namespace std;

void swapEm(int& a, int& b);      // a and b ARE the caller's variables
void getLine(int& len);           // an "output parameter"
int& maxRef(int& a, int& b);      // returning by reference

int main() {
  int x = 10, y = 20;
  cout << "before: x = " << x << ", y = " << y << "\n";
  swapEm(x, y);
  cout << "after : x = " << x << ", y = " << y << "\n";

  int len = 0;
  getLine(len);
  cout << "getLine filled len = " << len << "\n";

  int a = 3, b = 9;
  maxRef(a, b) = 100;              // function call on the LEFT of '='
  cout << "after maxRef(a,b)=100: a = " << a << ", b = " << b << "\n";
  return 0;
}

void swapEm(int& a, int& b) { int t = a; a = b; b = t; }
void getLine(int& len)      { len = 42; }
int& maxRef(int& a, int& b) { return (a > b) ? a : b; }   // alias to the larger
