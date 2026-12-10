// Item 41 - Understand implicit interfaces and compile-time polymorphism.
#include <cstddef>
#include <iostream>
#include <string>

struct Widget {                       // explicit interface, runtime polymorphism
    virtual ~Widget() = default;
    virtual std::size_t size() const { return 12; }
    virtual void normalize() { std::cout << "    Widget::normalize\n"; }
    void swap(Widget& o) { std::cout << "    Widget::swap\n"; (void)o; }
};

struct Doc {                          // implicit interface: valid expressions only
    int size() const { return 42; }   // returns int, fine
    void normalize() { std::cout << "    Doc::normalize\n"; }
    void swap(Doc&) { std::cout << "    Doc::swap\n"; }
    bool operator!=(const Doc&) const { return true; }
};
struct Level {                        // same template, very different types
    struct Tag { bool operator>(int) const { return true; } };
    Tag size() const { return Tag{}; }          // NOT integral: only needs > with int
    void normalize() { std::cout << "    Level::normalize\n"; }
    void swap(Level&) { std::cout << "    Level::swap\n"; }
};
template<typename T>
bool notNasty(const T&) { return true; }        // stands in for someNastyWidget
template<typename T>
void doProcessing(T& w) {
    if (w.size() > 10 && notNasty(w)) {         // implicit interface in action
        T temp(w);                            // copy ctor
        temp.normalize();
        temp.swap(w);
    }
}

int main() {
    std::cout << "one template, two instantiations (compile-time polymorphism):\n";
    Doc d;    doProcessing(d);
    Level lv; doProcessing(lv);
    std::cout << "classes: explicit interfaces (signatures) + runtime polymorphism;\n"
                 "templates: implicit interfaces (valid expressions) + compile-time\n"
                 "polymorphism (instantiation + overload resolution).\n";
}
