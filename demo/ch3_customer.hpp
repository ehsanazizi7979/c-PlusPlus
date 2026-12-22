// basics/customer.hpp -- Chapter 3, Section 3.1 (ordinary class, no special
// member functions declared: copy and move operations are generated).
#include <cassert>
#include <iostream>
#include <string>
#include <vector>

class Customer {
private:
    std::string name;                 // name of the customer
    std::vector<int> values;          // some values of the customer
public:
    Customer(const std::string& n) : name{n} { assert(!name.empty()); }
    std::string getName() const { return name; }
    void addValue(int val) { values.push_back(val); }
    friend std::ostream& operator<<(std::ostream& strm, const Customer& cust)
    {
        strm << '[' << cust.name << ": ";
        for (int val : cust.values) strm << val << ' ';
        strm << ']';
        return strm;
    }
    // NOTE: no copy/move constructor, assignment operator or destructor
    // declared here -- the compiler generates all of them (Section 3.1.1).
};
