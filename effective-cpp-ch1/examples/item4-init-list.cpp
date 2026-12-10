// Item 4 - member initialization list vs assignment inside the ctor body.
#include <iostream>
#include <string>

struct Name {
    std::string s;
    Name() { std::cout << "    Name() default ctor\n"; }
    explicit Name(const std::string& v) : s(v) { std::cout << "    Name(string) ctor\n"; }
    Name& operator=(const Name& o) { s = o.s; std::cout << "    Name::operator=\n"; return *this; }
};

class WithAssignment {
public:
    WithAssignment(const std::string& n) {
        std::cout << "  -> entering ctor body\n";
        name = Name(n);        // default-construct, then overwrite: wasteful
    }
private:
    Name name;
};

class WithInitList {
public:
    WithInitList(const std::string& n) : name(n) {
        std::cout << "  -> entering ctor body\n";
    }                              // one construction, no wasted default
private:
    Name name;
};

int main() {
    std::cout << "Assignment inside the body:\n";
    WithAssignment a("Meyers");
    std::cout << "Member initialization list:\n";
    WithInitList b("Meyers");
    std::cout << "Both end equal; the init list skipped the wasted default ctor.\n";
}
