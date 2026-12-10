// Item 20 - Prefer pass-by-reference-to-const to pass-by-value.
#include <iostream>
#include <string>

struct CtorLog { static int ctors, dtors; };
int CtorLog::ctors = 0; int CtorLog::dtors = 0;

struct LogString {                     // stands in for std::string, but counts copies
    std::string s;
    LogString() { ++CtorLog::ctors; }
    LogString(const LogString& o) : s(o.s) { ++CtorLog::ctors; }
    ~LogString() { ++CtorLog::dtors; }
};

class Person {
public:
    Person() { ++CtorLog::ctors; }
    Person(const Person&) { ++CtorLog::ctors; }
    virtual ~Person() { ++CtorLog::dtors; }
    LogString name, address;
};
class Student : public Person {
public:
    Student() { ++CtorLog::ctors; }
    Student(const Student&) { ++CtorLog::ctors; }
    ~Student() override { ++CtorLog::dtors; }
    LogString schoolName, schoolAddress;
};

bool validateStudentByValue(Student s) { (void)s; return true; }
bool validateStudentByRef(const Student& s) { (void)s; return true; }

class Window {
public:
    virtual ~Window() = default;
    virtual void display() const { std::cout << "    Window::display (sliced!)\n"; }
};
class WindowWithScrollBars : public Window {
public:
    void display() const override { std::cout << "    WindowWithScrollBars::display\n"; }
};
void printNameAndDisplaySliced(Window w) { w.display(); }   // parameter may be sliced
void printNameAndDisplay(const Window& w) { w.display(); }  // parameter won't be sliced

int main() {
    Student plato;
    CtorLog::ctors = CtorLog::dtors = 0;
    validateStudentByValue(plato);
    std::cout << "pass-by-value          : " << CtorLog::ctors << " ctors + "
              << CtorLog::dtors << " dtors (Student+Person+4 strings, twice)\n";
    CtorLog::ctors = CtorLog::dtors = 0;
    validateStudentByRef(plato);
    std::cout << "pass-by-reference-to-const: " << CtorLog::ctors << " ctors + "
              << CtorLog::dtors << " dtors\n";

    WindowWithScrollBars wwsb;
    std::cout << "by value (slicing):";   printNameAndDisplaySliced(wwsb);
    std::cout << "by ref   (virtual):";   printNameAndDisplay(wwsb);
    std::cout << "exceptions to the rule: built-in types, STL iterators and\n"
                 "function objects are designed to be passed by value.\n";
}
