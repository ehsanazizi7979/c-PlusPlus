// Item 33 - Avoid hiding inherited names.
#include <iostream>
#include <type_traits>

class Base {
public:
    virtual ~Base() = default;
    virtual void mf1()        { std::cout << "    Base::mf1()\n"; }
    virtual void mf1(int i)   { std::cout << "    Base::mf1(" << i << ")\n"; }
    virtual void mf2()        { std::cout << "    Base::mf2()\n"; }
    void mf3()                { std::cout << "    Base::mf3()\n"; }
    void mf3(double d)        { std::cout << "    Base::mf3(" << d << ")\n"; }
};
class Hidden : public Base {              // declares mf1/mf3: hides ALL base overloads
public:
    void mf1() override { std::cout << "    Hidden::mf1()\n"; }
    void mf3()          { std::cout << "    Hidden::mf3()\n"; }
};
class Visible : public Base {
public:
    using Base::mf1;                      // make hidden overloads visible again
    using Base::mf3;
    void mf1() override { std::cout << "    Visible::mf1()\n"; }
    void mf3()          { std::cout << "    Visible::mf3()\n"; }
};
class Forwarder : private Base {          // private inheritance: expose ONE overload
public:
    void mf1() override { Base::mf1(); }  // inline forwarding function
};

template<class T, class = void> struct can_mf1_int : std::false_type {};
template<class T>
struct can_mf1_int<T, std::void_t<decltype(std::declval<T&>().mf1(7))>> : std::true_type {};

int main() {
    std::cout << "name lookup: derived scope hides EVERY base name of that name\n";
    std::cout << "    can call mf1(7) on Hidden ?  " << can_mf1_int<Hidden>::value
              << "   (compile error: Base::mf1(int) is hidden)\n";
    std::cout << "    can call mf1(7) on Visible?  " << can_mf1_int<Visible>::value
              << "   (using-declarations restore it)\n";
    std::cout << "with using declarations:\n";
    Visible v;
    v.mf1(); v.mf1(7);                    // both fine now
    v.mf3(); v.mf3(3.5);                  // int converts to double for Base::mf3
    std::cout << "private inheritance + forwarding function exposes one form:\n";
    Forwarder f;
    f.mf1();
    std::cout << "    can call mf1(7) on Forwarder? " << can_mf1_int<Forwarder>::value << "\n";
    std::cout << "under public inheritance hiding is never what you want:\n"
                 "using declarations (or forwarding functions) fix it.\n";
}
