// Item 17 - Store newed objects in smart pointers in standalone statements.
#include <iostream>
#include <memory>
#include <stdexcept>

struct Widget {
    static int live;
    Widget()  { ++live; std::cout << "    Widget created   (live=" << live << ")\n"; }
    ~Widget() { --live; std::cout << "    Widget destroyed (live=" << live << ")\n"; }
};
int Widget::live = 0;

int priority() { throw std::runtime_error("priority() failed"); }   // may throw
void processWidget(std::shared_ptr<Widget> pw, int p) { (void)pw; (void)p; }

// ONE of the orders compilers may choose for the one-line call:
//   1) new Widget   2) priority()   3) shared_ptr ctor
void riskyOneLinerOrder() {
    Widget* raw = new Widget;          // (1) resource created...
    int p = priority();                // (2) ...exception strikes HERE...
    processWidget(std::shared_ptr<Widget>(raw), p);  // (3) never reached
}

void safeStandalone() {
    std::shared_ptr<Widget> pw(new Widget);  // standalone statement:
    processWidget(pw, priority());           // exception can't slip between
}                                            // new and the smart pointer

int main() {
    std::cout << "one-line call, compiler interleaves priority() between new\n"
                 "and the shared_ptr constructor:\n";
    int before = Widget::live;
    try { riskyOneLinerOrder(); }
    catch (const std::exception& e) { std::cout << "    caught: " << e.what() << "\n"; }
    std::cout << "widgets leaked by this call: " << Widget::live - before
              << "  <- pointer lost before the smart pointer got it\n";

    std::cout << "standalone statement version, same exception:\n";
    before = Widget::live;
    try { safeStandalone(); }
    catch (const std::exception& e) { std::cout << "    caught: " << e.what() << "\n"; }
    std::cout << "widgets leaked by this call: " << Widget::live - before
              << "  <- pw's dtor cleaned up during unwinding\n";
}
