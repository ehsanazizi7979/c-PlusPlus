// Chapter 7 live demo: Move Semantics and noexcept
// Compile: g++ -std=c++17 -O2 demo_ch7.cpp -o demo_ch7
#include <chrono>
#include <iostream>
#include <string>
#include <type_traits>
#include <utility>
#include <vector>

/* ---------- 7.1.1 Person without noexcept on the move ctor ---------- */
class Person {
private:
    std::string name;
public:
    Person(const char* n) : name{n} {}
    std::string getName() const { return name; }
    Person(const Person& p) : name{p.name} {
        std::cout << "  COPY " << name << '\n';
    }
    Person(Person&& p) : name{std::move(p.name)} {
        std::cout << "  MOVE " << name << '\n';
    }
};

/* ---------- 7.1.2 Person with unconditional noexcept ---------- */
class PersonNoexcept {
private:
    std::string name;
public:
    PersonNoexcept(const char* n) : name{n} {}
    std::string getName() const { return name; }
    PersonNoexcept(const PersonNoexcept& p) : name{p.name} {
        std::cout << "  COPY " << name << '\n';
    }
    PersonNoexcept(PersonNoexcept&& p) noexcept : name{std::move(p.name)} {
        std::cout << "  MOVE " << name << '\n';
    }
};

/* ---------- 7.1.2 Conditional noexcept (ostream << is NOT noexcept) ---------- */
class PersonConditional {
private:
    std::string name;
public:
    PersonConditional(const char* n) : name{n} {}
    std::string getName() const { return name; }
    PersonConditional(const PersonConditional& p) : name{p.name} {
        std::cout << "  COPY " << name << '\n';
    }
    PersonConditional(PersonConditional&& p)
        noexcept(std::is_nothrow_move_constructible_v<std::string>
                 && noexcept(std::cout << name))
        : name{std::move(p.name)} {
        std::cout << "  MOVE " << name << '\n';
    }
};

/* ---------- 7.1.2 Defaulted move ctor: compiler generates noexcept ---------- */
class PersonDefault {
private:
    std::string name;
public:
    PersonDefault(const char* n) : name{n} {}
    std::string getName() const { return name; }
    PersonDefault(const PersonDefault& p) : name{p.name} {
        std::cout << "  COPY " << name << '\n';
    }
    PersonDefault(PersonDefault&& p) = default;
};

template <typename P>
static void testPerson(const char* label, const char* n)
{
    std::cout << label << '\n';
    std::vector<P> coll{"Wolfgang Amadeus Mozart",
                        "Johann Sebastian Bach",
                        "Ludwig van Beethoven"};
    std::cout << "  capacity: " << coll.capacity() << '\n';
    coll.push_back(P{n});
    std::cout << "  coll[0].getName(): " << coll[0].getName() << '\n';
}

/* ---------- 7.1.3 Benchmark: reallocating 1 million wrapped strings ---------- */
template <bool NoThrow>
struct Str {
    std::string val;
    Str() : val(100, 'a') {}       // parentheses, not braces
    Str(const Str&) = default;
    Str(Str&& s) noexcept(NoThrow) : val{std::move(s.val)} {}
};

template <bool NoThrow>
static double measureRealloc(const char* label)
{
    std::vector<Str<NoThrow>> coll;
    coll.resize(500000);
    auto t0 = std::chrono::steady_clock::now();
    coll.reserve(coll.capacity() + 1);
    auto t1 = std::chrono::steady_clock::now();
    std::chrono::duration<double, std::milli> d{t1 - t0};
    std::cout << "  " << label << ": " << d.count() << " ms (size=" << coll.size()
              << ", first=" << coll[0].val.size() << " chars)\n";
    return d.count();
}

/* ---------- 7.2.2 Generated noexcept conditions ---------- */
class B {
    std::string s;
};

/* ---------- 7.3.1 Helper trait for abstract base classes (C++17) ---------- */
template <typename Base>
struct Wrapper : Base {
    using Base::Base;
    void print() const {}
};

