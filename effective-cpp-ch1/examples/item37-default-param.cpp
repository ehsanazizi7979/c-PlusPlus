// Item 37 - Never redefine a function's inherited default parameter value.
#include <iostream>
#include <string>

class Shape {
public:
    enum ShapeColor { Red, Green, Blue };
    static const char* name(ShapeColor c) {
        return c == Red ? "Red" : c == Green ? "Green" : "Blue";
    }
    virtual ~Shape() = default;
    virtual void draw(ShapeColor c = Red) const = 0;
};
class Rectangle : public Shape {
public:
    // different default: bad! virtuals are dynamic, defaults are STATIC
    void draw(ShapeColor c = Green) const override {
        std::cout << "    Rectangle::draw(" << name(c) << ")\n";
    }
};
class Circle : public Shape {
public:
    void draw(ShapeColor c) const override {
        std::cout << "    Circle::draw(" << name(c) << ")\n";
    }
};

class ShapeFixed {                       // NVI: default lives in the non-virtual
public:
    enum ShapeColor { Red, Green, Blue };
    virtual ~ShapeFixed() = default;
    void draw(ShapeColor c = Red) const { doDraw(c); }
private:
    virtual void doDraw(ShapeColor c) const = 0;
};
class RectangleFixed : public ShapeFixed {
private:
    void doDraw(ShapeColor c) const override {
        std::cout << "    RectangleFixed::doDraw(" << (c == Red ? "Red" : "?") << ")\n";
    }
};

int main() {
    Shape* pr = new Rectangle;
    std::cout << "pr->draw() with static type Shape*, dynamic type Rectangle*:\n";
    pr->draw();                          // Rectangle::draw with Shape's default Red!
    std::cout << "explicit argument behaves as expected:\n";
    pr->draw(Shape::Green);
    delete pr;
    std::cout << "NVI fix: the non-virtual wrapper owns the default:\n";
    ShapeFixed* pf = new RectangleFixed;
    pf->draw();
    delete pf;
    std::cout << "virtuals bind dynamically, default values bind statically:\n"
                 "never redefine an inherited default parameter value.\n";
}
