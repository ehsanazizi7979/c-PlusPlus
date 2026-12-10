// Item 27 - Minimize casting.
#include <iostream>

struct Base1 { int a = 1; };
struct Base2 { int b = 2; };
struct Derived : Base1, Base2 { int c = 3; };   // one object, several addresses

class Window {
public:
    virtual ~Window() = default;
    virtual void onResize() { ++resizeCount; }
    int resizeCount = 0;
};
class SpecialWindow : public Window {
public:
    void onResizeBuggy() {                      // what NOT to do
        static_cast<Window>(*this).onResize();  // resizes a temporary COPY
        ++specialCount;                         // of the base part!
    }
    void onResizeFixed() {
        Window::onResize();                     // say what you mean: base on *this
        ++specialCount;
    }
    int specialCount = 0;
};

int main() {
    std::cout << "a single object can have more than one address:\n";
    Derived d;
    Base2* pb2 = &d;
    std::cout << "    as Derived*: " << static_cast<void*>(&d)
              << "\n    as Base2*  : " << static_cast<void*>(pb2)
              << "   <- offset applied at runtime\n";

    std::cout << "the classic bogus cast (base part 'resized' on a copy):\n";
    SpecialWindow sw;
    sw.onResizeBuggy();
    std::cout << "    buggy : base resizeCount=" << sw.Window::resizeCount
              << ", specialCount=" << sw.specialCount << "  <- base untouched!\n";
    SpecialWindow sw2;
    sw2.onResizeFixed();
    std::cout << "    fixed : base resizeCount=" << sw2.Window::resizeCount
              << ", specialCount=" << sw2.specialCount << "\n";

    int x = 7, y = 2;
    std::cout << "even 'harmless' casts generate code: "
              << static_cast<double>(x) / y << " (int->double conversion)\n";
    std::cout << "prefer C++-style casts (visible, specific); hide necessary casts\n"
                 "inside functions; design them away with virtuals/safe containers.\n";
}
