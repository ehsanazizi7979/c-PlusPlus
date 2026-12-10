// Item 34 - Differentiate between inheritance of interface and of implementation.
#include <iostream>
#include <string>

class Shape {
public:
    virtual ~Shape() = default;
    virtual void draw() const = 0;                 // interface only
    virtual void error(const std::string& msg)     // interface + default impl
        { std::cout << "    [default error] " << msg << "\n"; }
    int objectID() const { return 42; }            // interface + MANDATORY impl
};
class Rectangle : public Shape {
public:
    void draw() const override { std::cout << "    Rectangle::draw\n"; }
};
class Ellipse : public Shape {
public:
    void draw() const override { std::cout << "    Ellipse::draw\n"; }
    void error(const std::string&) override { std::cout << "    Ellipse's own error handling\n"; }
};

struct Airport { std::string code; };
class Airplane {                                    // the classic mistake
public:
    virtual ~Airplane() = default;
    virtual void fly(const Airport& d)
        { std::cout << "    generic autopilot to " << d.code << "\n"; }
};
class ModelA : public Airplane { };                 // default is right for A...
class ModelC : public Airplane { };                 // ...and WRONG for C (forgot!)

class AirplaneFixed {                               // sever interface from default
public:
    virtual ~AirplaneFixed() = default;
    virtual void fly(const Airport& d) = 0;         // interface only
protected:
    void defaultFly(const Airport& d)               // non-virtual implementation
        { std::cout << "    generic autopilot to " << d.code << "\n"; }
};
class ModelAFix : public AirplaneFixed {
public:
    void fly(const Airport& d) override { defaultFly(d); }   // opt in explicitly
};
class ModelCFix : public AirplaneFixed {
public:
    void fly(const Airport& d) override
        { std::cout << "    ModelC's own flight plan to " << d.code << "\n"; }
};

int main() {
    Rectangle r; Ellipse e;
    std::cout << "pure virtual: interface only; simple virtual: + default;\n"
              << "non-virtual: + mandatory implementation (objectID="
              << r.objectID() << ")\n";
    r.draw(); r.error("boom");
    e.draw(); e.error("boom");
    std::cout << "simple virtual default inherited by accident:\n";
    Airplane* pa = new ModelC;
    pa->fly(Airport{"PDX"});                        // disaster: flies like A/B
    delete pa;
    std::cout << "pure virtual + protected default: no silent inheritance:\n";
    AirplaneFixed* pf = new ModelCFix;
    pf->fly(Airport{"PDX"});                        // ModelC must say what it wants
    delete pf;
    std::cout << "choose per function: interface only / + default / + mandatory.\n";
}
