// s18_ctors.cpp — Constructors, destructors & overloaded constructors (Lafore Ch.6)
#include <iostream>
using namespace std;

class Counter {
private:
  int count;
public:
  Counter()           : count(0)    { cout << "ctor (default)    -> count = 0\n"; }
  Counter(int start)  : count(start){ cout << "ctor (overloaded) -> count = " << start << "\n"; }
  ~Counter()                        { cout << "dtor              -> count = " << count << "\n"; }
  void inc()         { count++; }
  int  get() const   { return count; }
};

void bump(Counter& c) { c.inc(); c.inc(); }   // object as argument (by reference)

int main() {
  Counter c1;            // constructor runs automatically
  Counter c2(100);       // overloaded constructor
  bump(c1);              // c1: 0 -> 2
  cout << "c1 = " << c1.get() << ", c2 = " << c2.get() << "\n";
  return 0;
}                        // destructors run here, reverse order: c2 then c1
