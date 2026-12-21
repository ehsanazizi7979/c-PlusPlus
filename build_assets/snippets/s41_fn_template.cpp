// s41_fn_template.cpp — Ch.14 §14.1 Function templates (Lafore pp. 682-688)
// One definition, any type: the compiler generates a version per type used.
#include <iostream>
using namespace std;

// simple function template (Lafore's swap idea, p. 684)
template <class T>
void swapvals(T& a, T& b) {
    T temp = a;
    a = b;
    b = temp;
}

// template with its own return type (p. 684)
template <class T>
T half(T x) {
    return x / 2;          // T picks: int halves, double halves
}

// multiple arguments of the SAME type (p. 686)
template <class T>
T largest(T a, T b, T c) {
    if (a >= b && a >= c) return a;
    if (b >= a && b >= c) return b;
    return c;
}

// two DIFFERENT type parameters (p. 686)
template <class T1, class T2>
void showboth(T1 a, T2 b) {
    cout << "  T1 value = " << a << "   T2 value = " << b << "\n";
}

int main() {
    int i1 = 3, i2 = 7;
    double d1 = 2.5, d2 = 9.1;

    cout << "=== swapvals ===" << "\n";
    swapvals(i1, i2);
    cout << "  ints:   " << i1 << ", " << i2 << "\n";      // 7, 3
    swapvals(d1, d2);
    cout << "  doubles:" << d1 << ", " << d2 << "\n";      // 9.1, 2.5

    cout << "=== half: same source, two machines ===" << "\n";
    cout << "  half<int>(7)      = " << half(7) << "\n";   // 3
    cout << "  half<double>(7.0) = " << half(7.0) << "\n"; // 3.5

    cout << "=== largest of three ===" << "\n";
    cout << "  largest(3, 9, 5)   = " << largest(3, 9, 5) << "\n";         // 9
    cout << "  largest(2.1, 4.4, 1.7) = " << largest(2.1, 4.4, 1.7) << "\n"; // 4.4

    cout << "=== two type parameters ===" << "\n";
    showboth(42, string("forty-two"));   // T1=int, T2=string
    showboth(3.14, 'P');                 // T1=double, T2=char

    // the compiler wrote: swapvals<int>, half<double>, largest<int>...
    return 0;
}
