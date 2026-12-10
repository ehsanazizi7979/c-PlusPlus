// Item 31 - Minimize compilation dependencies between files.
#include <iostream>
#include <memory>
#include <string>

// --- Handle class (pimpl): the interface header needs only declarations
class PersonImpl;                    // forward declaration is enough for clients
class Person {
public:
    Person(const std::string& name, const std::string& birthday);
    ~Person();
    std::string name() const;
    std::string birthDate() const;
private:
    std::shared_ptr<PersonImpl> pImpl;   // the only data clients ever see
};

class PersonImpl {                   // definitions live away from the header
public:
    PersonImpl(const std::string& n, const std::string& b)
        : theName(n), theBirthDate(b) {}
    std::string name() const { return theName; }
    std::string birthDate() const { return theBirthDate; }
private:
    std::string theName, theBirthDate;   // change freely: clients never recompile
};
Person::Person(const std::string& n, const std::string& b)
    : pImpl(std::make_shared<PersonImpl>(n, b)) {}
Person::~Person() = default;
std::string Person::name() const { return pImpl->name(); }          // forwarding
std::string Person::birthDate() const { return pImpl->birthDate(); }

// --- Interface class: pure virtuals + a factory ("virtual constructor")
class IPerson {
public:
    virtual ~IPerson() = default;
    virtual std::string name() const = 0;
    static std::shared_ptr<IPerson> create(const std::string& n);
};
class RealPerson : public IPerson {
public:
    explicit RealPerson(std::string n) : theName(std::move(n)) {}
    std::string name() const override { return theName; }
private:
    std::string theName;
};
std::shared_ptr<IPerson> IPerson::create(const std::string& n) {
    return std::make_shared<RealPerson>(n);
}

int main() {
    Person p("Meyers", "1995-01-01");
    std::cout << "handle : " << p.name() << " b. " << p.birthDate()
              << " | sizeof(Person)=" << sizeof(Person) << " (one pointer)\n";
    std::shared_ptr<IPerson> ip = IPerson::create("Meyers");
    std::cout << "iface  : " << ip->name()
              << " | sizeof(RealPerson)=" << sizeof(RealPerson) << " (vptr + data)\n";
    std::cout << "cost per access: one indirection (handle) or one virtual call\n"
                 "(interface); benefit: impl changes never recompile clients.\n";
}
