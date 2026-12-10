// Cost driver for the Chapter 8 demo (Items 41-42). Companion to
// parameters_emplace_examples.cpp; it is not part of the checks.
//
// Build: g++ -std=c++14 -Wall -Wextra -pedantic -o parameter_cost_driver parameter_cost_driver.cpp
//
// Prints one line per combination with the operations the call performs.

#include <iostream>
#include <string>
#include <utility>
#include <vector>

struct Name {
    static int copyCtors, moveCtors, copyAssigns, moveAssigns;
    std::string text;
    explicit Name(std::string t) : text(std::move(t)) {}
    Name(const Name& o) : text(o.text) { ++copyCtors; }
    Name(Name&& o) noexcept : text(std::move(o.text)) { ++moveCtors; }
    Name& operator=(const Name& o) { text = o.text; ++copyAssigns; return *this; }
    Name& operator=(Name&& o) noexcept { text = std::move(o.text); ++moveAssigns; return *this; }
};
int Name::copyCtors = 0, Name::moveCtors = 0, Name::copyAssigns = 0, Name::moveAssigns = 0;

void reset() { Name::copyCtors = Name::moveCtors = Name::copyAssigns = Name::moveAssigns = 0; }

// Designs for adding to a container.
struct RosterOverloads {
    std::vector<Name> names;
    void add(const Name& n) { names.push_back(n); }
    void add(Name&& n) { names.push_back(std::move(n)); }
};
struct RosterTemplate {
    std::vector<Name> names;
    template <typename T> void add(T&& n) { names.push_back(std::forward<T>(n)); }
};
struct RosterByValue {
    std::vector<Name> names;
    void add(Name n) { names.push_back(std::move(n)); }
};

// Designs for assigning to an existing member.
struct TargetOverloads {
    Name value{std::string("old")};
    void set(const Name& n) { value = n; }
    void set(Name&& n) { value = std::move(n); }
};
struct TargetTemplate {
    Name value{std::string("old")};
    template <typename T> void set(T&& n) { value = std::forward<T>(n); }
};
struct TargetByValue {
    Name value{std::string("old")};
    void set(Name n) { value = std::move(n); }
};

void report(const char* item41, const char* design, const char* use, const char* arg) {
    std::cout << item41 << " design=" << design << " use=" << use << " arg=" << arg
              << " copies=" << (Name::copyCtors) << " moves=" << (Name::moveCtors)
              << " copyAssigns=" << Name::copyAssigns << " moveAssigns=" << Name::moveAssigns << "\n";
}

// Item 42: the same counts for insertion and emplacement.
struct Tally {
    static int fromLiteral, copies, moves;
    std::string text;
    Tally(const char* s) : text(s) { ++fromLiteral; }
    Tally(const Tally& o) : text(o.text) { ++copies; }
    Tally(Tally&& o) noexcept : text(std::move(o.text)) { ++moves; }
};
int Tally::fromLiteral = 0, Tally::copies = 0, Tally::moves = 0;

int main() {
    // Adding a fresh name to a container that has room, so nothing reallocates.
    for (int isRvalue = 0; isRvalue < 2; ++isRvalue) {
        const char* arg = isRvalue ? "rvalue" : "lvalue";
        {
            RosterOverloads r; r.names.reserve(4);
            Name n("Bart"); reset();
            if (isRvalue) r.add(std::move(n)); else r.add(n);
            report("item41", "overload", "add", arg);
        }
        {
            RosterTemplate r; r.names.reserve(4);
            Name n("Bart"); reset();
            if (isRvalue) r.add(std::move(n)); else r.add(n);
            report("item41", "universal", "add", arg);
        }
        {
            RosterByValue r; r.names.reserve(4);
            Name n("Bart"); reset();
            if (isRvalue) r.add(std::move(n)); else r.add(n);
            report("item41", "byvalue", "add", arg);
        }
    }
    // Assigning a new name to an existing member.
    for (int isRvalue = 0; isRvalue < 2; ++isRvalue) {
        const char* arg = isRvalue ? "rvalue" : "lvalue";
        {
            TargetOverloads t;
            Name n("Jenne"); reset();
            if (isRvalue) t.set(std::move(n)); else t.set(n);
            report("item41", "overload", "assign", arg);
        }
        {
            TargetTemplate t;
            Name n("Jenne"); reset();
            if (isRvalue) t.set(std::move(n)); else t.set(n);
            report("item41", "universal", "assign", arg);
        }
        {
            TargetByValue t;
            Name n("Jenne"); reset();
            if (isRvalue) t.set(std::move(n)); else t.set(n);
            report("item41", "byvalue", "assign", arg);
        }
    }

    // Item 42: a literal added to a vector of Tally.
    {
        std::vector<Tally> v; v.reserve(4);
        Tally::fromLiteral = Tally::copies = Tally::moves = 0;
        v.push_back("xyzzy");
        std::cout << "item42 op=push_back fromLiteral=" << Tally::fromLiteral
                  << " copies=" << Tally::copies << " moves=" << Tally::moves << "\n";
    }
    {
        std::vector<Tally> v; v.reserve(4);
        Tally::fromLiteral = Tally::copies = Tally::moves = 0;
        v.emplace_back("xyzzy");
        std::cout << "item42 op=emplace_back fromLiteral=" << Tally::fromLiteral
                  << " copies=" << Tally::copies << " moves=" << Tally::moves << "\n";
    }
    return 0;
}
