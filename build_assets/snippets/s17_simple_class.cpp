// s17_simple_class.cpp — A simple class: blueprint vs. objects (Lafore Ch.6)
#include <iostream>
using namespace std;

class smallobj {                 // the CLASS — a blueprint; creates no objects yet
private:
  int data;                      // each object gets its own copy of this
public:
  void setdata(int d);           // declarations (defined outside, below)
  void showdata() const;
};

void smallobj::setdata(int d) { data = d; }         // member functions need Scope::
void smallobj::showdata() const { cout << "data = " << data << "\n"; }

int main() {
  smallobj s1, s2;               // two OBJECTS — separate memory, separate data
  s1.setdata(1066);              // call bound to a specific object
  s2.setdata(1776);
  s1.showdata();                 // data = 1066
  s2.showdata();                 // data = 1776
  return 0;
}
