// Demo 20: Demystifying C++ I/O (Chapter 13)
// The chapter's stream toolbox made runnable: output manipulators, string
// streams (ostringstream building, istringstream parsing), file streams with
// open modes, and random access with seekp/seekg/tellp -- the book's
// "54321 -> 54021" test rewritten with iostreams (g++ 12 has no <print>).
#include <fstream>
#include <iomanip>
#include <iostream>
#include <sstream>
#include <string>
using namespace std;

int main()
{
    // Output manipulators
    bool myBool { true };
    int i { 123 };
    cout << "default bool: " << myBool << ", boolalpha: " << boolalpha << myBool << endl;
    cout << "setw(6): '" << setw(6) << i << "', setfill('0'): '"
         << setfill('0') << setw(6) << i << "'" << endl;
    cout << setfill(' ') << "precision(4): " << setprecision(4) << 1.23456789 << endl;

    // ostringstream: build quoted, comma-separated tokens
    ostringstream outStream;
    outStream << '"' << "Raspberry" << "\", " << '"' << "Muffin" << '"';
    cout << "ostringstream: The end result is: " << outStream.str() << endl;

    // istringstream: parse a "flattened" muffin with the quoted manipulator
    istringstream inStream { R"("Chocolate Chip" 12 true)" };
    string description; int size; bool hasChips { false };
    inStream >> quoted(description) >> size >> boolalpha >> hasChips;
    cout << "istringstream: " << description << ", size " << size
         << ", chips: " << boolalpha << hasChips << endl;

    // File stream with seek: write 54321, patch position 2, read back 54021
    ofstream fout { "demo_test.out", ios_base::trunc };
    if (!fout) { cerr << "Error opening demo_test.out for writing." << endl; return 1; }
    fout << "54321";
    streampos curPos { fout.tellp() };
    cout << "after writing 54321, tellp() == 5: " << boolalpha << (curPos == 5) << endl;
    fout.seekp(2, ios_base::beg);
    fout << 0;
    fout.close();

    ifstream fin { "demo_test.out" };
    if (!fin) { cerr << "Error opening demo_test.out for reading." << endl; return 1; }
    int testVal;
    fin >> testVal;
    cout << "read back after patching position 2: " << testVal
         << " (expected 54021)" << endl;
    remove("demo_test.out");
    return 0;
}
