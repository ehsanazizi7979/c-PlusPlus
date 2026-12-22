// ch3_special_rules.cpp -- Chapter 3, Sections 3.3.2-3.3.7 made observable.
// Each type declares a different subset of the special member functions.
// type_traits shows *whether* copy/move are callable; moving an object and
// inspecting the source afterwards shows whether a real move happened or
// the copy fallback was used (with libstdc++ a real string move leaves the
// source empty -- the standard guarantees only "valid but unspecified").
// Build: g++ -std=c++11 -O2 -Wall -Wextra ch3_special_rules.cpp -o ch3_rules && ./ch3_rules
#include <iostream>
#include <string>
#include <type_traits>
#include <utility>  // std::move

template <typename T>
void report(const char* label)
{
    std::cout << label
              << "  copy-ctor=" << std::is_copy_constructible<T>::value
              << " move-ctor=" << std::is_move_constructible<T>::value
              << " copy-assign=" << std::is_copy_assignable<T>::value
              << " move-assign=" << std::is_move_assignable<T>::value << "\n";
}

// 3.3.2 Default: nothing declared -> copy AND move are generated.
struct DefaultPerson {
    std::string first, last;
    DefaultPerson(const char* f, const char* l) : first{f}, last{l} {}
};

// 3.3.3 Declared copying (even =default!) disables generated moving.
// Moves still compile -- via the copy fallback.
struct CopyDeclaredPerson {
    std::string first, last;
    CopyDeclaredPerson(const char* f, const char* l) : first{f}, last{l} {}
    CopyDeclaredPerson(const CopyDeclaredPerson&) = default;             // user-declared
    CopyDeclaredPerson& operator=(const CopyDeclaredPerson&) = default;  // user-declared
    // no move operations declared -> automatically generated ones are disabled
};

// 3.3.1/3.3.3 A declared destructor -- even =default -- has the same effect.
struct DtorDeclaredPerson {
    std::string first, last;
    DtorDeclaredPerson(const char* f, const char* l) : first{f}, last{l} {}
    ~DtorDeclaredPerson() = default;  // user-declared destructor disables generated moves
};

// 3.3.4 Declared moving disables copying -> move-only type.
struct MoveOnlyPerson {
    std::string first, last;
    MoveOnlyPerson(const char* f, const char* l) : first{f}, last{l} {}
    MoveOnlyPerson(MoveOnlyPerson&&) = default;              // user-declared move
    MoveOnlyPerson& operator=(MoveOnlyPerson&&) = default;   // user-declared move
    // copy operations are implicitly deleted now
};

// 3.3.5 Copying enabled, moving deleted: possible, but (book says) nonsense.
struct MoveDeletedPerson {
    std::string first, last;
    MoveDeletedPerson(const char* f, const char* l) : first{f}, last{l} {}
    MoveDeletedPerson(const MoveDeletedPerson&) = default;
    MoveDeletedPerson& operator=(const MoveDeletedPerson&) = default;
    MoveDeletedPerson(MoveDeletedPerson&&) = delete;              // never do this (3.3.5)
    MoveDeletedPerson& operator=(MoveDeletedPerson&&) = delete;   // never do this (3.3.5)
};

// 3.3.7 Member-wise generation: Invoice declares no special member functions,
// so its move is generated -- it moves the string id but must COPY cust
// (whose move operations are disabled above).
struct Invoice {
    std::string id;
    CopyDeclaredPerson cust;
    Invoice(const char* i, const char* custName) : id{i}, cust{custName, "Doe"} {}
};

int main()
{
    std::cout << "== Traits: is copy/move callable at all? (3.3.2-3.3.5) ==\n";
    report<DefaultPerson>("Default       ");
    report<CopyDeclaredPerson>("CopyDeclared  ");
    report<DtorDeclaredPerson>("DtorDeclared  ");
    report<MoveOnlyPerson>("MoveOnly      ");
    report<MoveDeletedPerson>("MoveDeleted   ");
    report<Invoice>("Invoice       ");

    std::cout << "\n== Runtime: did a real move happen? (inspect the source) ==\n";

    DefaultPerson p1{"Tina", "Fox"};
    DefaultPerson p1m{std::move(p1)};   // generated move constructor
    std::cout << "Default:        moved-from first=\"" << p1.first
              << "\"  (empty => really moved)\n";

    CopyDeclaredPerson p2{"Tina", "Fox"};
    CopyDeclaredPerson p2m{std::move(p2)};  // compiles... but copies (fallback)
    std::cout << "CopyDeclared:   moved-from first=\"" << p2.first
              << "\"  (intact => secretly copied)\n";

    DtorDeclaredPerson p3{"Tina", "Fox"};
    DtorDeclaredPerson p3m{std::move(p3)};  // same fallback via copy ctor
    std::cout << "DtorDeclared:   moved-from first=\"" << p3.first
              << "\"  (intact => secretly copied)\n";

    MoveOnlyPerson p4{"Tina", "Fox"};
    // MoveOnlyPerson p4copy{p4};        // ERROR: copy ctor deleted (3.3.4)
    MoveOnlyPerson p4m{std::move(p4)};  // OK: real move
    std::cout << "MoveOnly:       moved-from first=\"" << p4.first
              << "\"  (empty => really moved; copying would not compile)\n";

    MoveDeletedPerson p5{"Tina", "Fox"};
    MoveDeletedPerson p5copy{p5};       // OK: copying works
    // MoveDeletedPerson p5m{std::move(p5)};  // ERROR: move ctor deleted,
    //                                         // and NO copy fallback (3.3.5)
    std::cout << "MoveDeleted:    copy first=\"" << p5copy.first
              << "\"  (copy OK; moving would not compile at all)\n";

    std::cout << "\n== Member-wise: Invoice's generated move (3.3.7) ==\n";
    Invoice inv{"INV-2026-001-averylongid", "Jane"};
    Invoice invMoved{std::move(inv)};
    std::cout << "  source id   =\"" << inv.id << "\"  (moved: empty)\n";
    std::cout << "  source cust =\"" << inv.cust.first << " " << inv.cust.last
              << "\"  (copied: intact)\n";
    std::cout << "  destination = id \"" << invMoved.id << "\", cust \""
              << invMoved.cust.first << " " << invMoved.cust.last << "\"\n";
}
