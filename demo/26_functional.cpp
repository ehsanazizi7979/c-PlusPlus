// Demo 19: Function Pointers, Function Objects, and Lambda Expressions
// Adapted from Chapter 19 of Professional C++, 6th edition.
// C++20-safe: uses std::invoke (C++17), std::bind_front (C++20), templated lambdas.
#include <algorithm>
#include <functional>
#include <iostream>
#include <memory>
#include <numeric>
#include <queue>
#include <set>
#include <string>
#include <string_view>
#include <vector>
using namespace std;

// ---- 1. Function pointers: the findMatches() higher-order function ----
using Matcher = bool (*)(int, int);
using MatchHandler = void (*)(size_t, int, int);

void findMatches(const vector<int>& values1, const vector<int>& values2,
                 Matcher matcher, MatchHandler handler)
{
    for (size_t i { 0 }; i < values1.size() && i < values2.size(); ++i) {
        if (matcher(values1[i], values2[i])) { handler(i, values1[i], values2[i]); }
    }
}

bool intEqual(int value1, int value2) { return value1 == value2; }
bool bothOdd(int value1, int value2) { return value1 % 2 == 1 && value2 % 2 == 1; }
void printMatch(size_t position, int value1, int value2)
{
    cout << "Match found at position " << position << " (" << value1 << ", " << value2 << ")\n";
}

// ---- 2. Function object: keeps state between calls ----
class IsLargerThan
{
public:
    explicit IsLargerThan(int value) : m_value { value } { }
    bool operator()(int value) const { return value > m_value; }
private:
    int m_value { 0 };
};

// ---- 3. Member function pointer ----
class Employee
{
public:
    explicit Employee(string name) : m_name { std::move(name) } { }
    const string& getName() const { return m_name; }
private:
    string m_name;
};

