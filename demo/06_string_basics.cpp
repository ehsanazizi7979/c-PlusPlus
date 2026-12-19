// Chapter 2, "The C++ std::string Class" (p. 92-95) — concatenation, comparison,
// memory handling, C-style compatibility, and operations on strings.
// Live-demo adaptation: println -> cout (GCC 12 has no <print>/<format> yet).
#include <iostream>
#include <string>
#include <vector>
#include <compare>

int main()
{
    using namespace std;

    // Concatenating Strings
    string a { "12" };
    string b { "34" };
    string c { a + b };    // c is "1234"
    cout << "concatenation: " << c << endl;

    // Comparing Strings
    string hello { "Hello" };
    string world { "World" };
    cout << "'" << hello << "' < '" << world << "' = " << (hello < world) << endl;
    cout << "'" << hello << "' > '" << world << "' = " << (hello > world) << endl;
    auto result { hello <=> world };
    cout << "three-way: Hello <=> World is "
         << (is_lt(result) ? "less" : is_gt(result) ? "greater" : "equivalent") << endl;

    // Memory Handling: strings resize automatically, no memory overruns
    string myString { "hello" };
    myString += ", there";
    string myOtherString { myString };
    if (myString == myOtherString) {
        myOtherString[0] = 'H';
    }
    cout << myString << endl;
    cout << myOtherString << endl;

    // Compatibility with C-Style Strings
    const char* cStyle { myString.c_str() };
    cout << "c_str(): " << cStyle << endl;

    // Operations on Strings (substr, find, replace, starts_with, ends_with)
    string strHello { "Hello!!" };
    string strWorld { "The World..." };
    auto position { strHello.find("!!") };
    if (position != string::npos) {
        strHello.replace(position, 2, strWorld.substr(strWorld.find("World"), 5));
    }
    cout << strHello << endl;                                   // HelloWorld
    cout << "substr(6, 5): " << strHello.substr(6, 5) << endl; // orld
    cout << "starts_with 'Hello': " << strHello.starts_with("Hello") << endl;
    cout << "ends_with 'World': " << strHello.ends_with("World") << endl;

    // std::string Literals: the 's' suffix (p. 95-96)
    auto string1 { "Hello World" };    // string1 is a const char*.
    auto& string2 { "Hello World" };   // string2 is a const char[12].
    auto string3 { "Hello World"s };   // string3 is an std::string.
    cout << "deduced sizes: C string " << char_traits<char>::length(string1)
         << " chars, array sizeof " << sizeof(string2)
         << ", std::string " << string3.size() << " chars" << endl;

    // CTAD with std::vector and Strings (p. 96): the 's' suffix matters!
    // vector names { "John", "Sam", "Joe" };  would deduce vector<const char*>
    vector names { "John"s, "Sam"s, "Joe"s };   // vector<string>
    cout << "vector<string> with " << names.size() << " names: " << names[0]
         << ", " << names[1] << ", " << names[2] << endl;

    // Raw String Literals (p. 90-91)
    cout << R"(Raw literal keeps quotes " and backslash-t \t as-is.)" << endl;
    cout << R"-(Even an embedded )" sequence works)-" << endl;
    return 0;
}
