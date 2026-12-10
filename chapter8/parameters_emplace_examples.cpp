// Companion code for the Chapter 8 summary (Items 41-42).
//
// Original examples that count copies, moves, and constructions, so each
// check shows which operation ran. If the program prints
// "All Chapter 8 checks passed.", every check held.
//
// Build and run:
//   g++ -std=c++14 -Wall -Wextra -pedantic -o parameters_emplace_examples parameters_emplace_examples.cpp
//   ./parameters_emplace_examples

#include <cstddef>
#include <iostream>
#include <list>
#include <memory>
#include <string>
#include <type_traits>
#include <utility>
#include <vector>

#define CHECK(cond)                                                              \
    do {                                                                         \
        if (!(cond)) {                                                           \
            std::cerr << "check failed: " #cond " (line " << __LINE__ << ")\n";  \
            return 1;                                                            \
        }                                                                        \
    } while (0)

// ---------------------------------------------------------------------------
// Item 41: pass by value for copyable parameters that are cheap to move
// ---------------------------------------------------------------------------

// A name that counts how it was copied, moved, and assigned.
struct Name {
    static int copyCtors;
    static int moveCtors;
    static int copyAssigns;
    static int moveAssigns;

    std::string text;

    explicit Name(std::string t) : text(std::move(t)) {}
    Name(const Name& o) : text(o.text) { ++copyCtors; }
    Name(Name&& o) noexcept : text(std::move(o.text)) { ++moveCtors; }
    Name& operator=(const Name& o) { text = o.text; ++copyAssigns; return *this; }
    Name& operator=(Name&& o) noexcept { text = std::move(o.text); ++moveAssigns; return *this; }
};
int Name::copyCtors = 0;
int Name::moveCtors = 0;
int Name::copyAssigns = 0;
int Name::moveAssigns = 0;

void resetNameCounts() {
    Name::copyCtors = Name::moveCtors = 0;
    Name::copyAssigns = Name::moveAssigns = 0;
}

// Approach 1: an overload for lvalues and one for rvalues.
class RosterOverloads {
public:
    void add(const Name& n) { names.push_back(n); }
    void add(Name&& n) { names.push_back(std::move(n)); }
    std::vector<Name> names;
};

// Approach 2: a universal reference, forwarded into the container.
class RosterTemplate {
public:
    template <typename T>
    void add(T&& n) { names.push_back(std::forward<T>(n)); }
    std::vector<Name> names;
};

// Approach 3: pass by value, then move into the container.
class RosterByValue {
public:
    void add(Name n) { names.push_back(std::move(n)); }
    std::vector<Name> names;
};

// Password-style setter. Assignment, not construction, copies the parameter.
class Secret {
public:
    explicit Secret(Name n) : value(std::move(n)) {}
    void changeByValue(Name n) { value = std::move(n); }
    void changeByRef(const Name& n) { value = n; }
    Name value;
};

// Slicing: a by-value base parameter copies only the base part.
struct Base {
    virtual ~Base() = default;
    virtual int kind() const { return 1; }
};
struct Derived : Base {
    int kind() const override { return 2; }
};
int kindByValue(Base b) { return b.kind(); }
int kindByRef(const Base& b) { return b.kind(); }

// A move-only type can only be passed by value through a move.
class Holder {
public:
    void setPtr(std::unique_ptr<std::string> p) { ptr = std::move(p); }
    std::unique_ptr<std::string> ptr;
};

int checkItem41() {
    std::cout << "Item 41: pass by value for copyable parameters\n";

    // Each roster reserves space first, so no reallocation moves elements.
    // The counts then cover only the add call.
    RosterOverloads ro;
    ro.names.reserve(4);
    Name a1("Bart");
    resetNameCounts();
    ro.add(a1);
    CHECK(Name::copyCtors == 1 && Name::moveCtors == 0);
    Name a2("Jenne");
    resetNameCounts();
    ro.add(std::move(a2));
    CHECK(Name::copyCtors == 0 && Name::moveCtors == 1);

    RosterTemplate rt;
    rt.names.reserve(4);
    Name t1("Bart");
    resetNameCounts();
    rt.add(t1);
    CHECK(Name::copyCtors == 1 && Name::moveCtors == 0);
    Name t2("Jenne");
    resetNameCounts();
    rt.add(std::move(t2));
    CHECK(Name::copyCtors == 0 && Name::moveCtors == 1);

    RosterByValue rv;
    rv.names.reserve(4);
    Name v1("Bart");
    resetNameCounts();
    rv.add(v1);                       // copy into the parameter, then move in
    CHECK(Name::copyCtors == 1 && Name::moveCtors == 1);
    Name v2("Jenne");
    resetNameCounts();
    rv.add(std::move(v2));            // move into the parameter, then move in
    CHECK(Name::copyCtors == 0 && Name::moveCtors == 2);

    // Assignment-based copies: a by-value setter copies, then move-assigns.
    Secret s(Name("Supercalifragilisticexpialidocious"));
    Name newPwd("Beware the Jabberwock");
    resetNameCounts();
    s.changeByValue(newPwd);
    CHECK(Name::copyCtors == 1 && Name::moveAssigns == 1 && Name::copyAssigns == 0);
    resetNameCounts();
    s.changeByRef(newPwd);
    CHECK(Name::copyAssigns == 1 && Name::copyCtors == 0 && Name::moveAssigns == 0);
    CHECK(s.value.text == "Beware the Jabberwock");

    // Slicing: the by-value base parameter loses the derived type.
    Derived d;
    CHECK(kindByValue(d) == 1);
    CHECK(kindByRef(d) == 2);

    // A move-only argument can only be passed through a move.
    Holder h;
    auto up = std::make_unique<std::string>("Modern C++");
    h.setPtr(std::move(up));
    CHECK(up == nullptr);
    CHECK(*h.ptr == "Modern C++");

    std::cout << "  lvalues copy and rvalues move in every approach; by-value adds one move; by-value assignment copy-constructs then move-assigns; a base parameter slices: ok\n";
    return 0;
}

