// Chapter 26 demo: Advanced Templates.
// A runnable edition of the chapter's techniques: constrained grids with
// template template and non-type parameters, class template partial
// specialization (const char* and pointer grids), emulated function partial
// specialization with overloading (Find), template recursion (NDGrid, Factorial,
// Loop, TuplePrint), variadic templates with perfect forwarding, constexpr if,
// mixin packs, fold expressions, type traits (tag dispatch, conditional,
// enable_if/SFINAE, logical operator traits), static_assert -- plus all six
// end-of-chapter exercises. (println/format replaced with iostreams: g++ 12
// has no <format>/<print>.)

#include <algorithm>
#include <cassert>
#include <cstddef>
#include <iostream>
#include <memory>
#include <optional>
#include <stdexcept>
#include <string>
#include <type_traits>
#include <utility>
#include <vector>

using namespace std;

// ===== More About Template Type Parameters: constrained Grid =====

template <typename Container>
concept GridContainerType =
    std::ranges::random_access_range<Container> &&
    requires(Container c) {
        typename Container::value_type;
        c.resize(1);
    };

template <typename T, GridContainerType Container = std::vector<std::optional<T>>>
class Grid
{
    public:
        explicit Grid(std::size_t width = 10, std::size_t height = 10)
            : m_width { width }, m_height { height }
        {
            m_cells.resize(m_width * m_height);
        }
        typename Container::value_type& at(std::size_t x, std::size_t y)
        {
            return const_cast<typename Container::value_type&>(
                std::as_const(*this).at(x, y));
        }
        const typename Container::value_type& at(std::size_t x, std::size_t y) const
        {
            if (x >= m_width) {
                throw std::out_of_range { "x must be less than width." };
            }
            if (y >= m_height) {
                throw std::out_of_range { "y must be less than height." };
            }
            return m_cells[x + y * m_width];
        }
    private:
        Container m_cells;
        std::size_t m_width { 0 }, m_height { 0 };
};

// ===== Partial specialization for pointer types: Grid<U*> owns unique_ptr<U> =====

template <typename U>
class Grid<U*>
{
    public:
        explicit Grid(std::size_t width = 2, std::size_t height = 2)
            : m_width { width }, m_height { height }
        {
            m_cells.resize(m_width * m_height);
        }
        Grid(const Grid& src);                      // deep copy
        Grid& operator=(const Grid& rhs) { Grid tmp { rhs }; swap(tmp); return *this; }
        Grid(Grid&&) noexcept = default;
        Grid& operator=(Grid&&) noexcept = default;
        void swap(Grid& other) noexcept
        {
            m_cells.swap(other.m_cells);
            std::swap(m_width, other.m_width);
            std::swap(m_height, other.m_height);
        }
        std::unique_ptr<U>& at(std::size_t x, std::size_t y)
        {
            return m_cells[x + y * m_width];
        }
    private:
        std::vector<std::unique_ptr<U>> m_cells;
        std::size_t m_width { 0 }, m_height { 0 };
};

// (Book: delegate to the non-copy constructor, then deep-copy each element.)
template <typename U>
Grid<U*>::Grid(const Grid& src)
    : Grid { src.m_width, src.m_height }
{
    for (std::size_t i { 0 }; i < m_cells.size(); ++i) {
        if (src.m_cells[i] != nullptr) {
            m_cells[i] = std::make_unique<U>(*src.m_cells[i]);
        }
    }
}

// ===== Emulating function partial specialization with overloading =====

template <typename T>
optional<size_t> Find(const T& value, const T* arr, size_t size)
{
    for (size_t i { 0 }; i < size; ++i) {
        if (arr[i] == value) { return i; }
    }
    return {};
}

// Overload for C-strings: compares with strcmp semantics (via std::string).
optional<size_t> Find(const char* value, const char** arr, size_t size)
{
    for (size_t i { 0 }; i < size; ++i) {
        if (string { arr[i] } == value) { return i; }
    }
    return {};
}

// Overload for pointers: compares pointees.
template <typename T>
optional<size_t> Find(T* value, T* const* arr, size_t size)
{
    for (size_t i { 0 }; i < size; ++i) {
        if (*arr[i] == *value) { return i; }
    }
    return {};
}

// ===== Template recursion: NDGrid =====

