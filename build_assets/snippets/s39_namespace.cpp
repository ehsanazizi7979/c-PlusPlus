// Ch.13 — namespaces: names that can't collide (p. 647)
#include <iostream>
using namespace std;

namespace geometry {                 // library A (p. 647)
    struct Point { double x, y; };
    double area(double r) { return 3.14159 * r * r; }
    void describe() { cout << "geometry::area is a circle area" << endl; }
}
namespace graphics {                 // library B — SAME function name, no conflict
    struct Point { double x, y, z; };
    double area(double r) { return 2 * 3.14159 * r; }   // circumference, say
    void describe() { cout << "graphics::area is a circumference" << endl; }
}

int main() {
    geometry::Point a{1, 2};         // qualified names — which Point? explicit.
    graphics::Point b{1, 2, 3};
    cout << "geometry::area(3)  = " << geometry::area(3) << endl;
    cout << "graphics::area(3)  = " << graphics::area(3) << endl;

    using graphics::area;            // a using-DECLARATION imports one name...
    cout << "after using graphics::area: area(3) = " << area(3) << endl;
    // cout << area(3);               // ambiguous if BOTH were imported - that's the point

    geometry::describe();
    graphics::describe();
    cout << "points: " << a.x << "," << a.y << " vs " << b.x << "," << b.y << "," << b.z << endl;
    return 0;
}
