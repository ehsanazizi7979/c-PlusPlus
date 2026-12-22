// basics/customerimpl.hpp -- Chapter 3, Section 3.2: all special copy/move
// member functions implemented by hand (with logging), exactly as in the
// book -- note the intentionally MISSING noexcept on the move operations
// (see Section 3.2.5: that is why vector reallocation copies, not moves).
#include <cassert>
#include <iostream>
#include <string>
#include <utility>  // std::move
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
    // copy constructor (copy all members):
    Customer(const Customer& cust) : name{cust.name}, values{cust.values}
    {
        std::cout << "COPY " << cust.name << '\n';   // cust.name still there
    }
    // move constructor (move all members):  // noexcept declaration missing
    Customer(Customer&& cust)
        : name{std::move(cust.name)}, values{std::move(cust.values)}
    {
        std::cout << "MOVE " << name << '\n';        // must use name, not cust.name
    }
    // copy assignment (assign all members):
    Customer& operator=(const Customer& cust)
    {
        std::cout << "COPYASSIGN " << cust.name << '\n';
        name = cust.name;
        values = cust.values;
        return *this;
    }
    // move assignment (move all members):  // noexcept declaration missing
    Customer& operator=(Customer&& cust)     // noexcept declaration missing
    {
        std::cout << "MOVEASSIGN " << cust.name << '\n';
        name = std::move(cust.name);
        values = std::move(cust.values);
        return *this;
    }
};
