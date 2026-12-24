// Live demo for Chapter 3 ("Move Semantics in Classes")
// of Nicolai M. Josuttis, "C++ Move Semantics - The Complete Guide".
// Compile with: g++ -std=c++17 -O0 demo_ch3.cpp -o demo_ch3

#include <algorithm>
#include <cassert>
#include <iostream>
#include <string>
#include <type_traits>
#include <utility>
#include <vector>

// ---------------------------------------------------------------------
// 3.2: Customer with instrumented copy/move special member functions
//      (mirrors basics/customerimpl.hpp from the book)
// ---------------------------------------------------------------------
class Customer {
private:
    std::string name;
    std::vector<int> values;
public:
    static int copies, moves, copyAssigns, moveAssigns;

    Customer(const std::string& n) : name{n} { assert(!name.empty()); }

    std::string getName() const { return name; }
    void addValue(int val) { values.push_back(val); }

    // copy constructor
    Customer(const Customer& c) : name{c.name}, values{c.values} {
        ++copies;
        std::cout << "    COPY " << c.name << "\n";
    }
    // move constructor (without noexcept, as in the book's example)
    Customer(Customer&& c)
        : name{std::move(c.name)}, values{std::move(c.values)} {
        ++moves;
        std::cout << "    MOVE " << name << "\n";
    }
    // copy assignment
    Customer& operator=(const Customer& c) {
        ++copyAssigns;
        std::cout << "    COPYASSIGN " << c.name << "\n";
        name = c.name; values = c.values;
        return *this;
    }
    // move assignment
    Customer& operator=(Customer&& c) {
        ++moveAssigns;
        std::cout << "    MOVEASSIGN " << c.name << "\n";
        name = std::move(c.name); values = std::move(c.values);
        return *this;
    }
};
int Customer::copies = 0;
int Customer::moves = 0;
int Customer::copyAssigns = 0;
int Customer::moveAssigns = 0;

// Same class, but with a noexcept move constructor (see book p. 47)
class CustomerNoexcept {
private:
    std::string name;
    std::vector<int> values;
public:
    static int copies, moves;
    CustomerNoexcept(const std::string& n) : name{n} {}
    std::string getName() const { return name; }
    CustomerNoexcept(const CustomerNoexcept& c) : name{c.name}, values{c.values} { ++copies; }
    CustomerNoexcept(CustomerNoexcept&& c) noexcept
        : name{std::move(c.name)}, values{std::move(c.values)} { ++moves; }
    CustomerNoexcept& operator=(const CustomerNoexcept&) = default;
    CustomerNoexcept& operator=(CustomerNoexcept&&) noexcept = default;
};
int CustomerNoexcept::copies = 0;
int CustomerNoexcept::moves = 0;

// ---------------------------------------------------------------------
// 3.1: ordinary class — compiler generates move operations automatically
// ---------------------------------------------------------------------
class CustomerAuto {
    std::string name;
    std::vector<int> values;
public:
    CustomerAuto(const std::string& n) : name{n} {}
    const std::string& getName() const { return name; }
};

// 3.1.1: user-declared destructor (even = default) disables generated moves
class CustomerWithDtor {
    std::string name;
    std::vector<int> values;
public:
    CustomerWithDtor(const std::string& n) : name{n} {}
    ~CustomerWithDtor() = default;   // disables automatic move operations
    const std::string& getName() const { return name; }
};

// 3.3.4: user-declared move operations make the type move-only
class MoveOnly {
    std::string name;
public:
    MoveOnly(const std::string& n) : name{n} {}
    MoveOnly(const MoveOnly&) = delete;
    MoveOnly& operator=(const MoveOnly&) = delete;
    MoveOnly(MoveOnly&&) = default;
    MoveOnly& operator=(MoveOnly&&) = default;
    const std::string& value() const { return name; }
};

// 3.3.7: generated move ctor decides member by member
class NoMoveString {                 // copy-only member
    std::string s;
public:
    NoMoveString(const std::string& v) : s{v} {}
    NoMoveString(const NoMoveString&) = default;
    NoMoveString& operator=(const NoMoveString&) = default;
    NoMoveString(NoMoveString&&) = delete;
    NoMoveString& operator=(NoMoveString&&) = delete;
    const std::string& value() const { return s; }
};
class Invoice {
    std::string id;
    NoMoveString cust;
public:
    Invoice(const std::string& i, const std::string& c) : id{i}, cust{c} {}
    const std::string& invoiceId() const { return id; }
    const std::string& customer() const { return cust.value(); }
};

// 3.2.2: move semantics is NOT passed through
static void insertTwice(std::vector<std::string>& coll, std::string&& str)
{
    coll.push_back(str);              // copy: str still holds its value
    coll.push_back(std::move(str));   // move: now we no longer need str
}

