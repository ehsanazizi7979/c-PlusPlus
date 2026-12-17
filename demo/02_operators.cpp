// Chapter 1, "Operators" (p. 20) — the book's "figure out the output" program,
// plus the two equivalent expressions that both end up with i == 51.
// Live-demo adaptation: std::println -> std::cout (see "I/O Streams", p. 7-8).
#include <iostream>

int main()
{
    int someInteger { 256 };
    short someShort;
    long someLong;
    float someFloat;
    double someDouble;
    someInteger++;
    someInteger *= 2;
    // Conversion from larger integer type to smaller integer type
    // can cause a warning or error, hence static_cast() is required.
    someShort = static_cast<short>(someInteger);
    someLong = someShort * 10000;
    someFloat = someLong + 0.785f;
    // To make sure the division is performed with double precision,
    // someFloat is explicitly converted to double first.
    someDouble = static_cast<double>(someFloat) / 100000;
    std::cout << someDouble << std::endl;

    int i1 { 34 + 8 * 2 + 21 / 7 % 2 };
    int i2 { 34 + (8 * 2) + ((21 / 7) % 2) };
    std::cout << "i without parentheses = " << i1 << std::endl;
    std::cout << "i with parentheses    = " << i2 << std::endl;
    return 0;
}