template <typename T, std::size_t N>
class NDGrid final
{
    public:
        explicit NDGrid(std::size_t size = 10) { resize(size); }
        NDGrid<T, N-1>& operator[](std::size_t x) { return m_elements[x]; }
        const NDGrid<T, N-1>& operator[](std::size_t x) const { return m_elements[x]; }
        void resize(std::size_t newSize)
        {
            m_elements.resize(newSize, NDGrid<T, N-1> { newSize });
        }
        std::size_t getSize() const { return m_elements.size(); }
    private:
        std::vector<NDGrid<T, N-1>> m_elements;
};

template <typename T>
class NDGrid<T, 1> final
{
    public:
        explicit NDGrid(std::size_t size = 10) { resize(size); }
        T& operator[](std::size_t x) { return m_elements[x]; }
        const T& operator[](std::size_t x) const { return m_elements[x]; }
        void resize(std::size_t newSize) { m_elements.resize(newSize); }
        std::size_t getSize() const { return m_elements.size(); }
    private:
        std::vector<T> m_elements;
};

// ===== Variadic templates: type-safe variable-length argument lists =====

void handleValue(int value) { cout << "Integer: " << value << '\n'; }
void handleValue(double value) { cout << "Double: " << value << '\n'; }
void handleValue(const string& value) { cout << "String: " << value << '\n'; }

// Perfect-forwarding variadic version (the chapter's final form).
template <typename T1, typename... Tn>
void processValues(T1&& arg1, Tn&&... args)
{
    handleValue(forward<T1>(arg1));
    if constexpr (sizeof...(args) > 0) {
        processValues(forward<Tn>(args)...);
    }
}

// Fold-expression one-liners.
template <typename... Tn>
void processValuesFolded(Tn&&... args) { (handleValue(forward<Tn>(args)) , ...); }

template <typename... Values>
void printValues(const Values&... values) { ((cout << values << ' ') , ...); }

template <typename T, typename... Values>
auto sumValues(const T& init, const Values&... values)
{ return (init + ... + values); }

template <typename T, typename... Us>
concept SameTypes = (std::same_as<T, Us> && ...);

template <typename T, typename... Values>
    requires SameTypes<T, Values...>
auto sumValuesConstrained(const T& init, const Values&... values)
{ return (init + ... + values); }

template <typename... Values>
bool allEven(const Values&... values) { return ((values % 2 == 0) && ...); }
template <typename... Values>
bool anyEven(const Values&... values) { return ((values % 2 == 0) || ...); }

// ===== Variable number of mixin classes =====

class Mixin1
{
    public:
        explicit Mixin1(int i) : m_value { i } {}
        virtual void mixin1Func() { cout << "Mixin1: " << m_value << '\n'; }
    private:
        int m_value;
};
class Mixin2
{
    public:
        explicit Mixin2(int i) : m_value { i } {}
        virtual void mixin2Func() { cout << "Mixin2: " << m_value << '\n'; }
    private:
        int m_value;
};

template <typename... Mixins>
class MyClass : public Mixins...
{
    public:
        explicit MyClass(const Mixins&... mixins) : Mixins { mixins }... {}
        virtual ~MyClass() = default;
};

// ===== Metaprogramming =====

template <int f>
class Factorial
{
    public:
        static constexpr unsigned long long value { f * Factorial<f - 1>::value };
};
template <>
class Factorial<0>
{
    public:
        static constexpr unsigned long long value { 1 };
};

consteval unsigned long long factorial(int f)
{
    if (f == 0) { return 1; }
    else { return f * factorial(f - 1); }
}

// Loop unrolling.
template <int i>
class Loop
{
    public:
        template <typename FuncType>
        static void run(FuncType func) {
            Loop<i - 1>::run(func);
            func(i);
        }
};
template <>
class Loop<0>
{
    public:
        template <typename FuncType>
        static void run(FuncType /* func */) { }
};

// Printing tuples (class-recursion edition).
template <typename TupleType, int N>
class TuplePrint
{
    public:
        explicit TuplePrint(const TupleType& t) {
            TuplePrint<TupleType, N - 1> tp { t };
            cout << get<N - 1>(t) << '\n';
        }
};
template <typename TupleType>
class TuplePrint<TupleType, 0>
{
    public:
        explicit TuplePrint(const TupleType&) { }
};

// Same, with a default template argument and recursion in one function.
template <typename TupleType, int N = tuple_size<TupleType>::value>
void tuplePrint(const TupleType& t)
{
    if constexpr (N > 1) {
        tuplePrint<TupleType, N - 1>(t);
    }
    cout << get<N - 1>(t) << '\n';
}

