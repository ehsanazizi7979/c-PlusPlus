// Ch.11 — virtual functions & late binding (pp. 504–509)
#include <iostream>
using namespace std;

class Animal {
public:
    virtual void sound() { cout << "Animal makes a sound" << endl; }  // virtual: late binding
    void eat()           { cout << "Animal eats" << endl; }           // non-virtual: static binding
    virtual ~Animal() = default;   // deleting via Animal* must be safe (p. 517)
};
class Dog : public Animal {
public:
    void sound() override { cout << "Dog: woof!" << endl; }
    void eat()            { cout << "Dog: crunches kibble" << endl; } // hides Animal::eat
};
class Cat : public Animal {
public:
    void sound() override { cout << "Cat: meow!" << endl; }
};

int main() {
    Animal* zoo[3] = { new Dog(), new Cat(), new Animal() };

    cout << "-- virtual sound() through Animal* --" << endl;
    for (int i = 0; i < 3; i++)
        zoo[i]->sound();        // ONE call site, THREE behaviors (polymorphism)

    cout << "-- non-virtual eat() through Animal* --" << endl;
    for (int i = 0; i < 3; i++)
        zoo[i]->eat();          // always Animal::eat - the Chapter 9 trap, now exposed

    for (int i = 0; i < 3; i++) delete zoo[i];
    return 0;
}
