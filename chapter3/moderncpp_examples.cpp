// Companion code for the Chapter 3 summary ("Moving to Modern C++", Items 7-17).
//
// Original, short examples that illustrate the ideas of each item. Expected
// behavior is checked with static_assert (compile time) and with runtime
// checks (run time). If the program prints "All Chapter 3 checks passed.",
// every check held.
//
// Build and run:
//   g++ -std=c++14 -Wall -Wextra -pedantic -pthread -o moderncpp_examples moderncpp_examples.cpp
//   ./moderncpp_examples

#include <algorithm>
#include <atomic>
#include <cstddef>
#include <cstdint>
#include <iostream>
#include <initializer_list>
#include <iterator>
#include <map>
#include <mutex>
#include <string>
#include <thread>
#include <type_traits>
#include <utility>
#include <vector>

#define CHECK(cond)                                                     \
    do {                                                                \
        if (!(cond)) {                                                  \
            std::cerr << "check failed: " #cond " (line " << __LINE__ << ")\n"; \
            return 1;                                                   \
        }                                                               \
    } while (0)

// ---------------------------------------------------------------------------
// Item 7: distinguish () and {} when creating objects
// ---------------------------------------------------------------------------
class Bag {
public:
    Bag() : kind_(0) {}
    Bag(int count, int value) : kind_(1), count_(count), value_(value) {}
    explicit Bag(std::initializer_list<int> items) : kind_(2), count_(static_cast<int>(items.size())) {}
    int kind() const { return kind_; }
private:
    int kind_;
    int count_ = 0;
    int value_ = 0;
};

// ---------------------------------------------------------------------------
// Item 8: prefer nullptr to 0 and NULL
// ---------------------------------------------------------------------------
const char* reportKind(int)   { return "int"; }
const char* reportKind(void*) { return "pointer"; }

// ---------------------------------------------------------------------------
// Item 9: prefer alias declarations to typedefs
// ---------------------------------------------------------------------------
typedef std::map<std::string, int> OldScores;          // C++98 style
using NewScores = std::map<std::string, int>;          // C++11 style alias

template <typename T>
using Registry = std::map<std::string, T>;             // alias template

template <typename T>
struct OldRegistry { typedef std::map<std::string, T> type; };  // typedef needs ::type

template <typename T>
void addEntry(Registry<T>& r, const std::string& key, T value) {
    r[key] = value;                                    // no ::type or typename needed
}

// ---------------------------------------------------------------------------
// Item 10: prefer scoped enums to unscoped enums
// ---------------------------------------------------------------------------
enum class Status : std::uint8_t { ok, retry, failed };   // scoped, 1-byte type
enum Color { red, green, blue };                          // unscoped: leaks names

enum class Level;                                          // forward declaration OK
int levelCode(Level level);
enum class Level { low, high };                            // default underlying type: int
int levelCode(Level level) { return level == Level::low ? 10 : 20; }

// ---------------------------------------------------------------------------
// Item 11: prefer deleted functions to private undefined ones
// ---------------------------------------------------------------------------
class Handle {
public:
    Handle() = default;
    Handle(const Handle&) = delete;               // clients get a clear error
    Handle& operator=(const Handle&) = delete;
};

bool isLuckyNumber(int n) { return n == 7; }
bool isLuckyNumber(double) = delete;              // reject doubles at compile time
bool isLuckyNumber(bool) = delete;                // reject bools at compile time

// ---------------------------------------------------------------------------
// Item 12: declare overriding functions override
// ---------------------------------------------------------------------------
class Shape {
public:
    virtual ~Shape() = default;
    virtual double area() const { return 0.0; }
};

class Square final : public Shape {
public:
    explicit Square(double side) : side_(side) {}
    double area() const override { return side_ * side_; }   // checked against base
private:
    double side_;
};

// Reference qualifiers: different behavior for lvalue and rvalue objects.
class Builder {
public:
    Builder& add(int v) & {                 // lvalue: modify in place
        parts_.push_back(v);
        return *this;
    }
    Builder&& add(int v) && {               // rvalue: steal the object and continue
        parts_.push_back(v);
        return std::move(*this);
    }
    std::size_t count() const { return parts_.size(); }
private:
    std::vector<int> parts_;
};

// ---------------------------------------------------------------------------
// Item 13: prefer const_iterators to iterators
// ---------------------------------------------------------------------------
template <typename C>
std::size_t countEvens(const C& c) {         // non-member begin/end work for arrays too
    std::size_t n = 0;
    for (auto it = std::begin(c); it != std::end(c); ++it)
        if (*it % 2 == 0) ++n;
    return n;
}

