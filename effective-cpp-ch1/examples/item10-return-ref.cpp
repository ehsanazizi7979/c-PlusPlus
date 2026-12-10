// Item 10 - Have assignment operators return a reference to *this.
#include <iostream>

class Widget {
public:
    explicit Widget(int v = 0) : value(v) {}
    Widget& operator=(const Widget& rhs) { value = rhs.value; return *this; }
    Widget& operator+=(const Widget& rhs) { value += rhs.value; return *this; }
    Widget& operator=(int rhs) { value = rhs; return *this; }  // odd form, same rule
    int get() const { return value; }
private:
    int value;
};

int main() {
    int x, y, z;
    x = y = z = 15;               // built-ins: right-associative chains
    std::cout << "ints:    x=" << x << " y=" << y << " z=" << z << "\n";

    Widget a, b, c;
    a = b = c = Widget(7);        // chains work because operator= returns *this
    std::cout << "chained: a=" << a.get() << " (a = b = c = Widget(7))\n";

    a += Widget(1);
    (a += b) += c;                // += obeys the same convention
    std::cout << "after (a += b) += c : a=" << a.get() << "\n";

    a = 42;                       // even unconventional parameter types
    std::cout << "after a = 42        : a=" << a.get() << "\n";
    // With a void return type, every chain above would be a compile error.
}
