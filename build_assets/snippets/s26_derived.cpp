// s26_derived.cpp — Base and derived classes (Lafore Ch.9)
#include <iostream>
#include <string>
using namespace std;

class Vehicle {                       // BASE class — the common features
protected:                            // visible to derived classes (and not the world)
  string name;
public:
  Vehicle(string n) : name(n) {}
  void describe() const { cout << name << " has wheels + motor\n"; }
  void move() const { cout << name << ": moving (Vehicle::move)\n"; }
};

class Car : public Vehicle {          // DERIVED: inherits everything, adds doors
  int doors;
public:
  Car(string n, int d) : Vehicle(n), doors(d) {}   // base constructor runs FIRST
  void honk() const { cout << name << ": beep beep (" << doors << " doors)\n"; }
};

class Truck : public Vehicle {        // a second derived class — same base, own feature
  int payload;                        // tons
public:
  Truck(string n, int p) : Vehicle(n), payload(p) {}
  void load() const { cout << name << ": hauling " << payload << " tons\n"; }
};

int main() {
  Car c("Car", 4);
  Truck t("Truck", 12);
  c.describe();                       // inherited, unchanged
  c.honk();                           // its own
  t.load();                           // its own

  Vehicle& r = c;                     // base-typed reference to a derived object
  r.move();                           // Vehicle::move — static binding (Chapter 11 fixes this)
  return 0;
}