// ---------------------------------------------------------------------------
// Item 14: declare functions noexcept if they won't emit exceptions
// ---------------------------------------------------------------------------
class Vec2 {
public:
    Vec2(double x, double y) : x_(x), y_(y) {}
    Vec2(Vec2&& other) noexcept : x_(other.x_), y_(other.y_) {}   // move never throws
    Vec2& operator=(Vec2&& other) noexcept { x_ = other.x_; y_ = other.y_; return *this; }
    double x() const { return x_; }
private:
    double x_, y_;
};

void swapInts(int& a, int& b) noexcept { int t = a; a = b; b = t; }

// ---------------------------------------------------------------------------
// Item 15: use constexpr whenever possible
// ---------------------------------------------------------------------------
constexpr int square(int x) { return x * x; }
constexpr int factorial(int n) { return n <= 1 ? 1 : n * factorial(n - 1); }
constexpr int sumTo(int n) {                     // C++14 relaxed constexpr: loops allowed
    int s = 0;
    for (int i = 1; i <= n; ++i) s += i;
    return s;
}

class Point {
public:
    constexpr Point(int x, int y) : x_(x), y_(y) {}
    constexpr int x() const { return x_; }
    constexpr int y() const { return y_; }
private:
    int x_, y_;
};
constexpr Point kOrigin(0, 0);                   // known at compile time

// ---------------------------------------------------------------------------
// Item 16: make const member functions thread safe
// ---------------------------------------------------------------------------
class Polynomial {
public:
    using Roots = std::vector<double>;

    // Expensive, but const: the cache is mutable and guarded by a mutex.
    Roots roots() const {
        std::lock_guard<std::mutex> lock(m_);
        if (!cached_) {
            ++computations_;                     // guarded by m_
            cache_ = compute();
            cached_ = true;
        }
        return cache_;
    }
    int computations() const { return computations_.load(); }

private:
    Roots compute() const { return Roots{1.0, 2.0}; }   // pretend this is expensive

    mutable std::mutex m_;
    mutable bool cached_ = false;
    mutable Roots cache_;
    mutable std::atomic<int> computations_{0};
};

// A single variable can often use std::atomic instead of a mutex.
class HitCounter {
public:
    void hit() const { hits_.fetch_add(1); }
    int hits() const { return hits_.load(); }
private:
    mutable std::atomic<int> hits_{0};
};

// ---------------------------------------------------------------------------
// Item 17: understand special member function generation
// ---------------------------------------------------------------------------
struct Plain {};                                  // compiler generates everything
struct OwnsResource { ~OwnsResource() {} };       // user dtor: copies remain, moves are not generated
struct MoveOnlyTag {                              // declared move, so copies are deleted
    MoveOnlyTag() = default;
    MoveOnlyTag(MoveOnlyTag&&) = default;
    MoveOnlyTag& operator=(MoveOnlyTag&&) = default;
};