template <typename T>
static constexpr bool is_nothrow_movable_v =
    std::is_nothrow_move_constructible_v<Wrapper<T>>;

class AbstractBase {
    std::string id;
public:
    virtual void print() const = 0;
    virtual ~AbstractBase() = default;
protected:
    AbstractBase(const AbstractBase&) = default;
    AbstractBase(AbstractBase&&) = default;
    AbstractBase& operator=(AbstractBase&&) = delete;
    AbstractBase& operator=(const AbstractBase&) = delete;
};

int main()
{
    std::cout << "=== Chapter 7 live demo: Move Semantics and noexcept ===\n\n";

    std::cout << "[7.1.1] Move ctor WITHOUT noexcept -> reallocation copies old elements:\n";
    testPerson<Person>("Person", "Pjotr Iljitsch Tschaikowski");
    std::cout << "  is_nothrow_move_constructible<Person>: "
              << std::boolalpha << std::is_nothrow_move_constructible_v<Person> << '\n';

    std::cout << "\n[7.1.2] Move ctor WITH noexcept -> reallocation MOVES old elements:\n";
    testPerson<PersonNoexcept>("PersonNoexcept", "Pjotr Iljitsch Tschaikowski");
    std::cout << "  is_nothrow_move_constructible<PersonNoexcept>: "
              << std::is_nothrow_move_constructible_v<PersonNoexcept> << '\n';

    std::cout << "\n[7.1.2] Conditional noexcept (std::cout << name is not noexcept):\n";
    testPerson<PersonConditional>("PersonConditional", "Pjotr Iljitsch Tschaikowski");
    std::cout << "  is_nothrow_move_constructible_v<std::string>: "
              << std::is_nothrow_move_constructible_v<std::string> << '\n';
    std::cout << "  noexcept(std::cout << std::string{}): "
              << noexcept(std::cout << std::string{}) << '\n';

    std::cout << "\n[7.1.2] =default move ctor -> compiler generates noexcept:\n";
    testPerson<PersonDefault>("PersonDefault", "Pjotr Iljitsch Tschaikowski");
    std::cout << "  is_nothrow_move_constructible<PersonDefault>: "
              << std::is_nothrow_move_constructible_v<PersonDefault> << '\n';
    static_assert(std::is_nothrow_move_constructible_v<PersonDefault>);

    std::cout << "\n[7.1.3] Howard Hinnant's vector reallocation benchmark (500000 x 100-char strings):\n";
    double slow = measureRealloc<false>("Str without noexcept");
    double fast = measureRealloc<true>("Str with noexcept   ");
    std::cout << "  speedup from noexcept: " << (slow / fast) << "x\n";

    std::cout << "\n[7.2.2] Generated noexcept conditions for B { std::string s; }:\n";
    std::cout << "  nothrow_default_constructible: " << std::is_nothrow_default_constructible_v<B> << '\n';
    std::cout << "  nothrow_copy_constructible:    " << std::is_nothrow_copy_constructible_v<B> << '\n';
    std::cout << "  nothrow_move_constructible:    " << std::is_nothrow_move_constructible_v<B> << '\n';
    std::cout << "  nothrow_copy_assignable:       " << std::is_nothrow_copy_assignable_v<B> << '\n';
    std::cout << "  nothrow_move_assignable:       " << std::is_nothrow_move_assignable_v<B> << '\n';
    std::cout << "  nothrow_destructible:          " << std::is_nothrow_destructible_v<B> << '\n';

    std::cout << "\n[7.3.1] Abstract base class noexcept detection via Wrapper:\n";
    std::cout << "  std::is_nothrow_move_constructible_v<AbstractBase>: "
              << std::is_nothrow_move_constructible_v<AbstractBase> << '\n';
    std::cout << "  is_nothrow_movable_v<AbstractBase>: "
              << is_nothrow_movable_v<AbstractBase> << '\n';

    std::cout << "\nAll calls completed successfully.\n";
}
