// s28_aggregate.cpp — Aggregation & composition: classes within classes (Lafore Ch.9)
#include <iostream>
#include <string>
using namespace std;

class Address {                         // a class used INSIDE another class
  string street, city;
public:
  Address(string s, string c) : street(s), city(c) {
    cout << "  Address ctor : " << street << ", " << city << "\n";
  }
  ~Address() { cout << "  Address dtor\n"; }
  void show() const { cout << street << ", " << city; }
};

class Employee {                        // owns an Address — composition:
  string name;                          // the member object lives WITH the owner
  Address home;
public:
  Employee(string n, string s, string c) : name(n), home(s, c) {
    cout << "  Employee ctor: " << name << "\n";
  }
  ~Employee() { cout << "  Employee dtor: " << name << "\n"; }
  void show() const {
    cout << name << " lives at ";
    home.show();
    cout << "\n";
  }
};

int main() {
  cout << "entering scope:\n";
  {
    Employee emp("Alice", "12 Main St", "Berlin");   // member constructed WITH the owner
    emp.show();
  }
  cout << "left scope — reverse order:\n";           // dtors: Employee body, then Address
  return 0;
}