template <typename T>
static void showTraits(const char* label)
{
    std::cout << "  " << label
              << ": copy_constructible=" << std::is_copy_constructible<T>::value
              << ", move_constructible=" << std::is_move_constructible<T>::value
              << "\n";
}

int main()
{
    std::cout << "=== Chapter 3 live demo: move semantics in classes ===\n\n";

    // 3.1 Ordinary classes
    std::cout << "[3.1] Ordinary class: automatic move support (type traits)\n";
    showTraits<CustomerAuto>("CustomerAuto");
    showTraits<CustomerWithDtor>("CustomerWithDtor (~Customer() = default)");
    std::cout << "    (CustomerWithDtor is move_constructible only via the COPY fallback!)\n";
    showTraits<MoveOnly>("MoveOnly (move = default, copy = delete)");

    // 3.1 + 3.3.6: copy vs. fallback copy when destructor is user-declared
    std::cout << "\n[3.1 + 3.3.6] std::move() on a class with user-declared destructor\n";
    {
        std::vector<CustomerAuto> a;
        CustomerAuto x{"Wolfgang Amadeus Mozart"};
        a.push_back(std::move(x));   // automatic move ctor -> moves members
        a.push_back(CustomerAuto{"Another Long Customer Name"});
        std::cout << "  CustomerAuto: moved-from x.getName() = " << x.getName() << " (valid, unspecified)\n";

        std::vector<CustomerWithDtor> b;
        CustomerWithDtor y{"Wolfgang Amadeus Mozart"};
        b.push_back(std::move(y));   // NO move ctor -> copy fallback, y keeps its value
        std::cout << "  CustomerWithDtor: after std::move(y), y.getName() = \"" << y.getName() << "\" (copied!)\n";
    }

    // 3.2.2: move semantics is not passed through
    std::cout << "\n[3.2.2] Move semantics is NOT passed through\n";
    {
        std::vector<std::string> coll;
        std::string s{"hello"};
        insertTwice(coll, std::move(s));
        std::cout << "  coll[0] = \"" << coll[0] << "\", coll[1] = \"" << coll[1]
                  << "\", moved-from s is valid\n";
    }

    // 3.2.5: initialization + sort (book's basics/customerimpl.cpp)
    std::cout << "\n[3.2.5] Initialization of 12 Customers + std::sort()\n";
    Customer::copies = Customer::moves = Customer::copyAssigns = Customer::moveAssigns = 0;
    {
        std::vector<Customer> coll;
        for (int i = 0; i < 12; ++i)
            coll.push_back(Customer{"TestCustomer " + std::to_string(i - 5)});
        int initCopies = Customer::copies, initMoves = Customer::moves;
        std::cout << "  after init: copies=" << initCopies << ", moves=" << initMoves
                  << " (copies come from vector reallocation: noexcept missing)\n";
        Customer::copies = Customer::moves = 0;
        std::sort(coll.begin(), coll.end(),
                  [] (const Customer& a, const Customer& b) { return a.getName() < b.getName(); });
        std::cout << "  after sort: copies=" << Customer::copies << ", moves=" << Customer::moves
                  << ", moveAssigns=" << Customer::moveAssigns
                  << ", copyAssigns=" << Customer::copyAssigns << "\n";
        std::cout << "  12 init MOVE + 11 sort MOVE + 21 MOVEASSIGN = 44 moves replacing copies (book p. 48)\n";
    }

    // 3.2.5 / noexcept note: reserve + noexcept move removes reallocation copies
    std::cout << "\n[3.2.5 + noexcept note] reserve(20) + noexcept move constructor\n";
    CustomerNoexcept::copies = CustomerNoexcept::moves = 0;
    {
        std::vector<CustomerNoexcept> coll;
        coll.reserve(20);
        for (int i = 0; i < 12; ++i)
            coll.push_back(CustomerNoexcept{"TestCustomer " + std::to_string(i - 5)});
        std::cout << "  after init: copies=" << CustomerNoexcept::copies
                  << ", moves=" << CustomerNoexcept::moves << "\n";
    }

    // 3.2.4 self-move
    std::cout << "\n[3.2.4] Self-move assignment\n";
    {
        Customer c{"GNU's Not Unix"};
        c = std::move(c);
        std::cout << "  after c = std::move(c): valid, name.size() = " << c.getName().size()
                  << " (unspecified when move ops are user-defined)\n";
    }

    // 3.3.7 member-by-member decision
    std::cout << "\n[3.3.7] Generated move decides member by member\n";
    {
        Invoice i{"INV-42", "Acme Corp"};
        Invoice i1{std::move(i)};
        std::cout << "  moved Invoice: id = \"" << i1.invoiceId()
                  << "\" (moved string), cust = \"" << i1.customer()
                  << "\" (copied: its type has no move)\n";
        std::cout << "  source i: id is valid (unspecified), cust = \"" << i.customer()
                  << "\" (still intact)\n";
    }

    std::cout << "\nAll calls completed successfully.\n";
    return 0;
}