// Compile-time integer sequence + folding (no recursion at all).
template <typename Tuple, size_t... Indices>
void tuplePrintHelper(const Tuple& t, index_sequence<Indices...>)
{
    ((cout << get<Indices>(t) << '\n') , ...);
}
template <typename... Args>
void tuplePrintSeq(const tuple<Args...>& t)
{
    tuplePrintHelper(t, make_index_sequence<sizeof...(Args)>{});
}

// ===== Type traits =====

// Tag dispatch with true_type/false_type.
template <typename T>
void processHelper(const T& t, true_type) { cout << t << " is an integral type.\n"; }
template <typename T>
void processHelper(const T& t, false_type) { cout << t << " is a non-integral type.\n"; }
template <typename T>
void process(const T& t) { processHelper(t, is_integral<T>{}); }

// is_same_v.
template <typename T1, typename T2>
void same(const T1& t1, const T2& t2)
{
    bool areTypesTheSame { is_same_v<T1, T2> };
    cout << "'" << t1 << "' and '" << t2 << "' are "
         << (areTypesTheSame ? "the same" : "different") << " types.\n";
}

// conditional + is_nothrow_move_assignable.
template <typename T>
constexpr conditional<is_nothrow_move_assignable_v<T>, T&&, const T&>::type
    move_assign_if_noexcept(T& t) noexcept
{
    return move(t);
}

class MoveAssignable
{
    public:
        MoveAssignable& operator=(const MoveAssignable&) { cout << "copy assign\n"; return *this; }
        MoveAssignable& operator=(MoveAssignable&&) { cout << "move assign\n"; return *this; }
};
class MoveAssignableNoexcept
{
    public:
        MoveAssignableNoexcept& operator=(const MoveAssignableNoexcept&) { cout << "copy assign\n"; return *this; }
        MoveAssignableNoexcept& operator=(MoveAssignableNoexcept&&) noexcept { cout << "move assign\n"; return *this; }
};

// Hand-rolled type-modification trait.
template <typename T> struct my_remove_pointer { using type = T; };
template <typename T> struct my_remove_pointer<T*> { using type = T; };
template <typename T> struct my_remove_pointer<T* const> { using type = T; };
template <typename T>
using my_remove_pointer_t = typename my_remove_pointer<T>::type;

// enable_if / SFINAE checkType pair.
template <typename T1, typename T2>
enable_if_t<is_same_v<T1, T2>, bool>
    checkType(const T1& t1, const T2& t2)
{
    cout << "'" << t1 << "' and '" << t2 << "' are the same types.\n";
    return true;
}
template <typename T1, typename T2>
enable_if_t<!is_same_v<T1, T2>, bool>
    checkType(const T1& t1, const T2& t2)
{
    cout << "'" << t1 << "' and '" << t2 << "' are different types.\n";
    return false;
}

// The same, with requires clauses (modern replacement).
template <typename T1, typename T2> requires is_same_v<T1, T2>
bool checkTypeR(const T1& t1, const T2& t2)
{
    cout << "'" << t1 << "' and '" << t2 << "' are the same types.\n";
    return true;
}
template <typename T1, typename T2> requires (!is_same_v<T1, T2>)
bool checkTypeR(const T1& t1, const T2& t2)
{
    cout << "'" << t1 << "' and '" << t2 << "' are different types.\n";
    return false;
}

// enable_if -> constexpr if -> requires-expression.
class IsDoable
{
    public:
        virtual void doit() const { cout << "IsDoable::doit()\n"; }
};
class Derived : public IsDoable { };

template <typename T>
enable_if_t<is_base_of_v<IsDoable, T>, void> callDoit(const T& t) { t.doit(); }
template <typename T>
enable_if_t<!is_base_of_v<IsDoable, T>, void> callDoit(const T&)
{
    cout << "Cannot call doit()!\n";
}

template <typename T>
void callDoit2(const T& t)
{
    if constexpr (is_base_of_v<IsDoable, T>) { t.doit(); }
    else { cout << "Cannot call doit()!\n"; }
}

template <typename T>
void callDoit3(const T& t)
{
    if constexpr (requires { t.doit(); }) { t.doit(); }
    else { cout << "Cannot call doit()!\n"; }
}

// ===== Static assertions =====

template <typename T>
void foo(const T& t)
{
    static_assert(is_integral_v<T>, "T must be an integral type.");
    (void)t;
}

// ===== Exercises =====

// 26-1: KeyValuePair with a partial specialization for const char* values.
template <typename K, typename V>
class KeyValuePair
{
    public:
        KeyValuePair(const K& key, const V& value) : m_key { key }, m_value { value } {}
        const K& key() const { return m_key; }
        const V& value() const { return m_value; }
    private:
        K m_key;
        V m_value;
};

