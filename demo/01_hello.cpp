// 01_helloworld.cpp — Chapter 1, "The Obligatory Hello, World Program"
// Live-demo adaptation for pre-C++23 compilers: the book uses
//   import std;  std::println("Hello, World!");
// as shown in the summary; here we use headers + std::cout, exactly the
// fallback the book describes in the "I/O Streams" section (p. 7-8).
#include <iostream>

int main()
{
    std::cout << "Hello, World!" << std::endl;
    return 0;
}
