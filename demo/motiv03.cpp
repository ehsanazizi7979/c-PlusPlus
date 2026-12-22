// basics/motiv03.cpp -- Book Chapter 1, Section 1.1.1 (C++03 style, no std::move)
// Printed result is the same either way; the *cost* is the difference.
// Josuttis, "C++ Move Semantics - The Complete Guide", Ch. 1.
#include <iostream>
#include <string>
#include <vector>

std::vector<std::string> createAndInsert()
{
    std::vector<std::string> coll;      // create vector of strings
    coll.reserve(3);                    // reserve memory for 3 elements
    std::string s = "data";             // create string object
    coll.push_back(s);                  // insert string object
    coll.push_back(s + s);              // insert temporary string
    coll.push_back(s);                  // insert string
    return coll;                        // return vector of strings
}

int main()
{
    std::vector<std::string> v;         // create empty vector of strings
    v = createAndInsert();              // assign returned vector of strings
    for (const auto& e : v) std::cout << '[' << e << "] ";
    std::cout << '\n';
}
