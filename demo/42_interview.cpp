// Demo 42: Appendix A — C++ Interviews. The classic interview topics made
// runnable: reference members and deleted default ctors, the code-review
// Buggy class, std::string vs C-style strings, smart pointers, operator
// overloading (Fraction), const vs constexpr, mutable, the remove-erase
// idiom, optional/variant, and a seeded pseudorandom generator.
#include <algorithm>
#include <iostream>
#include <memory>
#include <numeric>
#include <optional>
#include <random>
#include <string>
#include <utility>
#include <variant>
#include <vector>
using namespace std;

// --- References must be bound: no default constructor (the Gwenyth example).
class Gwenyth {
public:
    explicit Gwenyth(int& i) : m_caversham { i } {}
    int read() const { return m_caversham; }
private:
    int& m_caversham;
};

// --- The reviewed class after fixes (the Buggy example).
class Reviewed final {
public:
    explicit Reviewed(int param) : m_param { param } {}
    void turtle(int i, int j) { cout << "  turtle: i is " << i << ", j is " << j << '\n'; }
    double fjord(double val) { return val * m_param; }
private:
    int m_param;
    double m_graphicDimension { 0.0 };   // value semantics, not double*
};

// --- Operator overloading: a Fraction class (Chapter 15 question).
class Fraction {
public:
    Fraction(int num, int den) : m_num { num }, m_den { den } {}
    Fraction operator+(const Fraction& rhs) const
    {
        return Fraction { m_num * rhs.m_den + rhs.m_num * m_den, m_den * rhs.m_den };
    }
    string str() const
    {
        return to_string(m_num) + "/" + to_string(m_den);
    }
private:
    int m_num, m_den;
};

class Counters {
public:
    void hit() const { ++m_count; }        // mutable data member
    int count() const { return m_count; }
private:
    mutable int m_count { 0 };
};

int main()
{
    cout << "Reference member bound in constructor:\n";
    int x { 42 };
    Gwenyth g { x };
    cout << "  Gwenyth reads " << g.read() << '\n';

    cout << "Reviewed class (formerly Buggy):\n";
    Reviewed r { 7 };
    r.turtle(1, 2);
    cout << "  fjord(1.5) = " << r.fjord(1.5) << '\n';

    cout << "std::string vs C-style strings:\n";
    string a { "Hello" }, b { ", world!" };
    a += b;
    cout << "  appended: " << a << " (size " << a.size() << ")\n";

    cout << "Smart pointers clean up automatically:\n";
    {
        auto p { make_unique<int[]>(5) };
        for (int i { 0 }; i < 5; ++i) { p[i] = i * i; }
        cout << "  squares: ";
        for (int i { 0 }; i < 5; ++i) { cout << p[i] << ' '; }
        cout << "(unique_ptr frees on scope exit)\n";
    }

    cout << "Operator overloading with Fraction:\n";
    Fraction f1 { 1, 2 }, f2 { 1, 3 };
    cout << "  " << f1.str() << " + " << f2.str() << " = " << (f1 + f2).str() << '\n';

    cout << "const vs constexpr vs mutable:\n";
    constexpr int compileTime { 6 * 7 };
    const int runTime { compileTime + 1 };
    cout << "  constexpr " << compileTime << ", const " << runTime << '\n';
    Counters counters;
    counters.hit();
    counters.hit();
    cout << "  const member function incremented mutable count to "
         << counters.count() << '\n';

    cout << "Remove-erase idiom:\n";
    vector<int> v { 1, 2, 3, 4, 5, 6 };
    v.erase(remove_if(v.begin(), v.end(), [](int i) { return i % 2 == 0; }), v.end());
    cout << "  odds:";
    for (int i : v) { cout << ' ' << i; }
    cout << '\n';

    cout << "Vocabulary types:\n";
    optional<string> maybe { "present" };
    variant<int, string> var { string { "string alternative" } };
    cout << "  optional value: " << *maybe
         << ", variant index " << var.index() << '\n';

    cout << "Pseudorandom numbers (seeded, deterministic):\n";
    minstd_rand engine { 42 };
    uniform_int_distribution<int> dist { 1, 6 };
    cout << "  rolls:";
    for (int i { 0 }; i < 5; ++i) { cout << ' ' << dist(engine); }
    cout << '\n';
    return 0;
}
