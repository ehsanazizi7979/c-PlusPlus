// basics/motiv11.cpp -- Book Chapter 1, Section 1.1.2 (C++11, with move semantics)
// The ONLY change vs. motiv03.cpp is std::move(s) on the last push_back().
// Temporary s+s and the returned vector are moved automatically.
#include <iostream>
#include <string>
#include <utility>   // std::move
#include <vector>

std::vector<std::string> createAndInsert()
{
    std::vector<std::string> coll;      // create vector of strings
    coll.reserve(3);                    // reserve memory for 3 elements
    std::string s = "data";             // create string object
    coll.push_back(s);                  // insert string object (copy: s still needed)
    coll.push_back(s + s);              // insert temporary string (moved automatically)
    coll.push_back(std::move(s));       // insert string (we no longer need s)
    return coll;                        // return vector of strings
}

int main()
{
    std::vector<std::string> v;         // create empty vector of strings
    v = createAndInsert();              // assign returned vector of strings (move assignment)
    for (const auto& e : v) std::cout << '[' << e << "] ";
    std::cout << '\n';
}
