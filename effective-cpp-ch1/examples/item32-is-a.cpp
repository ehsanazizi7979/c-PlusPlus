// Item 32 - Make sure public inheritance models "is-a".
#include <iostream>
#include <string>
#include <type_traits>

class Person { public: virtual ~Person() = default; };
class Student : public Person { };
void eat(const Person&)   { std::cout << "    eating (any Person ok)\n"; }
void study(const Student&){ std::cout << "    studying (Students only)\n"; }

template<class T, class = void> struct has_fly : std::false_type {};
template<class T>
struct has_fly<T, std::void_t<decltype(std::declval<T&>().fly())>> : std::true_type {};

class Bird { public: virtual ~Bird() = default; };        // no fly here
class FlyingBird : public Bird { public: virtual void fly() { std::cout << "    flying\n"; } };
class Penguin : public Bird { };                           // no fly: rejected at COMPILE time

class Rectangle {
public:
    virtual ~Rectangle() = default;
    virtual void setHeight(int h) { h_ = h; }
    virtual void setWidth(int w)  { w_ = w; }
    int height() const { return h_; }
    int width()  const { return w_; }
private:
    int h_ = 4, w_ = 4;
};
void makeBigger(Rectangle& r) {           // widens only; height must not move
    int old = r.height();
    r.setWidth(r.width() + 10);
    std::cout << "    makeBigger: height still " << r.height()
              << " (was " << old << ")\n";
}
class Square : public Rectangle { };      // "obvious" but wrong: is-a fails

int main() {
    std::cout << "is-a in action (public inheritance):\n";
    Person p; Student s;
    eat(p); eat(s); study(s);             // Student->Person converts implicitly
    std::cout << "penguins: Bird::fly absent => p.fly() could never compile\n"
              << "    has_fly<FlyingBird>=" << has_fly<FlyingBird>::value
              << ", has_fly<Penguin>=" << has_fly<Penguin>::value << "\n";
    std::cout << "the square/rectangle trap:\n";
    Square sq;
    std::cout << "    before makeBigger: " << sq.width() << "x" << sq.height() << "\n";
    makeBigger(sq);                       // inherited op breaks the square invariant
    std::cout << "    after  makeBigger: " << sq.width() << "x" << sq.height()
              << "  <- not a square anymore!\n";
    std::cout << "everything true of the base must be true of the derived;\n"
                 "otherwise model has-a / is-implemented-in-terms-of instead.\n";
}
