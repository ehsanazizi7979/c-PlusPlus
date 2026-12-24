// Live demo for Chapter 4 ("How to Benefit From Move Semantics")
// of Nicolai M. Josuttis, "C++ Move Semantics - The Complete Guide".
// Compile with: g++ -std=c++17 -O0 demo_ch4.cpp -o demo_ch4

#include <cassert>
#include <cstdlib>
#include <cstring>
#include <initializer_list>
#include <iostream>
#include <new>
#include <string>
#include <type_traits>
#include <utility>
#include <vector>

// ---------------------------------------------------------------------
// Global + string allocation instrumentation (long strings => no SSO)
// ---------------------------------------------------------------------
static long g_new = 0;
void* operator new(std::size_t n)
{
    void* p = std::malloc(n ? n : 1);
    if (!p) throw std::bad_alloc();
    ++g_new;
    return p;
}
void operator delete(void* p) throw() { std::free(p); }
void* operator new[](std::size_t n)
{
    void* p = std::malloc(n ? n : 1);
    if (!p) throw std::bad_alloc();
    ++g_new;
    return p;
}
void operator delete[](void* p) throw() { std::free(p); }

struct Stats { long allocs, copies, moves, news; };
static long s_allocs = 0, s_copies = 0, s_moves = 0;
static Stats snapshot()
{
    Stats s = {s_allocs, s_copies, s_moves, g_new};
    return s;
}
static void resetStats() { s_allocs = s_copies = s_moves = 0; }
static void printDelta(const char* label, Stats a, Stats b)
{
    std::cout << "    " << label
              << ": allocations=" << (b.allocs - a.allocs)
              << ", copies=" << (b.copies - a.copies)
              << ", moves=" << (b.moves - a.moves)
              << " (global new=" << (b.news - a.news) << ")\n";
}

class TrackedStr {
    int len;
    char* data;
public:
    TrackedStr(const char* s) : len(static_cast<int>(std::strlen(s))), data(new char[len + 1])
    {
        std::memcpy(data, s, static_cast<std::size_t>(len + 1));
        ++s_allocs;
    }
    TrackedStr(const TrackedStr& o)
        : len(o.len), data(o.len > 0 ? new char[o.len + 1] : nullptr)
    {
        if (data) std::memcpy(data, o.data, static_cast<std::size_t>(len + 1));
        ++s_allocs;
        ++s_copies;
    }
    TrackedStr(TrackedStr&& o) noexcept : len(o.len), data(o.data)
    {
        o.len = 0;
        o.data = nullptr;
        ++s_moves;
    }
    ~TrackedStr() { if (data) delete[] data; }
    const char* c_str() const { return data ? data : ""; }
};

// ---------------------------------------------------------------------
// 4.3.1 classical, 4.3.2 pass by value and move, 4.3.3 rvalue overloads,
// 4.3.3 nine overloads including const char*
// ---------------------------------------------------------------------
class PersonClassic {
    TrackedStr first, last;
public:
    PersonClassic(const TrackedStr& f, const TrackedStr& l) : first{f}, last{l} {}
};

class PersonByVal {
    TrackedStr first, last;
public:
    PersonByVal(TrackedStr f, TrackedStr l)
        : first{std::move(f)}, last{std::move(l)} {}
};

class PersonRRef {
    TrackedStr first, last;
public:
    PersonRRef(TrackedStr&& f, TrackedStr&& l)
        : first{std::move(f)}, last{std::move(l)} {}
};

class PersonFour {
    TrackedStr first, last;
public:
    PersonFour(const TrackedStr& f, const TrackedStr& l) : first{f}, last{l} {}
    PersonFour(const TrackedStr& f, TrackedStr&& l) : first{f}, last{std::move(l)} {}
    PersonFour(TrackedStr&& f, const TrackedStr& l) : first{std::move(f)}, last{l} {}
    PersonFour(TrackedStr&& f, TrackedStr&& l)
        : first{std::move(f)}, last{std::move(l)} {}
};

class PersonNine {
    TrackedStr first, last;
public:
    PersonNine(const TrackedStr& f, const TrackedStr& l) : first{f}, last{l} {}
    PersonNine(const TrackedStr& f, TrackedStr&& l) : first{f}, last{std::move(l)} {}
    PersonNine(TrackedStr&& f, const TrackedStr& l) : first{std::move(f)}, last{l} {}
    PersonNine(TrackedStr&& f, TrackedStr&& l)
        : first{std::move(f)}, last{std::move(l)} {}
    PersonNine(const char* f, const char* l) : first{f}, last{l} {}
    PersonNine(const char* f, const TrackedStr& l) : first{f}, last{l} {}
    PersonNine(const char* f, TrackedStr&& l) : first{f}, last{std::move(l)} {}
    PersonNine(const TrackedStr& f, const char* l) : first{f}, last{l} {}
    PersonNine(TrackedStr&& f, const char* l) : first{std::move(f)}, last{l} {}
};

