// s27_hierarchy.cpp — Class hierarchies, overriding & scope resolution (Lafore Ch.9)
#include <iostream>
#include <string>
using namespace std;

class Employee {                       // root of the hierarchy
protected:
  string name;
  int    id;
public:
  Employee(string n, int i) : name(n), id(i) {}
  void show() const { cout << "Employee " << name << " (#" << id << ")\n"; }
};

class Manager : public Employee {      // is-an Employee, plus a department
  string dept;
public:
  Manager(string n, int i, string d) : Employee(n, i), dept(d) {}
  void show() const {                  // overrides by NAME (redefinition)
    Employee::show();                  // call the base version explicitly
    cout << "  manages " << dept << "\n";
  }
};

class Laborer : public Employee {      // another branch of the same tree
  string job;
public:
  Laborer(string n, int i, string j) : Employee(n, i), job(j) {}
  void show() const {
    Employee::show();
    cout << "  works as " << job << "\n";
  }
};

int main() {
  Manager m("Alice", 101, "Shipping");
  Laborer l("Bob", 202, "forklift");
  m.show();
  l.show();

  Employee e("Eve", 303);
  e.show();                            // plain base version

  Employee& r = m;                     // WHICH function is used?
  r.show();                            // Employee::show only — the Manager part is
                                       // skipped! (static binding; Chapter 11: virtual)
  return 0;
}
