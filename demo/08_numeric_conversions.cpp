// Chapter 2, "Numeric Conversions" (p. 96-100) — high-level (to_string/stoi) and
// low-level (<charconv> to_chars/from_chars with perfect round-tripping).
// Live-demo adaptation: println -> cout.
#include <charconv>
#include <iostream>
#include <string>

int main()
{
    using namespace std;

    // High-Level: to_string()
    long double d { 3.14L };
    string s { to_string(d) };
    cout << "to_string(3.14L) = " << s << endl;

    // High-Level: stoi() with pos — parses "   123USD"
    const string toParse { "   123USD" };
    size_t index { 0 };
    int value { stoi(toParse, &index) };
    cout << "Parsed value: " << value << endl;
    cout << "First non-parsed character: '" << toParse[index] << "'" << endl;

    // Low-Level: to_chars() / from_chars() — no allocations, locale-independent
    const size_t BufferSize { 50 };
    double value1 { 0.314 };
    string out(BufferSize, ' '); // A string of BufferSize space characters.
    auto [ptr1, error1] { to_chars(out.data(), out.data() + out.size(), value1) };
    if (error1 == errc{}) {
        out.resize(ptr1 - out.data());
        cout << "to_chars: '" << out << "'" << endl;
    }
    double value2;
    auto [ptr2, error2] { from_chars(out.data(), out.data() + out.size(), value2) };
    if (error2 == errc{}) {
        if (value1 == value2) {
            cout << "Perfect roundtrip" << endl;
        } else {
            cout << "Roundtrip error!" << endl;
        }
    }

    // Integer with base 16, plus structured bindings
    string hex(BufferSize, ' ');
    auto [hptr, herr] { to_chars(hex.data(), hex.data() + hex.size(), 12345, 16) };
    if (herr == errc{}) {
        hex.resize(hptr - hex.data());
        cout << "12345 in hex: " << hex << endl;
    }
    return 0;
}
