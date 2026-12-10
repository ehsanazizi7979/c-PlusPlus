// Companion code for the Chapter 4 summary ("Smart Pointers", Items 18-22).
//
// Original, short examples that illustrate the ideas of each item. Expected
// behavior is checked with static_assert (compile time) and with run-time
// checks. If the program prints "All Chapter 4 checks passed.", every check held.
//
// Build and run:
//   g++ -std=c++14 -Wall -Wextra -pedantic -o smart_pointer_examples smart_pointer_examples.cpp
//   ./smart_pointer_examples

#include <cstddef>
#include <cstdio>
#include <cstdlib>
#include <iostream>
#include <map>
#include <memory>
#include <string>
#include <type_traits>
#include <utility>
#include <vector>

#define CHECK(cond)                                                              \
    do {                                                                         \
        if (!(cond)) {                                                           \
            std::cerr << "check failed: " #cond " (line " << __LINE__ << ")\n";  \
            return 1;                                                            \
        }                                                                        \
    } while (0)

// Counts live Res objects, so tests can see when a resource is destroyed.
struct Res {
    static int alive;
    int id;
    explicit Res(int i) : id(i) { ++alive; }
    ~Res() { --alive; }
};
int Res::alive = 0;

// Counts heap allocations, so Item 21 can show one allocation versus two.
static int g_allocations = 0;
void* operator new(std::size_t n) {
    ++g_allocations;
    if (void* p = std::malloc(n)) return p;
    throw std::bad_alloc();
}
void operator delete(void* p) noexcept { std::free(p); }
void operator delete(void* p, std::size_t) noexcept { std::free(p); }

// ---------------------------------------------------------------------------
// Item 18: std::unique_ptr for exclusive ownership
// ---------------------------------------------------------------------------
struct Vehicle {
    virtual ~Vehicle() = default;
    virtual int wheels() const = 0;
};
struct Car  : Vehicle { int wheels() const override { return 4; } };
struct Bike : Vehicle { int wheels() const override { return 2; } };

// Factory: the caller receives exclusive ownership.
std::unique_ptr<Vehicle> makeVehicle(bool asCar) {
    if (asCar) return std::unique_ptr<Vehicle>(new Car());
    return std::unique_ptr<Vehicle>(new Bike());
}

// Custom deleter given as a function pointer: it makes unique_ptr larger.
int g_customDeletes = 0;
void countingDelete(Res* p) { ++g_customDeletes; delete p; }

// ---------------------------------------------------------------------------
// Item 19: std::shared_ptr for shared ownership
// ---------------------------------------------------------------------------
// Two shared_ptrs with different deleters have the same type.
using ResPtr = std::shared_ptr<Res>;

// ---------------------------------------------------------------------------
// Item 20: std::weak_ptr for shared_ptr-like pointers that can dangle
// ---------------------------------------------------------------------------
class ThumbnailCache {
public:
    // Returns the cached object if it still exists, otherwise creates it.
    std::shared_ptr<Res> get(int id) {
        auto it = cache_.find(id);
        if (it != cache_.end()) {
            if (auto alive = it->second.lock()) return alive;   // still alive: reuse
        }
        std::shared_ptr<Res> fresh(new Res(id));
        cache_[id] = fresh;                                    // weak: does not own
        return fresh;
    }
    std::size_t entries() const { return cache_.size(); }
private:
    std::map<int, std::weak_ptr<Res>> cache_;
};

// A parent/child pair. The child refers back to the parent with a weak_ptr,
// so the two do not keep each other alive.
struct TreeNode {
    std::shared_ptr<TreeNode> child;   // owns the child
    std::weak_ptr<TreeNode>   parent;  // does not own the parent
    int id;
    explicit TreeNode(int i) : id(i) { ++Res::alive; }
    ~TreeNode() { --Res::alive; }
};

