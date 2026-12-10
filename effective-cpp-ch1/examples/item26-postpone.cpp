// Item 26 - Postpone variable definitions as long as possible.
#include <iostream>
#include <stdexcept>

struct Counters { static int ctors, dtors, assigns; };
int Counters::ctors = 0; int Counters::dtors = 0; int Counters::assigns = 0;

class Widget {
public:
    Widget() { ++Counters::ctors; }
    explicit Widget(int v) : value(v) { ++Counters::ctors; }
    Widget& operator=(int v) { ++Counters::assigns; value = v; return *this; }
    ~Widget() { ++Counters::dtors; }
    int value = 0;
};
const int MinimumPasswordLength = 8;

void tooSoon(bool passwordTooShort) {          // pays ctor+dtor even on the throw path
    Widget encrypted;                          // defined before it's needed
    if (passwordTooShort) throw std::logic_error("Password is too short");
    encrypted = 42;
}
void postponed(bool passwordTooShort) {        // definition waits for real need
    if (passwordTooShort) throw std::logic_error("Password is too short");
    Widget encrypted(42);                      // postponed AND initialized
    (void)encrypted;
}

int main() {
    std::cout << "exception path, definition too soon:\n";
    Counters::ctors = Counters::dtors = Counters::assigns = 0;
    try { tooSoon(true); } catch (const std::exception& e) {
        std::cout << "    caught: " << e.what() << "\n"; }
    std::cout << "    paid " << Counters::ctors << " ctor + " << Counters::dtors
              << " dtor for an object never used\n";
    std::cout << "exception path, definition postponed:\n";
    Counters::ctors = Counters::dtors = Counters::assigns = 0;
    try { postponed(true); } catch (const std::exception& e) {
        std::cout << "    caught: " << e.what() << "\n"; }
    std::cout << "    paid " << Counters::ctors << " ctors + " << Counters::dtors << " dtors\n";

    std::cout << "loops, n = 3 (A: define outside + assign, B: define inside):\n";
    Counters::ctors = Counters::dtors = Counters::assigns = 0;
    { Widget w; for (int i = 0; i < 3; ++i) w = i; }
    std::cout << "    A: " << Counters::ctors << " ctor + " << Counters::dtors
              << " dtor + " << Counters::assigns << " assigns\n";
    Counters::ctors = Counters::dtors = Counters::assigns = 0;
    { for (int i = 0; i < 3; ++i) { Widget w(i); } }
    std::cout << "    B: " << Counters::ctors << " ctors + " << Counters::dtors
              << " dtors + " << Counters::assigns << " assigns\n";
    std::cout << "default to B unless assignment beats a ctor-dtor pair AND the\n"
                 "loop is performance-sensitive; B also keeps scopes small.\n";
}
