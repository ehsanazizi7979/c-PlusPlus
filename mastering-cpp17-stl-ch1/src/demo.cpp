// =============================================================================
//  "Mastering the C++17 STL" by Arthur O'Dwyer -- Chapter 1 live demo
//  Classical Polymorphism and Generic Programming
//
//  This exact source is compiled with:
//    clang++ (zig) -target wasm32-wasi -std=c++17 -O2 -fno-exceptions
//  and executed inside the browser through a WASI shim.
// =============================================================================
#include <array>
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <deque>
#include <iostream>
#include <list>
#include <string>
#include <vector>

// -----------------------------------------------------------------------------
// 1. Concrete (monomorphic) function -- the book's very first example
// -----------------------------------------------------------------------------
class array_of_ints {
    int data[10] = {};
public:
    int size() const { return 10; }
    int& at(int i) { return data[i]; }
};

void double_each_element(array_of_ints& arr)
{
    for (int i = 0; i < arr.size(); ++i) {
        arr.at(i) *= 2;
    }
}

// -----------------------------------------------------------------------------
// 2. Classical polymorphism -- abstract base class + virtual member functions
// -----------------------------------------------------------------------------
class container_of_ints {
public:
    virtual int size() const = 0;
    virtual int& at(int) = 0;
    virtual ~container_of_ints() = default;
};

class poly_array_of_ints : public container_of_ints {
    int data[10] = {};
public:
    int size() const override { return 10; }
    int& at(int i) override { return data[i]; }
};

class list_of_ints : public container_of_ints {
    struct node {
        int data;
        node *next;
    };
    node *head_ = nullptr;
    int size_ = 0;
public:
    int size() const override { return size_; }
    int& at(int i) override {
        if (i >= size_ || i < 0) {
            std::fprintf(stderr, "std::out_of_range(\"at\")\n");
            std::abort();
        }
        node *p = head_;
        for (int j = 0; j < i; ++j) {
            p = p->next;
        }
        return p->data;
    }
    int& push_back(int v) {
        node **pp = &head_;
        while (*pp) pp = &(*pp)->next;
        *pp = new node{v, nullptr};
        ++size_;
        return (*pp)->data;
    }
    ~list_of_ints() override {
        node *p = head_;
        while (p) { node *n = p->next; delete p; p = n; }
    }
};

// ONE non-template function: the override is chosen at run time via the vtable.
void double_each_element(container_of_ints& arr)
{
    for (int i = 0; i < arr.size(); ++i) {
        arr.at(i) *= 2;
    }
}

// -----------------------------------------------------------------------------
// 3. Generic programming -- function templates
// -----------------------------------------------------------------------------
template<class Container>
void double_each_element(Container& arr)
{
    for (int i = 0; i < (int)arr.size(); ++i) {
        arr.at(i) *= 2;
    }
}

template<class Container>
int count(const Container& container)
{
    int sum = 0;
    for (auto&& elt : container) {
        (void)elt;
        sum += 1;
    }
    return sum;
}

template<class Container, class Predicate>
int count_if(const Container& container, Predicate pred)
{
    int sum = 0;
    for (auto&& elt : container) {
        if (pred(elt)) {
            sum += 1;
        }
    }
    return sum;
}

// -----------------------------------------------------------------------------
// 4. Benchmark: virtual dispatch vs. template instantiation
// -----------------------------------------------------------------------------
struct bench_base {
    virtual int f(int) const = 0;
    virtual ~bench_base() = default;
};
struct bench_d1 : bench_base {
    int f(int x) const override { return (x * 3 + 7) ^ (x >> 2); }
};
struct bench_d2 : bench_base {
    int f(int x) const override { return (x * 5 + 1) ^ (x >> 3); }
};
struct bench_d3 : bench_base {
    int f(int x) const override { return (x * 7 + 3) ^ (x >> 4); }
};

bench_base *volatile g_objs[3];

__attribute__((noinline))
long run_poly(int reps)
{
    long sum = 0;
    for (int r = 0; r < reps; ++r) {
        for (int i = 0; i < 128; ++i) {
            sum += g_objs[(i + r) % 3]->f(i);
        }
    }
    return sum;
}

