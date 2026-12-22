// basics/customer1.cpp -- Chapter 3, Section 3.1: a generated move steals
// both members (name and values are typically left empty in the source).
#include "ch3_customer.hpp"
#include <iostream>
#include <utility>  // std::move
#include <vector>

int main()
{
    Customer c{"Wolfgang Amadeus Mozart"};   // long name: avoid SSO
    for (int val : {0, 8, 15}) c.addValue(val);
    std::cout << "c: " << c << '\n';

    std::vector<Customer> customers;
    customers.push_back(c);                 // copy into the vector
    customers.push_back(std::move(c));      // move into the vector
    std::cout << "c (moved-from): " << c << '\n';

    std::cout << "customers:\n";
    for (const Customer& cust : customers) std::cout << cust << '\n';
}
