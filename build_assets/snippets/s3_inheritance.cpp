// Inheritance: a new class acquires the properties of an existing one
#include <iostream>
using namespace std;

class Vehicle {                        // base class
protected:
    int speed;
public:
    Vehicle() : speed(0) {}
    void accelerate(int d) { speed += d; }
    void showSpeed() const { cout << "Speed: " << speed << "\n"; }
};

class Car : public Vehicle {           // derived class: a Car IS-A Vehicle
private:
    int doors;
public:
    Car(int d) : doors(d) {}
    void honk() const { cout << "Beep beep! (" << doors << " doors)\n"; }
};

int main() {
    Car sedan(4);
    sedan.accelerate(50);              // reuses Vehicle's member function
    sedan.showSpeed();                 // Speed: 50
    sedan.honk();                      // Beep beep! (4 doors)
    return 0;
}