// ---------------------------------------------------------------------------
// Item 21: prefer make_unique and make_shared
// ---------------------------------------------------------------------------
template <typename T, typename... Args>
std::unique_ptr<T> myMakeUnique(Args&&... args) {       // C++11 stand-in for make_unique
    return std::unique_ptr<T>(new T(std::forward<Args>(args)...));
}

// ---------------------------------------------------------------------------
// Item 22: Pimpl idiom. The header declares, the source file defines.
// The sections below are split the way a real project would split them.
// ---------------------------------------------------------------------------

// ----- widget.h -----
class Widget {
public:
    Widget();
    ~Widget();                                  // defined in widget.cpp
    Widget(Widget&&) noexcept;                  // defined in widget.cpp
    Widget& operator=(Widget&&) noexcept;       // defined in widget.cpp
    Widget(const Widget& other);                // defined in widget.cpp (deep copy)
    Widget& operator=(const Widget& other);     // defined in widget.cpp
    int value() const;
    void setValue(int v);
private:
    struct Impl;                                // incomplete type in the header
    std::unique_ptr<Impl> pImpl;
};

// ----- widget.cpp -----
struct Widget::Impl {
    int value = 0;
    std::vector<int> history;                   // members that used to live in Widget
};

Widget::Widget() : pImpl(new Impl()) {}
Widget::~Widget() = default;                    // needs the complete Impl type: safe here
Widget::Widget(Widget&&) noexcept = default;
Widget& Widget::operator=(Widget&&) noexcept = default;
Widget::Widget(const Widget& other) : pImpl(new Impl(*other.pImpl)) {}
Widget& Widget::operator=(const Widget& other) {
    if (this != &other) *pImpl = *other.pImpl;
    return *this;
}
int Widget::value() const { return pImpl->value; }
void Widget::setValue(int v) { pImpl->history.push_back(pImpl->value); pImpl->value = v; }