template<class T>
__attribute__((noinline))
long run_generic(T& obj, int reps)
{
    long sum = 0;
    for (int r = 0; r < reps; ++r) {
        for (int i = 0; i < 128; ++i) {
            sum += obj.f(i);
        }
    }
    return sum;
}

// -----------------------------------------------------------------------------
// helpers
// -----------------------------------------------------------------------------
template<class C>
static void print_container(const char *label, const C& c)
{
    std::cout << label << " [";
    int i = 0;
    for (auto&& e : c) {
        std::cout << (i++ ? ", " : "") << e;
    }
    std::cout << "]\n";
}

static std::vector<int> parse_ints(const std::string& s)
{
    std::vector<int> v;
    size_t start = 0;
    while (start <= s.size()) {
        size_t comma = s.find(',', start);
        std::string tok = s.substr(start, comma == std::string::npos
                                           ? std::string::npos : comma - start);
        const char *p = tok.c_str();
        while (*p == ' ') ++p;
        if (*p) v.push_back(std::atoi(p));
        if (comma == std::string::npos) break;
        start = comma + 1;
    }
    return v;
}

int main(int argc, char **argv)
{
    std::string mode = argc > 1 ? argv[1] : "concrete";

    if (mode == "concrete") {
        array_of_ints arr;
        for (int i = 0; i < arr.size(); ++i) arr.at(i) = i + 1;
        std::cout << "array_of_ints before : [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]\n";
        double_each_element(arr);
        std::cout << "after double_each_element(array_of_ints&):";
        for (int i = 0; i < arr.size(); ++i) std::cout << " " << arr.at(i);
        std::cout << "\n\n"
                  << "void double_each_element(array_of_ints& arr)\n"
                  << "  - one concrete type baked into the signature\n"
                  << "  - pass a list_of_ints or std::vector<int>  ->  compile error\n"
                  << "  - one machine-code function, zero run-time flexibility\n";
    } else if (mode == "poly") {
        poly_array_of_ints arr;
        for (int i = 0; i < arr.size(); ++i) arr.at(i) = i + 1;
        list_of_ints lst;
        for (int i = 1; i <= 5; ++i) lst.push_back(i);

        container_of_ints& a = arr;
        container_of_ints& l = lst;
        double_each_element(a);   // vtable -> poly_array_of_ints::at
        double_each_element(l);   // vtable -> list_of_ints::at

        std::cout << "poly_array_of_ints doubled:";
        for (int i = 0; i < arr.size(); ++i) std::cout << " " << arr.at(i);
        std::cout << "\nlist_of_ints      doubled:";
        for (int i = 0; i < lst.size(); ++i) std::cout << " " << lst.at(i);
        std::cout << "\n\n"
                  << "Both calls enter the SAME machine-code function\n"
                  << "  void double_each_element(container_of_ints&)\n"
                  << "At each arr.at(i) the CPU loads the object's vtable pointer and\n"
                  << "jumps to the override for its dynamic type (run-time dispatch).\n"
                  << "A std::vector<int> is NOT a container_of_ints  ->  compile error.\n"
                  << "array_of_ints IS-A container_of_ints via public inheritance.\n";
    } else if (mode == "generic") {
        std::string which = argc > 2 ? argv[2] : "vector";
        std::vector<int> nums;
        if (argc > 3) nums = parse_ints(argv[3]);
        if (nums.empty()) nums = {1, 2, 3};

        if (which == "array") {
            array_of_ints arr;
            for (int i = 0; i < arr.size(); ++i) arr.at(i) = i + 1;
            double_each_element(arr);
            std::cout << "double_each_element<array_of_ints>(arr)   ->  after:";
            for (int i = 0; i < arr.size(); ++i) std::cout << " " << arr.at(i);
            std::cout << "\n";
        } else if (which == "list") {
            std::list<int> l(nums.begin(), nums.end());
            print_container("std::list<int>   before:", l);
            std::cout << "double_each_element(std::list<int>&)  ->  COMPILE ERROR:\n"
                      << "  std::list has no .at(int) / random access, so it does not\n"
                      << "  model the Container concept that the template body needs.\n"
                      << "  (The body is only checked when the template is instantiated.)\n";
            for (auto&& e : l) e *= 2;
            print_container("std::list<int> doubled with a range-for:", l);
        } else if (which == "deque") {
            std::deque<int> d(nums.begin(), nums.end());
            print_container("std::deque<int>  before:", d);
            double_each_element(d);
            print_container("std::deque<int>  after :", d);
        } else {
            print_container("std::vector<int> before:", nums);
            double_each_element(nums);
            print_container("std::vector<int> after :", nums);
        }
        std::cout << "\n"
                  << "template<class Container>\n"
                  << "void double_each_element(Container& arr)\n\n"
                  << "The compiler stamps out a SEPARATE function for every container\n"
                  << "type you use, fully typed and inlinable. No base class, no vtable,\n"
                  << "no inheritance required - the type only has to model the concept:\n"
                  << "  .size()  and  .at(int)  are enough.\n";
    } else if (mode == "countarg") {
        std::string data = argc > 2 ? argv[2] : "3,1,4,1,5,9,2,6";
        int threshold = argc > 3 ? std::atoi(argv[3]) : 5;
        std::vector<int> v = parse_ints(data);
        print_container("\ncontainer v =", v);
        int n = count(v);
        int above = count_if(v, [threshold](int e) { return e > threshold; });
        int below = count_if(v, [threshold](int e) { return e < threshold; });
        int equal = count_if(v, [threshold](int e) { return e == threshold; });
        std::cout << "count(v)                            = " << n << "\n";
        std::cout << "count_if(v, e > " << threshold << ")                  = " << above << "\n";
        std::cout << "count_if(v, e < " << threshold << ")                  = " << below << "\n";
        std::cout << "count_if(v, e == " << threshold << ")                 = " << equal << "\n";
        if (v.size() == 8 && threshold == 5 && n == 8 && above == 2 && below == 5) {
            std::cout << "\nBook's assertions hold: count(v)==8, number_above==2, number_below==5  OK\n";
        }
        std::cout << "\nThe lambda passed to count_if is a brand-new type every time; the\n"
                  << "template instantiates count_if<std::vector<int>, Lambda> on demand.\n"
                  << "The ranged for-loop lowers to begin()/end() iterators, and the\n"
                  << "compiler never needs to know whether pred takes elt by value or ref.\n";
    } else if (mode == "countarray") {
        std::array<int, 8> a = {3, 1, 4, 1, 5, 9, 2, 6};
        print_container("\nstd::array<int, 8> a =", a);
        std::cout << "count(a)                = " << count(a) << "\n";
        std::cout << "count_if(a, e > 5)      = " << count_if(a, [](int e) { return e > 5; }) << "\n";
        std::cout << "count_if(a, e < 5)      = " << count_if(a, [](int e) { return e < 5; }) << "\n";
        std::cout << "\nSame templates, completely unrelated container (std::array wrapper).\n";
    } else if (mode == "bench") {
        using clk = std::chrono::steady_clock;
        bench_d1 d1; bench_d2 d2; bench_d3 d3;
        g_objs[0] = &d1; g_objs[1] = &d2; g_objs[2] = &d3;
        volatile long sink = 0;
        auto ms = [](auto d) {
            return std::chrono::duration<double, std::milli>(d).count();
        };
        const int REPS = 20000;
        double best_poly = 1e9, best_gen = 1e9;
        for (int pass = 0; pass < 3; ++pass) {
            auto t0 = clk::now(); sink += run_poly(REPS); auto t1 = clk::now();
            sink += run_generic(d1, REPS); auto t2 = clk::now();
            double p = ms(t1 - t0), g = ms(t2 - t1);
            if (p < best_poly) best_poly = p;
            if (g < best_gen) best_gen = g;
            std::printf("pass %d: polymorphic (virtual call) = %.2f ms   generic (template) = %.2f ms\n",
                        pass, p, g);
        }
        if (best_gen < 0.01) best_gen = 0.01;
        std::printf("\nbest of 3: virtual %.2f ms  vs  template %.2f ms   ->  %.2fx faster\n",
                    best_poly, best_gen, best_poly / best_gen);
        std::printf("(wasm32, clang -O2: no inlining through the vtable, every\n"
                    "obj.f(i) in the generic loop is a direct, inlinable call)\n");
        (void)sink;
    }
    return 0;
}
