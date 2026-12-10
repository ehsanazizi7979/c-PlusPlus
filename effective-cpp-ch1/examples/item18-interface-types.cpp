// Item 18 - Make interfaces easy to use correctly and hard to use incorrectly.
#include <iostream>
#include <type_traits>

struct Day  { explicit Day(int d)  : val(d) {}  int val; };
struct Year { explicit Year(int y) : val(y) {}  int val; };

class Month {                       // only 12 values can ever exist
public:
    static Month Jan() { return Month(1); }  static Month Feb() { return Month(2); }
    static Month Mar() { return Month(3); }  static Month Apr() { return Month(4); }
    static Month May() { return Month(5); }  static Month Jun() { return Month(6); }
    static Month Jul() { return Month(7); }  static Month Aug() { return Month(8); }
    static Month Sep() { return Month(9); }  static Month Oct() { return Month(10); }
    static Month Nov() { return Month(11); } static Month Dec() { return Month(12); }
    int value() const { return val; }
private:
    explicit Month(int m) : val(m) {}         // no other Months can be created
    int val;
};

class Date {
public:
    Date(const Month& m, const Day& d, const Year& y)
        : m_(m.value()), d_(d.val), y_(y.val) {}
    void print() const { std::cout << "    " << m_ << "/" << d_ << "/" << y_ << "\n"; }
private:
    int m_, d_, y_;
};

int main() {
    // Date d1(30, 3, 1995);                    // error! wrong types
    // Date d2(Day(30), Month::Mar(), Year(1995)); // error! wrong order of types
    Date d(Month::Mar(), Day(30), Year(1995));  // the only shape that compiles
    d.print();
    std::cout << std::boolalpha
              << "    Date(int,int,int) constructible?  "
              << std::is_constructible<Date, int, int, int>::value << "\n"
              << "    Month from an arbitrary int?      "
              << std::is_constructible<Month, int>::value
              << "   (only the 12 factories exist)\n";
    std::cout << "same idea for resources: return shared_ptr from factories so\n"
                 "clients cannot forget (or double) the delete (Items 13, 18).\n";
}
