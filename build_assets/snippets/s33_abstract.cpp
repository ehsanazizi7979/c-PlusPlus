// Ch.11 — abstract classes, pure virtual functions, virtual destructors (pp. 510–517)
#include <iostream>
using namespace std;

class Shape {                              // abstract base: never instantiated
public:
    virtual double area() const = 0;       // pure virtual - every shape MUST say (p. 510)
    virtual void show() const { cout << "some shape, area " << area() << endl; }
    virtual ~Shape() { cout << "~Shape" << endl; }   // virtual dtor (p. 517)
};

class Circle : public Shape {
    double r;
public:
    Circle(double r) : r(r) {}
    double area() const override { return 3.14159 * r * r; }
    ~Circle() { cout << "~Circle(r=" << r << ")" << endl; }
};
class Rect : public Shape {
    double w, h;
public:
    Rect(double w, double h) : w(w), h(h) {}
    double area() const override { return w * h; }
    ~Rect() { cout << "~Rect" << endl; }
};

int main() {
    // Shape s;              // ERROR: Shape is abstract (p. 510)
    Shape* s = new Circle(2.0);
    s->show();               // virtual call -> Circle::area through the pure-virtual slot
    delete s;                // virtual dtor -> ~Circle first, then ~Shape (correct order)

    Shape* shapes[2] = { new Circle(1.0), new Rect(3.0, 4.0) };
    for (int i = 0; i < 2; i++) {
        shapes[i]->show();
        delete shapes[i];    // safe ONLY because ~Shape() is virtual
    }
    return 0;
}
