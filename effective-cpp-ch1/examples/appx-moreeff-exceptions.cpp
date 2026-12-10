// Appendix A - "Beyond Effective C++": More Effective C++, Exceptions group
// (Items 9-11): destructors prevent resource leaks; constructors must too;
// exceptions must never leave destructors. Original re-implementation.
#include <iostream>
#include <memory>
#include <stdexcept>
#include <string>

struct File {                                  // stand-in for an OS handle
    static int open_;                          // how many handles are out there
    std::string name;
    explicit File(std::string n) : name(std::move(n)) {
        ++open_; std::cout << "    [file] open  " << name << " (open=" << open_ << ")\n";
    }
    ~File() {
        --open_; std::cout << "    [file] close " << name << " (open=" << open_ << ")\n";
    }
};
int File::open_ = 0;

void risky() { throw std::runtime_error("I/O failure mid-work"); }

void leakyWork() {                             // MORE Effective C++ Item 9's villain
    File* f = new File("raw.txt");             // raw pointer: nobody owns it
    risky();                                   // exception => delete never runs
    delete f;
}

void raaiWork() {                              // Item 9: the destructor cannot be skipped
    std::unique_ptr<File> f(std::make_unique<File>("guarded.txt"));
    risky();
}                                              // unique_ptr's dtor closes the file

struct Thrower {                               // a member whose ctor can fail
    explicit Thrower(const char*) { throw std::runtime_error("boom"); }
};

class LeakyMember {                            // Item 10: leak inside a constructor
public:
    LeakyMember() : raw(new File("member-raw.txt")), mayThrow("boom") {
        // if mayThrow's ctor throws, raw's File is NEVER closed: the object
        // never existed, so no destructor ever runs for it.
    }
    ~LeakyMember() { delete raw; }
private:
    File* raw;
    Thrower mayThrow;
};

class SafeMember {                             // Item 10's fix: resource-shaped members
public:
    SafeMember() : owned(std::make_unique<File>("member-owned.txt")), mayThrow("boom") {}
private:
    std::unique_ptr<File> owned;               // already-constructed members ARE
    Thrower mayThrow;                          // destroyed when a later one throws
};

class NoEscape {                               // Item 11: dtor must swallow or abort
public:
    ~NoEscape() {
        try {
            risky();                           // "cleanup" that throws
        } catch (const std::exception& e) {
            std::cout << "    [dtor] caught \"" << e.what()
                      << "\" inside the destructor and swallowed it\n";
        }
    }
};

int main() {
    std::cout << "1) raw pointer + exception => the handle leaks:\n";
    try { leakyWork(); } catch (const std::exception& e) {
        std::cout << "    caught: " << e.what() << "\n";
    }
    std::cout << "    open handles now: " << File::open_ << "  <- the leak\n";

    std::cout << "2) destructor-managed resource => no leak (Item 9):\n";
    try { raaiWork(); } catch (const std::exception& e) {
        std::cout << "    caught: " << e.what() << "\n";
    }
    std::cout << "    open handles now: " << File::open_ << "\n";

    std::cout << "3) constructor throws after a raw member (Item 10):\n";
    try { LeakyMember lm; } catch (const std::exception& e) {
        std::cout << "    caught: " << e.what() << "\n";
    }
    std::cout << "    open handles now: " << File::open_ << "  <- member leaked\n";

    std::cout << "4) same constructor with an owning member:\n";
    try { SafeMember sm; } catch (const std::exception& e) {
        std::cout << "    caught: " << e.what() << "\n";
    }
    std::cout << "    open handles now: " << File::open_ << "\n";

    std::cout << "5) throwing destructor, contained (Item 11):\n";
    { NoEscape ne; }
    std::cout << "    program still alive: nothing escaped a destructor\n";
}