int main()
{
    cout << "== Function pointers ==" << endl;
    vector<int> values1 { 2, 5, 6, 9, 10, 1, 1 };
    vector<int> values2 { 7, 11, 6, 9, 0, 1, 4 };
    findMatches(values1, values2, intEqual, printMatch);   // & optional
    cout << "-- both odd --" << endl;
    findMatches(values1, values2, bothOdd, printMatch);

    cout << "\n== Pointer to member function ==" << endl;
    Employee employee { "John" };
    const string& (Employee::*functionPtr) () const { &Employee::getName };
    cout << "Via member pointer: " << (employee.*functionPtr)() << endl;

    cout << "\n== Function object ==" << endl;
    IsLargerThan largerThan5 { 5 };
    vector<int> values { 2, 5, 6, 9, 10, 1, 1 };
    int count { static_cast<int>(count_if(cbegin(values), cend(values), largerThan5)) };
    cout << count << " values are larger than 5" << endl;

    cout << "\n== Standard functors ==" << endl;
    plus<int> myPlus;
    cout << "plus<int>{}(2, 3) = " << myPlus(2, 3) << endl;
    multiplies<int> myMultiplies;
    cout << "multiplies<int>{}(2, 3) = " << myMultiplies(2, 3) << endl;

    // Transparent comparison functor: heterogeneous lookup, no temporary string key.
    set<string, less<>> mySet { "Key1", "Key2" };
    auto i1 { mySet.find("Key1") };    // No string constructed for the query.
    auto i2 { mySet.find("Key2"sv) };
    cout << "transparent find: " << *i1 << " / " << *i2 << endl;

    // greater<> gives a min-first priority queue.
    priority_queue<int, vector<int>, greater<>> minQueue;
    minQueue.push(3); minQueue.push(1); minQueue.push(2);
    cout << "min-first priority_queue: ";
    while (!minQueue.empty()) { cout << minQueue.top() << ' '; minQueue.pop(); }
    cout << endl;

    cout << "\n== Adapters: bind, bind_front, not_fn ==" << endl;
    auto func { [](int num, string_view str) {
        cout << "func(" << num << ", " << str << ")" << endl;
    } };
    auto f1 { bind(func, 42, "Hello") };
    f1();
    auto f2 { bind(func, placeholders::_1, "Hello") };
    f2(42);
    auto f3 { bind(func, placeholders::_2, placeholders::_1) };
    f3("Hello", 42);   // rearranged
    auto f5 { bind_front(func, 42) };
    f5("Hello");

    // bind() stores copies: pass std::ref() to really modify the bound variable.
    int index { 0 };
    auto incr { bind([](int& value) { ++value; }, ref(index)) };
    incr();
    cout << "index after bind with std::ref: " << index << endl;

    // not_fn() inverts a predicate.
    auto printIf { [](int value, bool predicate) {
        if (predicate) { cout << value << ' '; }
    } };
    auto notEqual5 { not_fn(bind(equal_to<>{}, placeholders::_1, 5)) };
    cout << "values NOT equal to 5: ";
    for (int value : values) { printIf(value, notEqual5(value)); }
    cout << endl;

    cout << "\n== std::function ==" << endl;
    function<int(int, int)> operation { myPlus };
    cout << "operation(2, 3) = " << operation(2, 3) << endl;
    operation = myMultiplies;
    cout << "operation(2, 3) = " << operation(2, 3) << endl;

    cout << "\n== Lambdas ==" << endl;
    auto sumLambda { [](int a, int b) { return a + b; } };
    cout << "sumLambda(11, 22) = " << sumLambda(11, 22) << endl;

    // Captures: by value, by reference, mutable.
    double data { 1.23 };
    auto functionsWithRef { [&data] { data = 3.23; } };
    functionsWithRef();
    cout << "after capture-by-reference lambda: " << data << endl;
    auto counter { [count = 0]() mutable { return ++count; } };
    cout << "mutable counter: " << counter() << ' ' << counter() << ' ' << counter() << endl;

    // Init capture and move capture.
    auto myPtr { make_unique<double>(3.1415) };
    auto myLambda { [myPtr = move(myPtr)] { return *myPtr; } };
    cout << "move-captured unique_ptr value: " << myLambda() << endl;

    // Generic lambda (auto parameters): works for ints and strings.
    auto isEqual { [](const auto& a, const auto& b) { return a == b; } };
    cout << "generic isEqual: " << boolalpha << isEqual(3, 3) << ' '
         << isEqual(string("Hello"), string("Hello")) << ' '
         << isEqual(3, 4) << endl;

    // Templated lambda with a requires clause (C++20).
    auto addIfPossible { []<typename T>(const T& a, const T& b) requires requires { a + b; } {
        return a + b;
    } };
    cout << "templated lambda: " << addIfPossible(3, 4) << ", "
         << addIfPossible(string("Hello"), string(" World")) << endl;

    // Lambda as parameter (template parameter version).
    auto applyTwice { [](int value, auto operation) { return operation(operation(value)); } };
    cout << "applyTwice(5, doubleIt) = " << applyTwice(5, [](int v) { return 2 * v; }) << endl;

    // Lambda as return type: capture by value so the closure outlives the function.
    auto multiplyBy2Lambda { [](int x) {
        return [x] { return 2 * x; };
    } };
    auto multiplyBy2 { multiplyBy2Lambda(5) };
    cout << "returned lambda: 2 * 5 = " << multiplyBy2() << endl;

    // Stateless lambda converts to a function pointer.
    auto isEven { [](int value) { return value % 2 == 0; } };
    bool (*fnPtr)(int) { isEven };
    cout << "via function pointer from lambda: " << boolalpha << fnPtr(4) << ' ' << fnPtr(5) << endl;

    // Default construction of stateless lambdas (C++20), via decltype in an unevaluated context.
    auto lambda { [] { cout << "Hello from Lambda" << endl; } };
    decltype(lambda) lambda2;
    lambda2 = lambda;
    lambda2();

    // Recursive lambda: a std::function must be used so the lambda can call itself (pre-C++23).
    function<int(int)> fibonacci { [&fibonacci](int n) {
        if (n < 2) { return n; }
        return fibonacci(n - 1) + fibonacci(n - 2);
    } };
    cout << "First 10 Fibonacci numbers: ";
    for (int i { 0 }; i < 10; ++i) { cout << fibonacci(i) << ' '; }
    cout << endl;

    // std::invoke() calls any callable generically (C++17).
    auto res1 { invoke(sumLambda, 11, 22) };
    cout << "invoke(sumLambda, 11, 22) = " << res1 << endl;
    auto res2 { invoke(&Employee::getName, employee) };
    cout << "invoke(&Employee::getName, employee) = " << res2 << endl;

    cout << "\n== erase_if() with a predicate callback (Exercise 19-4 style) ==" << endl;
    vector<int> numbers { 1, 2, 3, 4, 5, 6, 7, 8 };
    erase_if(numbers, [](int value) { return value % 2 == 1; });
    cout << "after erase_if() of odd values: ";
    for (int value : numbers) { cout << value << ' '; }
    cout << endl;

    fflush(stdout);
    return 0;
}