// ---------------------------------------------------------------------------
// main: run the checks
// ---------------------------------------------------------------------------
int main() {
    std::cout << "Item 18: unique_ptr\n";
    static_assert(sizeof(std::unique_ptr<Res>) == sizeof(Res*),
                  "default deleter adds no size");
    static_assert(sizeof(std::unique_ptr<Res, void (*)(Res*)>) > sizeof(Res*),
                  "a function-pointer deleter adds size");
    static_assert(!std::is_copy_constructible<std::unique_ptr<Res>>::value,
                  "unique_ptr cannot be copied");
    {
        auto v = makeVehicle(true);
        CHECK(v->wheels() == 4);
        auto moved = std::move(v);                 // ownership moves
        CHECK(v == nullptr && moved->wheels() == 4);
    }
    {
        std::unique_ptr<int[]> arr(new int[3]{7, 8, 9});   // array form
        CHECK(arr[1] == 8);
    }
    {
        std::unique_ptr<Res, void (*)(Res*)> custom(new Res(1), countingDelete);
        CHECK(Res::alive == 1);
    }
    CHECK(g_customDeletes == 1 && Res::alive == 0);
    {
        std::unique_ptr<Res> u(new Res(2));
        std::shared_ptr<Res> s = std::move(u);     // unique_ptr converts to shared_ptr
        CHECK(u == nullptr && s.use_count() == 1);
    }
    CHECK(Res::alive == 0);
    std::cout << "  factory, move-only semantics, custom deleter, conversion: ok\n";

    std::cout << "Item 19: shared_ptr\n";
    static_assert(sizeof(ResPtr) > sizeof(Res*), "shared_ptr holds a control block pointer too");
    {
        ResPtr a = std::make_shared<Res>(3);       // one allocation for object + control block
        CHECK(a.use_count() == 1);
        {
            ResPtr b = a;                          // shared ownership
            CHECK(a.use_count() == 2 && b.use_count() == 2);
        }
        CHECK(a.use_count() == 1 && Res::alive == 1);
    }
    CHECK(Res::alive == 0);
    // Different deleters, same type:
    ResPtr plain(new Res(4));
    ResPtr custom(new Res(5), [](Res* p) { delete p; });
    static_assert(std::is_same<decltype(plain), decltype(custom)>::value,
                  "the deleter is not part of the shared_ptr type");
    plain.reset();
    custom.reset();
    CHECK(Res::alive == 0);
    // Do not write: ResPtr x(raw); ResPtr y(raw);  -> two control blocks, double delete.
    std::cout << "  sharing, control block, deleter does not change the type: ok\n";

    std::cout << "Item 20: weak_ptr\n";
    {
        ResPtr owner = std::make_shared<Res>(6);
        std::weak_ptr<Res> observer = owner;
        CHECK(owner.use_count() == 1);             // weak_ptr does not count
        CHECK(!observer.expired());
        if (auto locked = observer.lock()) CHECK(locked->id == 6);
        owner.reset();
        CHECK(observer.expired());                 // the object is gone
        CHECK(observer.lock() == nullptr);
    }
    CHECK(Res::alive == 0);
    {
        ThumbnailCache cache;
        auto first = cache.get(7);
        auto again = cache.get(7);                 // reuses the live object
        CHECK(first.get() == again.get());
        first.reset();
        again.reset();                             // now nothing holds it
        auto fresh = cache.get(7);                 // creates a new one
        CHECK(fresh->id == 7 && cache.entries() == 1);
    }
    CHECK(Res::alive == 0);
    {
        auto parent = std::make_shared<TreeNode>(1);
        auto child = std::make_shared<TreeNode>(2);
        parent->child = child;                     // parent owns child
        child->parent = parent;                    // child refers back weakly
        CHECK(parent.use_count() == 1 && child.use_count() == 2);
        CHECK(child->parent.lock() == parent);
    }
    CHECK(Res::alive == 0);                        // no cycle: both were destroyed
    std::cout << "  observers, caches, and cycles broken by weak_ptr: ok\n";

    std::cout << "Item 21: make_unique and make_shared\n";
    {
        int before = g_allocations;
        auto made = std::make_shared<Res>(8);
        int madeCount = g_allocations - before;
        before = g_allocations;
        std::shared_ptr<Res> direct(new Res(9));
        int directCount = g_allocations - before;
        CHECK(madeCount == 1);                     // object and control block together
        CHECK(directCount == 2);                   // object, then control block
        std::cout << "  allocations: make_shared " << madeCount
                  << ", new + shared_ptr " << directCount << "\n";
    }
    CHECK(Res::alive == 0);
    {
        auto p = myMakeUnique<Res>(10);            // C++11 version of make_unique
        CHECK(p->id == 10);
        auto q = std::make_unique<std::vector<int>>(3, 5);   // C++14 std::make_unique
        CHECK(q->size() == 3 && (*q)[0] == 5);
        // Braced initializers are not forwarded by make_unique; spell out the list:
        auto vp = std::unique_ptr<std::vector<int>>(new std::vector<int>{10, 20});
        CHECK(vp->size() == 2);
    }
    // In f(std::shared_ptr<T>(new T), g()), the new T could leak if g() throws
    // before the shared_ptr is built. Passing std::make_shared<T>() avoids that window.
    std::cout << "  make functions: one allocation, no duplicated type names: ok\n";

    std::cout << "Item 22: Pimpl with unique_ptr\n";
    {
        Widget w;
        w.setValue(5);
        w.setValue(9);
        CHECK(w.value() == 9);
        Widget copy(w);                            // deep copy defined in widget.cpp
        copy.setValue(1);
        CHECK(w.value() == 9 && copy.value() == 1);
        Widget moved(std::move(w));                // move defined in widget.cpp
        CHECK(moved.value() == 9);
        Widget assigned;
        assigned = copy;                           // copy assignment in widget.cpp
        CHECK(assigned.value() == 1);
    }
    std::cout << "  pimpl copy, move, and assignment: ok\n";

    std::cout << "\nAll Chapter 4 checks passed.\n";
    return 0;
}
