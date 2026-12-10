// Item 39 - Use private inheritance judiciously.
#include <iostream>
#include <type_traits>

class Person { };
class StudentPub  : public  Person { };
class StudentPriv : private Person { };         // NOT is-a

class Timer {
public:
    explicit Timer(int hz) : hz(hz) {}
    virtual ~Timer() = default;
    virtual void onTick() const { std::cout << "    generic tick\n"; }
private:
    int hz;
};
class Widget : private Timer {                  // is-implemented-in-terms-of
public:
    Widget() : Timer(1) {}
    void simulateTick() const { onTick(); }     // clients cannot call onTick
private:
    void onTick() const override { std::cout << "    Widget collects usage stats\n"; }
};

class Empty { };                                // no data, no virtuals, no vbases
class HoldsMember { private: int x = 0; Empty e; };
class HoldsBase : private Empty { private: int x = 0; };

int main() {
    std::cout << "private inheritance is not is-a:\n";
    std::cout << "    StudentPub*  -> Person* convertible? "
              << std::is_convertible<StudentPub*, Person*>::value << "\n";
    std::cout << "    StudentPriv* -> Person* convertible? "
              << std::is_convertible<StudentPriv*, Person*>::value << "\n";
    std::cout << "but it lets a class redefine inherited virtuals:\n";
    Widget w;
    w.simulateTick();                           // Timer::onTick redefined privately
    std::cout << "empty base optimization (edge case that beats composition):\n";
    std::cout << "    sizeof(int)=" << sizeof(int)
              << "  sizeof(HoldsMember)=" << sizeof(HoldsMember)
              << "  sizeof(HoldsBase)=" << sizeof(HoldsBase) << "\n";
    std::cout << "prefer composition whenever you can; private inheritance only\n"
                 "when you must (protected members / virtual redefinition / EBO).\n";
}
