// demo/13_extensible_shapes.cpp — the Chapter 6 "Design for Extensibility" example,
// made runnable. The first Renderer only knew about Squares; adding Circles forced
// editing render() (not closed for modification). The redesigned version works on an
// abstract Shape interface, so new shapes extend the system without touching Renderer.
#include <iostream>
#include <memory>
#include <string>
#include <vector>

// --- The extensible design (open/closed principle) ---------------------------
class Shape {
public:
    virtual ~Shape() = default;
    virtual void render() const = 0;
    virtual std::string name() const = 0;
};

class Square : public Shape {
public:
    explicit Square(double side) : m_side{side} {}
    void render() const override {
        std::cout << "  [square] drawing a " << m_side << "x" << m_side << " box\n";
    }
    std::string name() const override { return "Square"; }
private:
    double m_side;
};

class Circle : public Shape {
public:
    explicit Circle(double radius) : m_radius{radius} {}
    void render() const override {
        std::cout << "  [circle] drawing a circle of radius " << m_radius << "\n";
    }
    std::string name() const override { return "Circle"; }
private:
    double m_radius;
};

// The Renderer works on the Shape interface only -- it never has to change,
// no matter how many new shapes are added.
class Renderer {
public:
    void render(const std::vector<std::unique_ptr<Shape>>& objects) const {
        for (const auto& object : objects) { object->render(); }
    }
};

// Extension *without modification*: a Triangle is just another Shape.
class Triangle : public Shape {
public:
    Triangle(double base, double height) : m_base{base}, m_height{height} {}
    void render() const override {
        std::cout << "  [triangle] drawing base " << m_base << ", height " << m_height << "\n";
    }
    std::string name() const override { return "Triangle"; }
private:
    double m_base, m_height;
};

int main() {
    std::cout << "Version 1 shapes (squares and circles):\n";
    std::vector<std::unique_ptr<Shape>> shapes;
    shapes.push_back(std::make_unique<Square>(2.0));
    shapes.push_back(std::make_unique<Circle>(1.5));
    shapes.push_back(std::make_unique<Square>(3.5));
    Renderer renderer;
    renderer.render(shapes);

    std::cout << "\nExtending with Triangle -- Renderer is untouched (open/closed):\n";
    shapes.push_back(std::make_unique<Triangle>(3.0, 4.0));
    renderer.render(shapes);

    std::cout << "\nAll shapes rendered polymorphically: ";
    for (const auto& s : shapes) std::cout << s->name() << " ";
    std::cout << "\n";
    return 0;
}