template <typename K>
class KeyValuePair<K, const char*>
{
    public:
        KeyValuePair(const K& key, const char* value) : m_key { key }, m_value { value } {}
        const K& key() const { return m_key; }
        const string& value() const { return m_value; }
    private:
        K m_key;
        string m_value;
};

// 26-2: Fibonacci at compile time with template recursion + variable template.
template <std::size_t N>
class Fib
{
    public:
        static constexpr unsigned long long value { Fib<N - 1>::value + Fib<N - 2>::value };
};
template <>
class Fib<0> { public: static constexpr unsigned long long value { 0 }; };
template <>
class Fib<1> { public: static constexpr unsigned long long value { 1 }; };

template <std::size_t N>
constexpr auto fib_v = Fib<N>::value;

// 26-3: compile-time Fibonacci with NO recursion at all (consteval loop).
consteval unsigned long long fib_norec(int n)
{
    unsigned long long a { 0 }, b { 1 };
    for (int i { 0 }; i < n; ++i) {
        auto next { a + b };
        a = b;
        b = next;
    }
    return a;
}

// 26-4: push_back_values / insert_values with fold expressions.
template <typename T, typename... Values>
void push_back_values(vector<T>& vec, const Values&... values)
{
    (vec.push_back(values) , ...);
}

template <typename T, typename... Values>
void insert_values(vector<T>& vec, const Values&... values)
{
    vec.insert(vec.end(), { static_cast<T>(values)... });
}

// 26-5: multiply() with a type-trait check (non-abbreviated).
template <typename T1, typename T2>
auto multiply(T1 t1, T2 t2)
{
    if constexpr (is_arithmetic_v<T1> && is_arithmetic_v<T2>) {
        return t1 * t2;
    } else {
        throw invalid_argument { "multiply: both types must be arithmetic" };
    }
}

// 26-6: abbreviated function template version.
auto multiply2(const auto& t1, const auto& t2)
    requires (is_arithmetic_v<remove_cvref_t<decltype(t1)>> &&
              is_arithmetic_v<remove_cvref_t<decltype(t2)>>)
{
    return t1 * t2;
}

