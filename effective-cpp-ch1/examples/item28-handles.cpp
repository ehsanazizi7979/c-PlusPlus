// Item 28 - Avoid returning "handles" to object internals.
#include <iostream>
#include <memory>
#include <set>

class Point {
public:
    Point(int x, int y) : x_(x), y_(y) { live.insert(this); }
    ~Point() { live.erase(this); }
    void setX(int v) { x_ = v; }
    int x() const { return x_; }
    static bool alive(const Point* p) { return live.count(p) != 0; }
private:
    int x_;
    int y_ = 0;
    static std::set<const Point*> live;
};
std::set<const Point*> Point::live;

struct RectData {
    Point ulhc, lrhc;
    RectData(int x1, int y1, int x2, int y2) : ulhc(x1, y1), lrhc(x2, y2) {}
};

class Rectangle {
public:
    Rectangle(int x1, int y1, int x2, int y2)
        : pData(std::make_shared<RectData>(x1, y1, x2, y2)) {}
    Point& upperLeft() const { return pData->ulhc; }         // too permissive!
    const Point& lowerRight() const { return pData->lrhc; }  // read-only handle
private:
    std::shared_ptr<RectData> pData;
};

const Rectangle boundingBox() { return Rectangle(0, 0, 100, 100); }

int main() {
    const Rectangle rec(0, 0, 100, 100);
    std::cout << "const Rectangle, yet a non-const handle lets clients write:\n";
    rec.upperLeft().setX(50);          // the "const" object just changed!
    std::cout << "    upper-left x is now " << rec.upperLeft().x()
              << "  (const member function, mutable result)\n";

    std::cout << "dangling handle from a temporary:\n";
    const Point* p = &(boundingBox().upperLeft());  // temp dies at the semicolon
    std::cout << "    point still alive after the statement? " << std::boolalpha
              << Point::alive(p) << "  <- the handle dangles\n";
    std::cout << "handles = references, pointers, iterators; returning them\n"
                 "defeats encapsulation, breaks constness, and dangles.\n";
}