static const char* LITERAL_F = "a firstname too long for SSO";
static const char* LITERAL_L = "a lastname too long for SSO";

template <typename P>
static void measure(const char* name, int kind)
{
    TrackedStr fname{LITERAL_F};   // long enough to always allocate
    TrackedStr lname{LITERAL_L};
    resetStats();
    Stats before = snapshot();
    {
        if (kind == 0) {           // two string literals
            P p1{LITERAL_F, LITERAL_L};
            (void)p1;
        } else if (kind == 1) {    // two existing lvalue strings
            if constexpr (std::is_constructible<P, const TrackedStr&, const TrackedStr&>::value) {
                P p2{fname, lname};
                (void)p2;
            } else {
                std::cout << "    (not constructible from named lvalues — see demo_ch4_errors.cpp)\n";
            }
        } else {                   // two strings marked std::move
            P p3{std::move(fname), std::move(lname)};
            (void)p3;
        }
    }
    printDelta(name, before, snapshot());
}

// ---------------------------------------------------------------------
// 4.3.6 setters: pass by value and move vs. const lvalue reference
// ---------------------------------------------------------------------
class PersonSetterByVal {
    std::string first{"a firstname long enough to allocate on the heap"};
public:
    void setFirstname(std::string s) { first = std::move(s); }
};
class PersonSetterByRef {
    std::string first{"a firstname long enough to allocate on the heap"};
public:
    void setFirstname(const std::string& s) { first = s; }
};

// ---------------------------------------------------------------------
// 4.4 polymorphic base & derived class (slicing-safe)
// ---------------------------------------------------------------------
class GeoObj {
protected:
    TrackedStr name;
    GeoObj(TrackedStr n) : name{std::move(n)} {}
public:
    virtual ~GeoObj() = default;   // disables generated moves in GeoObj
protected:
    GeoObj(const GeoObj&) = default;
    GeoObj(GeoObj&&) = default;    // explicitly re-enable moves
    GeoObj& operator=(const GeoObj&) = delete;  // avoid slicing
    GeoObj& operator=(GeoObj&&) = delete;
};

class Polygon : public GeoObj {   // NO destructor declared => generated move works
    std::vector<int> points;
public:
    Polygon(TrackedStr n, std::initializer_list<int> pts)
        : GeoObj{std::move(n)}, points{pts} {}
};

int main()
{
    std::cout << "=== Chapter 4 live demo: how to benefit from move semantics ===\n";

    std::cout << "\n[4.3.4] Measuring member initialization (1 Person, 2 TrackedStr members)\n";
    const char* kinds[] = {"literals", "lvalue strings", "std::move(strings)"};
    for (int kind = 0; kind < 3; ++kind) {
        std::cout << "  Argument kind: " << kinds[kind] << "\n";
        measure<PersonClassic>("const T& (classical)", kind);
        measure<PersonByVal>  ("by value + std::move", kind);
        if (kind != 1) measure<PersonRRef>   ("T&& only", kind);
        measure<PersonFour>   ("4 const&/&& overloads", kind);
        measure<PersonNine>   ("9 overloads incl. const char*", kind);
    }

    std::cout << "\n[4.3.6] Setters: updating an existing string (4 assignments)\n";
    {
        std::string name1{"Ann (long enough to allocate on the heap)"};
        std::string name2{"Constantin Alexander (long enough to allocate)"};
        PersonSetterByVal a;
        PersonSetterByRef b;
        long n0 = g_new;
        a.setFirstname(name1); a.setFirstname(name2);
        a.setFirstname(name1); a.setFirstname(name2);
        std::cout << "    setFirstname(std::string) + std::move: global new = "
                  << (g_new - n0) << " (new parameter each call)\n";
        n0 = g_new;
        b.setFirstname(name1); b.setFirstname(name2);
        b.setFirstname(name1); b.setFirstname(name2);
        std::cout << "    setFirstname(const std::string&):       global new = "
                  << (g_new - n0) << " (reuses existing capacity)\n";
    }

    std::cout << "\n[4.4] Polymorphic base + derived (slicing-safe, moves enabled)\n";
    std::cout << "    Polygon move_constructible=" << std::is_move_constructible<Polygon>::value
              << ", copy_constructible=" << std::is_copy_constructible<Polygon>::value
              << ", move_assignable=" << std::is_move_assignable<Polygon>::value << "\n";
    {
        TrackedStr s{"Poly1 name long enough to allocate"};
        Polygon p0{std::move(s), {1, 1, 1, 9, 9, 9, 9, 1}};
        Polygon p1{p0};
        resetStats();
        Stats before = snapshot();
        Polygon p2{std::move(p0)};   // moves base name AND derived points
        printDelta("Polygon p2{std::move(p0)}", before, snapshot());
    }

    std::cout << "\nAll calls completed successfully.\n";
    return 0;
}
