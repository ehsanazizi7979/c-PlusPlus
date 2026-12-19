// Demo 21: Handling Errors (Chapter 14)
// The chapter's exception toolbox made runnable: a custom FileError hierarchy
// with what(), catching by reference-to-const, catch-clause ordering, nested
// exceptions with throw_with_nested/rethrow_if_nested, rethrow with bare
// throw (no slicing), and source_location embedded in a custom exception.
#include <exception>
#include <fstream>
#include <iostream>
#include <source_location>
#include <stdexcept>
#include <string>
#include <utility>
using namespace std;

// --- Custom exception hierarchy deriving from std::exception ---
class FileError : public exception
{
public:
    explicit FileError(string filename) : m_filename { move(filename) } {}
    const char* what() const noexcept override { return m_message.c_str(); }
    const string& getFilename() const noexcept { return m_filename; }
protected:
    void setMessage(string message) { m_message = move(message); }
private:
    string m_filename;
    string m_message;
};

class FileOpenError : public FileError
{
public:
    explicit FileOpenError(string filename) : FileError { move(filename) }
    {
        setMessage("Unable to open " + getFilename() + ".");
    }
};

// --- Exception with embedded source location ---
class MyException : public exception
{
public:
    explicit MyException(string message,
        source_location location = source_location::current())
        : m_message { move(message) }, m_location { move(location) } {}
    const char* what() const noexcept override { return m_message.c_str(); }
    const source_location& where() const noexcept { return m_location; }
private:
    string m_message;
    source_location m_location;
};

void openConfigFile(const string& filename)
{
    ifstream inputStream { filename };
    if (inputStream.fail()) {
        throw FileOpenError { filename };
    }
    cout << "Opened " << filename << " successfully." << endl;
}

void g() { throw invalid_argument { "Some exception" }; }

void f()
{
    try {
        g();
    } catch (const invalid_argument& e) {
        cout << "caught in f(): " << e.what() << endl;
        throw;  // rethrow without copying -- no slicing
    }
}

void doSomething()
{
    try {
        throw runtime_error { "A runtime_error exception" };
    } catch (const runtime_error& e) {
        cout << "doSomething() caught a runtime_error" << endl;
        cout << "doSomething() throwing MyException" << endl;
        throw_with_nested(MyException { "MyException with nested runtime_error" });
    }
}

int main()
{
    // 1. Custom hierarchy: catch polymorphically as reference-to-const
    try {
        openConfigFile("missing_settings.cfg");
    } catch (const FileError& e) {
        cout << "Caught FileError: " << e.what() << endl;
    }

    // 2. Catch ordering: most restrictive first
    try {
        throw invalid_argument { "bad argument" };
    } catch (const invalid_argument& e) {
        cout << "First handler (invalid_argument): " << e.what() << endl;
    } catch (const exception& e) {
        cout << "Second handler (exception): " << e.what() << endl;
    }

    // 3. Rethrow with bare throw
    try {
        f();
    } catch (const invalid_argument& e) {
        cout << "caught in main(): " << e.what() << endl;
    }

    // 4. Nested exceptions
    try {
        doSomething();
    } catch (const MyException& e) {
        cout << "main() caught MyException: " << e.what() << endl;
        try {
            rethrow_if_nested(e);
        } catch (const runtime_error& nested) {
            cout << "  Nested exception: " << nested.what() << endl;
        }
    }

    // 5. Source location embedded in a custom exception
    try {
        throw MyException { "Throwing MyException." };
    } catch (const MyException& e) {
        const auto& location { e.where() };
        cout << "Caught: '" << e.what() << "' at line " << location.line()
             << " in " << location.function_name() << endl;
    }
    return 0;
}