int main()
{
    cout << "Factorial<6> = " << Factorial<6>::value << '\n';
    cout << "consteval factorial(6) = " << factorial(6) << '\n';

    cout << "Loop<3>: ";
    Loop<3>::run([](int i) { cout << "doWork(" << i << ") "; });
    cout << '\n';

    cout << "TuplePrint class recursion:\n";
    using MyTuple = tuple<int, string, bool>;
    MyTuple t1 { 16, "Test", true };
    TuplePrint<MyTuple, tuple_size<MyTuple>::value> tp { t1 };
    cout << "tuplePrint recursion:\n";
    tuplePrint(t1);
    cout << "tuplePrint index_sequence:\n";
    tuplePrintSeq(t1);

    NDGrid<int, 3> my3DGrid { 4 };
    my3DGrid[2][1][2] = 5;
    my3DGrid[1][1][1] = 5;
    cout << "NDGrid[2][1][2] = " << my3DGrid[2][1][2] << '\n';

    cout << "processValues:\n";
    processValues(1, 2, 3.56, "test", 1.1f);
    cout << "processValuesFolded:\n";
    processValuesFolded(1, 2.5);
    cout << "printValues: ";
    printValues(1, "test", 2.34);
    cout << '\n';
    cout << "sumValues(1, 2, 3.3) = " << sumValues(1, 2, 3.3) << '\n';
    cout << "sumValues(1) = " << sumValues(1) << '\n';
    cout << "sumValuesConstrained = " << sumValuesConstrained(1.1, 2.2, 3.3) << '\n';
    cout << boolalpha;
    cout << "allEven(2,4,6) allEven(2,3) allEven(): "
         << allEven(2, 4, 6) << ' ' << allEven(2, 3) << ' ' << allEven() << '\n';
    cout << "anyEven(1,2,3) anyEven(1,3) anyEven(): "
         << anyEven(1, 2, 3) << ' ' << anyEven(1, 3) << ' ' << anyEven() << '\n';

    MyClass<Mixin1, Mixin2> a { Mixin1 { 11 }, Mixin2 { 22 } };
    a.mixin1Func();
    a.mixin2Func();
    MyClass<Mixin1> b { Mixin1 { 33 } };
    b.mixin1Func();
    MyClass<> c;
    (void)c;

    // Partial specialization for pointers (book output verbatim: 3 / 3 / 6).
    Grid<int*> psGrid { 2, 2 };
    psGrid.at(0, 0) = make_unique<int>(1);
    psGrid.at(0, 1) = make_unique<int>(2);
    psGrid.at(1, 0) = make_unique<int>(3);
    Grid<int*> psGrid2 { psGrid };
    Grid<int*> psGrid3;
    psGrid3 = psGrid2;
    auto& element { psGrid2.at(1, 0) };
    if (element != nullptr) {
        cout << *element << '\n';
        *element = 6;
    }
    cout << *psGrid.at(1, 0) << '\n';  // psGrid is not modified.
    cout << *psGrid2.at(1, 0) << '\n'; // psGrid2 is modified.

    // Constrained Grid with a default container.
    Grid<int> myVectorGrid;
    myVectorGrid.at(3, 4) = 5;
    cout << "Grid<int> at(3,4) = " << myVectorGrid.at(3, 4).value_or(0) << '\n';

    // Find overloads.
    int myInt { 3 }, intArray[] { 1, 2, 3, 4 };
    cout << "Find<int>(3) = " << *Find(myInt, intArray, size(intArray)) << '\n';
    const char* word { "two" };
    const char* words[] { "one", "two", "three", "four" };
    cout << "Find(const char*)(two) = " << *Find(word, words, size(words)) << '\n';
    int* intPointer { &myInt };
    int* pointerArray[] { &myInt, &intArray[1] };
    cout << "Find(pointer) = " << *Find(intPointer, pointerArray, size(pointerArray)) << '\n';

    // Type categories: tag dispatch + constexpr if.
    cout << (is_integral_v<int> ? "int is integral" : "int is not integral") << '\n';
    cout << (is_class_v<string> ? "string is a class" : "string is not a class") << '\n';
    process(123);
    process(2.2);
    process("Test"s);

    // Type relationships.
    same(1, 32);
    same(1, 3.01);
    same(3.01, "Test"s);
    checkType(1, 32);
    checkType(1, 3.01);
    checkTypeR(3.01, "Test"s);

    // conditional trait.
    MoveAssignable m1, m2;
    m1 = move_assign_if_noexcept(m2);
    MoveAssignableNoexcept n1, n2;
    n1 = move_assign_if_noexcept(n2);

    // Type modification traits.
    cout << "remove_pointer_t<string*> is string: "
         << is_same_v<string, remove_pointer_t<string*>> << '\n';
    cout << "my_remove_pointer_t<string*> is string: "
         << is_same_v<string, my_remove_pointer_t<string*>> << '\n';

    // enable_if -> constexpr if -> requires.
    Derived d;
    callDoit(d);
    callDoit(123);
    callDoit2(d);
    callDoit3(123);

    // Logical operator traits.
    cout << "logical traits: "
         << conjunction_v<is_integral<int>, is_integral<short>> << ' '
         << conjunction_v<is_integral<int>, is_integral<double>> << ' '
         << disjunction_v<is_integral<int>, is_integral<double>, is_integral<short>> << ' '
         << negation_v<is_integral<int>> << '\n';

    // Static assertion (compiles only for integral types).
    foo(5);
    cout << "static_assert in foo() OK" << '\n';

    // Exercises.
    KeyValuePair<string, const char*> kvp { "key", "value" };
    cout << "26-1 KeyValuePair: " << kvp.key() << " = " << kvp.value() << '\n';
    cout << "26-2 Fib<10> = " << Fib<10>::value << ", fib_v<12> = " << fib_v<12> << '\n';
    cout << "26-3 fib_norec(10) = " << fib_norec(10) << '\n';

    vector<double> vec;
    push_back_values(vec, 1, 2, 3, 4.5);
    cout << "26-4 push_back_values:";
    for (auto&& v : vec) { cout << ' ' << v; }
    cout << '\n';
    vector<double> vec2;
    insert_values(vec2, 1, 2, 3, 4.5);
    cout << "26-4 insert_values:";
    for (auto&& v : vec2) { cout << ' ' << v; }
    cout << '\n';

    cout << "26-5 multiply(3, 4) = " << multiply(3, 4) << '\n';
    try {
        (void)multiply(string { "x" }, 2);
    } catch (const invalid_argument& e) {
        cout << "26-5 caught: " << e.what() << '\n';
    }
    cout << "26-6 multiply2(2.5, 4) = " << multiply2(2.5, 4) << '\n';

    return 0;
}