// ---------------------------------------------------------------------------
// Item 42: consider emplacement instead of insertion
// ---------------------------------------------------------------------------

// Counts construction from a string literal, copies, and moves.
struct Tally {
    static int fromLiteral;
    static int copies;
    static int moves;

    std::string text;

    Tally(const char* s) : text(s) { ++fromLiteral; }   // non-explicit: push_back("...") converts
    Tally(const Tally& o) : text(o.text) { ++copies; }
    Tally(Tally&& o) noexcept : text(std::move(o.text)) { ++moves; }
};
int Tally::fromLiteral = 0;
int Tally::copies = 0;
int Tally::moves = 0;

void resetTally() {
    Tally::fromLiteral = Tally::copies = Tally::moves = 0;
}

// An explicit constructor from a C string. nullptr is handled safely here,
// since the standard says the real std::regex constructor requires a non-null pointer.
class Matcher {
public:
    explicit Matcher(const char* p) : pattern(p ? p : "") {}
    std::string pattern;
};

// A resource whose release can be counted.
struct Res {
    int id;
};
int released = 0;
void releaseRes(Res* r) {
    ++released;
    delete r;
}

int checkItem42() {
    std::cout << "Item 42: emplacement versus insertion\n";

    // Insertion converts the literal to a temporary Tally, then moves it in.
    std::vector<Tally> vs;
    vs.reserve(4);
    resetTally();
    vs.push_back("xyzzy");
    CHECK(Tally::fromLiteral == 1 && Tally::moves == 1 && Tally::copies == 0);

    // Emplacement builds the element in place from the argument.
    resetTally();
    vs.emplace_back("xyzzy");
    CHECK(Tally::fromLiteral == 1 && Tally::moves == 0 && Tally::copies == 0);
    CHECK(vs[0].text == "xyzzy" && vs[1].text == "xyzzy");

    // Several constructor arguments are forwarded to std::string.
    std::vector<std::string> strs;
    strs.emplace_back(50, 'x');
    CHECK(strs.back() == std::string(50, 'x'));

    // An explicit constructor is usable by emplacement (direct initialization)
    // but not by insertion (copy initialization).
    static_assert(std::is_constructible<Matcher, std::nullptr_t>::value,
                  "direct initialization may use the explicit constructor");
    static_assert(!std::is_convertible<std::nullptr_t, Matcher>::value,
                  "copy initialization may not use the explicit constructor");
    std::vector<Matcher> ms;
    ms.emplace_back(nullptr);
    CHECK(ms.back().pattern.empty());
    ms.emplace_back("[A-Z]+");
    CHECK(ms.back().pattern == "[A-Z]+");

    // Resource-managing objects: build the owner in a named statement, so an
    // exception cannot leak the raw pointer. Then move it into the container.
    std::list<std::shared_ptr<Res>> ptrs;
    {
        std::shared_ptr<Res> spw(new Res{1}, releaseRes);
        ptrs.emplace_back(std::move(spw));
    }
    CHECK(released == 0);             // the list still owns the resource
    ptrs.clear();
    CHECK(released == 1);

    std::cout << "  insertion builds a temporary and moves it; emplacement builds in place; explicit constructors work only with emplacement: ok\n";
    return 0;
}

// ---------------------------------------------------------------------------
int main() {
    if (checkItem41() != 0) return 1;
    if (checkItem42() != 0) return 1;
    std::cout << "\nAll Chapter 8 checks passed.\n";
    return 0;
}
