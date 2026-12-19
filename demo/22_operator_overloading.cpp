// Demo 22: Overloading C++ Operators (Chapter 15)
// The chapter's SpreadsheetCell toolbox made runnable: unary minus, prefix and
// postfix increment (the dummy-int hack), stream insertion/extraction that
// nests, an explicit conversion operator, operator[] with read-only access,
// and a Squarer functor -- compiled with g++ -std=c++20.
#include <iostream>
#include <sstream>
#include <string>
#include <utility>
using namespace std;

class SpreadsheetCell
{
public:
    SpreadsheetCell() = default;
    explicit SpreadsheetCell(double value) : m_value { value } {}

    // Unary minus: const, returns a new object by value
    SpreadsheetCell operator-() const { return SpreadsheetCell { -m_value }; }

    // Prefix ++: returns reference to updated object
    SpreadsheetCell& operator++() { ++m_value; return *this; }
    // Postfix ++: dummy int, returns the old value
    SpreadsheetCell operator++(int)
    {
        auto oldCell { *this };
        ++(*this);
        return oldCell;
    }

    // Conversion operator: explicit to avoid ambiguity with operator+
    explicit operator double() const { return m_value; }

    double getValue() const { return m_value; }
    void set(double value) { m_value = value; }

private:
    double m_value { 0 };
};

// Global operators: the stream must be the left operand
ostream& operator<<(ostream& ostr, const SpreadsheetCell& cell)
{
    ostr << cell.getValue();
    return ostr;
}

istream& operator>>(istream& istr, SpreadsheetCell& cell)
{
    double value;
    istr >> value;
    cell.set(value);
    return istr;
}

// Minimal Array with operator[]: grow-on-write, read-only via const overload
class IntArray
{
public:
    int& operator[](size_t x)
    {
        if (x >= m_size) m_size = x + 1;
        if (x >= m_capacity) {
            size_t newCap { x + 4 };
            auto* bigger { new int[newCap] {} };
            for (size_t i { 0 }; i < m_capacity; ++i) bigger[i] = m_elements[i];
            delete[] m_elements;
            m_elements = bigger;
            m_capacity = newCap;
        }
        return m_elements[x];
    }
    const int& operator[](size_t x) const { return m_elements[x]; }
    size_t getSize() const { return m_size; }
    ~IntArray() { delete[] m_elements; }

private:
    int* m_elements { nullptr };
    size_t m_size { 0 };
    size_t m_capacity { 0 };
};

// Functor: overloaded function call operator
class Squarer
{
public:
    int operator()(int value) const { return value * value; }
};

int main()
{
    // Unary minus and prefix/postfix increment
    SpreadsheetCell c1 { 4 };
    SpreadsheetCell c3 { -c1 };
    cout << "c1 = " << c1 << ", -c1 = " << c3 << endl;
    cout << "c1++ returns " << c1++ << ", now c1 = " << c1 << endl;
    cout << "++c1 returns " << ++c1 << endl;

    // Explicit conversion operator
    SpreadsheetCell cell { 1.23 };
    double d1 { static_cast<double>(cell) };
    cout << "static_cast<double>(cell) = " << d1 << endl;

    // Insertion/extraction: nested calls compile because each returns the stream
    istringstream input { "2.5 3.5" };
    SpreadsheetCell a, b;
    input >> a >> b;
    cout << "Read from string stream: " << a << " " << b << endl;

    // operator[]: lvalue write and const read-only access
    IntArray arr;
    for (size_t i { 0 }; i < 6; i += 2) arr[i] = 100;
    const IntArray& readOnly { arr };
    cout << "arr[0]=" << arr[0] << " arr[2]=" << readOnly[2]
         << " arr[3]=" << readOnly[3] << endl;

    // Functor
    Squarer square;
    cout << "square(7) = " << square(7) << endl;
    return 0;
}
