// Chapter 2, "Format Specifiers" (p. 108-113) — width, [fill]align, sign, #, type,
// precision, 0, and ranges, matching the book's example outputs.
//
// The book formats these with C++20/23 std::format()/println() (see the code
// listings embedded in the summary above). This sandbox runs GCC 12, which has
// no <format>/<print> headers yet, so this live demo reproduces the same output
// shapes using the pre-C++20 fallback the book mentions: iostreams + <iomanip>
// (plus tiny helpers for the few things streams cannot do: center align, the
// space sign flag, and binary output).
#include <iomanip>
#include <iostream>
#include <string>
#include <vector>

using namespace std;

// Mimics "{:<+5}" / "{:< 5}" — sign flag + left alignment.
string signedField(int value, bool spaceForPositive, int width)
{
    string s { to_string(value) };
    if (value > 0) s = (spaceForPositive ? " " : "+") + s;
    while ((int)s.size() < width) s += ' ';
    return s;
}

// Mimics "{:_^7}" — center alignment with a fill character.
string centered(int value, char fill, int width)
{
    string s { to_string(value) };
    int pad { width - (int)s.size() };
    return string(pad / 2, fill) + s + string(pad - pad / 2, fill);
}

string toBinary(int value)
{
    string s;
    while (value) { s = char('0' + value % 2) + s; value /= 2; }
    return s.empty() ? "0" : s;
}

int main()
{
    int i { 42 };

    // width  (book: "|{:5}|" -> |   42| ; dynamic: "|{:{}}|" with 7)
    cout << "width:" << endl;
    cout << "|" << setw(5) << i << "|" << endl;
    cout << "|" << setw(7) << i << "|" << endl;

    // [fill]align  (book: "|{:<7}|" -> |42     | ; "|{:_>7}|" -> |_____42| ;
    //               "|{:_^7}|" -> |__42___|)
    cout << "[fill]align:" << endl;
    cout << "|" << left << setw(7) << i << "|" << endl;
    cout << "|" << right << setfill('_') << setw(7) << i << "|" << endl;
    cout << "|" << centered(i, '_', 7) << "|" << endl;

    // separator trick (book: "|{:=>16}|" with "" -> |================|)
    cout << "|" << setfill('=') << setw(16) << "" << "|" << endl;

    // sign  (book: "{:<+5}" -> |+42  | ; "{:< 5}" -> | 42  | ; -i -> |-42  |)
    cout << "sign:" << endl;
    cout << "|" << signedField(i, false, 5) << "|" << endl;
    cout << "|" << signedField(i, true, 5) << "|" << endl;
    cout << "|" << signedField(-i, true, 5) << "|" << endl;

    // type + # alternate form  (book: "{:10d}" -> |        42| ;
    // "{:10b}" -> |    101010| ; "{:#10b}" -> |  0b101010| ;
    // "{:10X}" -> |        2A| ; "{:#10X}" -> |      0X2A|)
    cout << "type/#:" << endl;
    cout << "|" << dec << right << setfill(' ') << setw(10) << i << "|" << endl;
    cout << "|" << setw(10) << toBinary(i) << "|" << endl;
    cout << "|" << setw(10) << ("0b" + toBinary(i)) << "|" << endl;
    cout << "|" << hex << uppercase << noshowbase << setw(10) << i << "|" << endl;
    cout << "|" << showbase << setw(10) << i << "|" << endl;
    cout << dec << nouppercase << noshowbase;

    // precision  (book: "{:12g}" -> |     1.36587| ; "{:12.2}" -> |        1.4| ;
    // "{:12e}" -> |1.365870e+00|)
    cout << "precision:" << endl;
    double d { 3.1415 / 2.3 };
    cout << "|" << defaultfloat << setprecision(6) << setw(12) << d << "|" << endl;
    cout << "|" << defaultfloat << setprecision(2) << setw(12) << d << "|" << endl;
    cout << "|" << scientific << setprecision(6) << setw(12) << d << "|" << endl;

    // 0 zero-padding  (book: "{:06d}" -> |000042| ; "{:+06d}" -> |+00042| ;
    // "{:06X}" -> |00002A| ; "{:#06X}" -> |0X002A|)
    cout << "zero-pad:" << endl;
    cout << "|" << defaultfloat << setfill('0') << right << setw(6) << dec << i << "|" << endl;
    cout << "|" << internal << showpos << setw(6) << i << "|" << endl;
    cout << "|" << noshowpos << right << hex << uppercase << noshowbase << setw(6) << i << "|" << endl;
    cout << "|" << internal << showbase << setw(6) << i << "|" << endl;
    cout << dec << nouppercase << noshowbase << setfill(' ') << right;

    // Booleans  (book: "{:s}" -> true/false)
    cout << "bools: " << boolalpha << true << " / " << false << endl;

    // Ranges  (book: println("{}", values) -> [11, 22, 33] ; "{:n}" -> 11, 22, 33)
    cout << "ranges:" << endl;
    vector values { 11, 22, 33 };
    cout << "[";
    for (size_t n = 0; n < values.size(); ++n)
        cout << values[n] << (n + 1 < values.size() ? ", " : "");
    cout << "]" << endl;
    for (size_t n = 0; n < values.size(); ++n)
        cout << values[n] << (n + 1 < values.size() ? ", " : "\n");
    return 0;
}
