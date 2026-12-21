// Ch.12 - stream classes, error-status bits, formatting (pp. 568-580)
#include <iostream>
#include <sstream>          // string streams: streams over memory (p. 620)
#include <iomanip>          // setw, setprecision manipulators
using namespace std;

int main() {
    // istream over a string - same operators as cin, no keyboard needed
    istringstream iss("42 3.5 oops");
    int n = 0; double d = 0;
    iss >> n >> d;
    cout << "read " << n << " and " << d
         << "  good=" << iss.good() << endl;

    string word;
    iss >> word;                        // consumes the last token
    cout << "read \"" << word << "\"  eof=" << iss.eof() << endl;

    iss >> n;                           // nothing left: extraction FAILS (p. 577)
    cout << "read past the end: fail=" << iss.fail()
         << " eof=" << iss.eof() << "  (stream is now refused until clear())" << endl;

    // formatting works on ANY ostream - cout, files, string streams (p. 568)
    ostringstream oss;
    oss << fixed << showpoint << setprecision(2) << 3.14159;
    cout << "money form: " << oss.str() << endl;

    cout << "width demo: [" << setw(8) << 42 << "]["
         << setw(8) << "hi" << "]" << endl;    // setw applies to NEXT value only
    return 0;
}
