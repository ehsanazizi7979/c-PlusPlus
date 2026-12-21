// s43_exc.cpp — Ch.14 §14.3 Exceptions (Lafore pp. 703-719)
// try / throw / catch: errors travel up the stack to a handler that cares.
#include <iostream>
#include <new>        // std::bad_alloc (p. 717)
#include <cstring>
using namespace std;

// "exceptions with arguments" (p. 714): throw an OBJECT that carries data
struct Distance {
    int feet;
    double inches;
    Distance(int f, double i) : feet(f), inches(i) {}
};

double safe_divide(double a, double b) {
    if (b == 0.0)
        throw string("divide by zero");   // throw a value (p. 704)
    return a / b;
}

void check_feet(int f) {
    if (f < 0)
        throw f;                          // throw an int code (p. 710)
}

void range_check(int idx) {
    if (idx > 100)
        throw Distance(3, 11.5);          // throw an object (p. 714)
}

int main() {
    cout << "=== simple throw / catch ===" << "\n";
    try {
        cout << "  10 / 4 = " << safe_divide(10, 4) << "\n";
        cout << "  10 / 0 = " << safe_divide(10, 0) << "\n";   // never prints
        cout << "  (unreachable)\n";
    } catch (const string& msg) {
        cout << "  caught string: " << msg << "\n";
    }

    cout << "=== multiple catch clauses, matched by TYPE (p. 710) ===" << "\n";
    try          { check_feet(-2); }
    catch (int code)                 { cout << "  caught int code " << code << "\n"; }
    catch (const char* msg)          { cout << "  caught c-string\n"; }

    try          { range_check(500); }
    catch (const Distance& d) {
        cout << "  caught Distance: " << d.feet << "' " << d.inches << "\"\n";
    }

    cout << "=== nested try: inner handler can rethrow (p. 718) ===" << "\n";
    try {
        try { safe_divide(1, 0); }
        catch (const string& m) {
            cout << "  inner caught, rethrowing...\n";
            throw;                        // bare throw = pass it up
        }
    } catch (const string& m) {
        cout << "  outer caught: " << m << "\n";
    }

    cout << "=== bad_alloc when new fails (p. 717) ===" << "\n";
    try {
        int* p = new int[1000000000000L]; // absurd size
        delete[] p;
    } catch (const bad_alloc& e) {
        cout << "  caught bad_alloc: " << e.what() << "\n";
    }

    cout << "=== no handler in the chain => std::terminate (p. 705) ===\n";
    // cout << safe_divide(1, 0);   // uncommented: program ABORTS
    cout << "(that line stays commented — try/catch is the safety net)\n";
    return 0;
}
