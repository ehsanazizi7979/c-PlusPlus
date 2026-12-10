// Item 38 - Model "has-a" or "is-implemented-in-terms-of" through composition.
#include <algorithm>
#include <iostream>
#include <list>
#include <string>

struct Address { std::string city; };
struct PhoneNumber { std::string digits; };
class Person {                                  // application domain: has-a
public:
    Person(std::string n, Address a, PhoneNumber v)
        : name(std::move(n)), address(std::move(a)), voiceNumber(std::move(v)) {}
    std::string describe() const {
        return name + " of " + address.city + " (" + voiceNumber.digits + ")";
    }
private:
    std::string name;
    Address address;
    PhoneNumber voiceNumber;
};

template<class T>                               // WRONG: Set is NOT a list
class SetBad : public std::list<T> { };

template<class T>                               // RIGHT: implemented in terms of
class Set {
public:
    bool member(const T& item) const {
        return std::find(rep.begin(), rep.end(), item) != rep.end();
    }
    void insert(const T& item) { if (!member(item)) rep.push_back(item); }
    void remove(const T& item) {
        auto it = std::find(rep.begin(), rep.end(), item);
        if (it != rep.end()) rep.erase(it);
    }
    std::size_t size() const { return rep.size(); }
private:
    std::list<T> rep;                           // implementation domain
};

int main() {
    Person p("Meyers", Address{"Pittsburgh"}, PhoneNumber{"555-0100"});
    std::cout << "has-a      : " << p.describe() << "\n";

    SetBad<int> bad;
    bad.push_back(3051); bad.push_back(3051);   // list ops leak: duplicates enter!
    std::cout << "public inheritance from list: size after dup insert = "
              << bad.size() << "  (a Set can never hold duplicates)\n";

    Set<int> good;
    good.insert(3051); good.insert(3051); good.insert(7);
    std::cout << "composition (is-implemented-in-terms-of): size = " << good.size()
              << ", member(7)=" << good.member(7) << ", member(8)=" << good.member(8) << "\n";
    good.remove(7);
    std::cout << "after remove(7): size = " << good.size() << "\n";
    std::cout << "application domain => has-a; implementation domain =>\n"
                 "is-implemented-in-terms-of; both are composition, never is-a.\n";
}
