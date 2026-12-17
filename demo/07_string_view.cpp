// Chapter 2, "The std::string_view Class" (p. 100-102) — the extractExtension()
// example: no copies of arguments, string_view from raw buffers, explicit
// string_view -> string conversion. Live-demo adaptation: println -> cout.
#include <iostream>
#include <string>
#include <string_view>

using namespace std;

string extractExtension(string_view filename)
{
    // Return a copy of the extension.
    return string { filename.substr(filename.rfind('.')) };
}

int main()
{
    // Works with std::string, C strings, and raw buffers — zero copies.
    string filename { R"(c:\temp\my file.ext)" };
    cout << "C++ string: " << extractExtension(filename) << endl;

    const char* cString { R"(c:\temp\my file.ext)" };
    cout << "C string:  " << extractExtension(cString) << endl;

    const char* raw { "archive.tar.gz" };
    size_t length { 14 };
    cout << "Raw buffer: " << extractExtension({ raw, length }) << endl;
    cout << "Raw explicit: " << extractExtension(string_view { raw, length }) << endl;

    // string_view -> string is always explicit (it copies).
    string_view sv { " world" };
    string str { "Hello" };
    string result1 { str + string { sv } };          // explicit conversion
    string result2 { str };
    result2.append(sv.data(), sv.size());            // or append()
    cout << result1 << " / " << result2 << endl;

    // std::string_view Literals
    auto svLiteral { "My string_view"sv };
    cout << "sv literal: " << svLiteral << " (length " << svLiteral.size() << ")" << endl;
    return 0;
}
