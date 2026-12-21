// Overloading and a first taste of polymorphism
#include <iostream>
using namespace std;

void print(int n)    { cout << "int: "    << n << "\n"; }   // same name,
void print(double d) { cout << "double: " << d << "\n"; }   // different parameters

class Animal {                                  // base class
public:
    virtual ~Animal() = default;                // virtual destructor for polymorphic base
    virtual void speak() const { cout << "...\n"; }   // virtual = runtime choice
};
class Dog : public Animal {
public:
    void speak() const override { cout << "Woof!\n"; }
};
class Cat : public Animal {
public:
    void speak() const override { cout << "Meow!\n"; }
};

int main() {
    print(42);            // overload resolved at compile time
    print(3.14);
    const Animal* zoo[3] = { new Dog(), new Cat(), new Animal() };
    for (const Animal* a : zoo) a->speak();   // one interface, many forms
    for (const Animal* a : zoo) delete a;
    return 0;
}