// ---------------------------------------------------------------------------
// main: run the checks
// ---------------------------------------------------------------------------
int main() {
    std::cout << "Item 7: () versus {}\n";
    Bag a(1, 2);                                  // parentheses: picks Bag(int, int)
    Bag b{1, 2};                                  // braces: prefers the initializer_list ctor
    CHECK(a.kind() == 1);
    CHECK(b.kind() == 2);
    std::vector<int> ten(10, 20);                 // ten elements, each 20
    std::vector<int> two{10, 20};                 // two elements: 10 and 20
    CHECK(ten.size() == 10 && ten[0] == 20);
    CHECK(two.size() == 2 && two[0] == 10);
    // int n = 5; int bad{ 3.5 };                 // error: narrowing conversion
    // std::vector<int> v();                      // a function declaration, not an object
    std::cout << "  parentheses and braces pick different constructors: ok\n";

    std::cout << "Item 8: nullptr\n";
    CHECK(std::string(reportKind(nullptr)) == "pointer");
    CHECK(std::string(reportKind(0)) == "int");
    static_assert(std::is_same<decltype(nullptr), std::nullptr_t>::value, "nullptr has its own type");
    std::cout << "  nullptr selects the pointer overload: ok\n";

    std::cout << "Item 9: alias declarations\n";
    static_assert(std::is_same<OldScores, NewScores>::value, "typedef and alias name the same type");
    static_assert(std::is_same<OldRegistry<int>::type, Registry<int>>::value, "");
    Registry<double> prices;
    addEntry(prices, "tea", 2.5);
    CHECK(prices.count("tea") == 1);
    using Handler = void (*)(int);                // alias for a function pointer type
    static_assert(std::is_same<Handler, void (*)(int)>::value, "");
    static_assert(std::is_same<std::remove_reference_t<int&>, int>::value,
                  "C++14 alias templates for type traits");
    std::cout << "  aliases and alias templates agree: ok\n";

    std::cout << "Item 10: scoped enums\n";
    Status s = Status::ok;
    static_assert(std::is_same<std::underlying_type_t<Status>, std::uint8_t>::value, "");
    static_assert(std::is_same<std::underlying_type_t<Level>, int>::value, "default is int");
    CHECK(static_cast<int>(s) == 0);              // explicit cast required
    int color = blue;                             // unscoped enum converts implicitly
    CHECK(color == 2);
    CHECK(levelCode(Level::high) == 20);
    std::cout << "  scoped enums need an explicit cast: ok\n";

    std::cout << "Item 11: deleted functions\n";
    static_assert(!std::is_copy_constructible<Handle>::value, "copy is deleted");
    static_assert(!std::is_copy_assignable<Handle>::value, "copy assign is deleted");
    CHECK(isLuckyNumber(7));
    std::cout << "  deleted copy operations and overloads: ok\n";

    std::cout << "Item 12: override and reference qualifiers\n";
    Square sq(3.0);
    Shape& asShape = sq;
    CHECK(asShape.area() == 9.0);                 // dispatches to Square::area
    Builder built;
    built.add(1).add(2);                          // lvalue overload, chain via &
    CHECK(built.count() == 2);
    CHECK(Builder().add(3).add(4).count() == 2);  // rvalue overload, chain via &&
    std::cout << "  override dispatch and ref-qualified overloads: ok\n";

    std::cout << "Item 13: const_iterator\n";
    std::vector<int> nums{1, 2, 1983, 3};
    auto found = std::find(nums.cbegin(), nums.cend(), 1983);
    static_assert(std::is_same<decltype(nums.cbegin()), std::vector<int>::const_iterator>::value, "");
    nums.insert(found, 1998);                     // C++11 allows const_iterator here
    CHECK(nums.size() == 5 && nums[2] == 1998 && nums[3] == 1983);
    int arr[4] = {2, 4, 5, 6};
    CHECK(countEvens(nums) == 2 && countEvens(arr) == 3);   // nums = 1,2,1998,1983,3
    std::cout << "  insert at const_iterator; non-member begin/end: ok\n";

    std::cout << "Item 14: noexcept\n";
    static_assert(std::is_nothrow_move_constructible<Vec2>::value, "move ctor is noexcept");
    static_assert(std::is_nothrow_destructible<Vec2>::value, "destructors are noexcept");
    int p = 1, q = 2;
    static_assert(noexcept(swapInts(p, q)), "swapInts is noexcept");
    swapInts(p, q);
    CHECK(p == 2 && q == 1);
    std::cout << "  noexcept move operations and swap: ok\n";

    std::cout << "Item 15: constexpr\n";
    static_assert(square(3) == 9, "computed at compile time");
    static_assert(factorial(5) == 120, "");
    static_assert(sumTo(10) == 55, "C++14 loops in constexpr functions");
    int table[square(3)];                         // array size from a constexpr call
    static_assert(sizeof(table) / sizeof(int) == 9, "");
    static_assert(kOrigin.x() == 0 && kOrigin.y() == 0, "constexpr object");
    int runtimeValue = 4;
    CHECK(square(runtimeValue) == 16);            // same function, run-time call
    std::cout << "  compile-time and run-time use of constexpr: ok\n";

    std::cout << "Item 16: thread-safe const member functions\n";
    Polynomial poly;
    std::vector<std::thread> threads;
    std::vector<std::size_t> sizes(4, 0);
    HitCounter counter;
    for (int t = 0; t < 4; ++t) {
        threads.emplace_back([&poly, &sizes, &counter, t] {
            for (int i = 0; i < 1000; ++i) {
                sizes[t] = poly.roots().size();   // concurrent calls on a const method
                counter.hit();
            }
        });
    }
    for (auto& th : threads) th.join();
    CHECK(poly.computations() == 1);              // computed exactly once
    for (auto n : sizes) CHECK(n == 2);
    CHECK(counter.hits() == 4000);
    std::cout << "  4 threads x 1000 calls: computed " << poly.computations()
              << " time(s), hits " << counter.hits() << "\n";

    std::cout << "Item 17: special member functions\n";
    static_assert(std::is_copy_constructible<Plain>::value, "compiler generates copy");
    static_assert(std::is_move_constructible<Plain>::value, "compiler generates move");
    // OwnsResource: a user destructor suppresses generated moves, so moves
    // fall back to copies. We can show the copy still exists:
    static_assert(std::is_copy_constructible<OwnsResource>::value, "copy still generated");
    // MoveOnlyTag: a declared move operation deletes the generated copy.
    static_assert(!std::is_copy_constructible<MoveOnlyTag>::value, "copy is deleted");
    static_assert(std::is_move_constructible<MoveOnlyTag>::value, "move is available");
    Plain p1;
    Plain p2(std::move(p1));
    (void)p2;
    std::cout << "  generated, suppressed, and deleted special members: ok\n";

    std::cout << "\nAll Chapter 3 checks passed.\n";
    return 0;
}
