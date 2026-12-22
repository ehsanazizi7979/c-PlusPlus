// basics/customerimpl.cpp -- Chapter 3, Section 3.2.5: inserting 12
// temporaries and sorting them. Watch COPY vs MOVE vs MOVEASSIGN.
#include "ch3_customerimpl.hpp"
#include <algorithm>
#include <iostream>
#include <string>
#include <vector>

int main()
{
    std::vector<Customer> coll;
    for (int i = 0; i < 12; ++i) {
        coll.push_back(Customer{"TestCustomer " + std::to_string(i - 5)});
    }
    std::cout << "---- sort():\n";
    std::sort(coll.begin(), coll.end(),
              [](const Customer& c1, const Customer& c2) { return c1.getName() < c2.getName(); });
}
