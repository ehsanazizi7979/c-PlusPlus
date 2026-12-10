// Item 7 - Declare destructors virtual in polymorphic base classes.
#include <iostream>
#include <string>

struct Point  { int x, y; };                       // no virtuals anywhere
struct PointV { int x, y; virtual ~PointV() {} };  // vptr adds a whole word

class TimeKeeper {
public:
    TimeKeeper() { std::cout << "    TimeKeeper ctor\n"; }
    virtual ~TimeKeeper() { std::cout << "    ~TimeKeeper (virtual)\n"; }
    virtual std::string getCurrentTime() const = 0;
};
class AtomicClock : public TimeKeeper {
public:
    AtomicClock() { std::cout << "    AtomicClock ctor\n"; }
    ~AtomicClock() override { std::cout << "    ~AtomicClock (derived part cleaned)\n"; }
    std::string getCurrentTime() const override { return "atomic"; }
};
// delete new AtomicClock through TimeKeeper* with a NON-virtual ~TimeKeeper:
// UNDEFINED BEHAVIOR - typically the derived part is never destroyed.

class AWOV {                 // "abstract w/o virtuals": pure virtual dtor
public:
    virtual ~AWOV() = 0;     // makes the class abstract...
};
AWOV::~AWOV() {}             // ...but the definition is still required
class Concrete : public AWOV {};

int main() {
    std::cout << "sizeof(Point)=" << sizeof(Point)
              << "  sizeof(PointV)=" << sizeof(PointV)
              << "  (the vptr costs +" << (sizeof(PointV) - sizeof(Point))
              << " bytes: 50-100% growth)\n";

    std::cout << "delete derived object via base ptr, virtual dtor:\n";
    TimeKeeper* ptk = new AtomicClock();
    delete ptk;              // whole object destroyed, derived dtor runs

    std::cout << "pure virtual destructor keeps AWOV abstract:\n";
    Concrete c;              // concrete derived class is instantiable
    std::cout << "    Concrete ok; AWOV itself could never be instantiated.\n";
    (void)c;
}
