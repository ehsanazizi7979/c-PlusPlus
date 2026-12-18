// Demo 31 for Chapter 24 - Additional Vocabulary Types
// Interactive vocabulary-type tour. g++ 12 compatible, deterministic output.
// C++23 std::expected and optional monadic operations are emulated here because
// the demo server compiles with -std=c++20; the book panels show the real APIs.

#include <any>
#include <functional>
#include <iostream>
#include <optional>
#include <regex>
#include <string>
#include <tuple>
#include <typeinfo>
#include <utility>
#include <variant>
#include <vector>

using namespace std;
using namespace std::literals;

// --- mini Expected<T,E> emulating std::expected (C++23) ---
struct UnexpectedTag { };
template <typename T, typename E>
class Expected {
  public:
    Expected(T value) : m_data { in_place_index<0>, move(value) } { }
    Expected(UnexpectedTag, E error) : m_data { in_place_index<1>, move(error) } { }
    bool has_value() const { return m_data.index() == 0; }
    explicit operator bool() const { return has_value(); }
    const T& value() const { return get<0>(m_data); }
    const T& operator*() const { return get<0>(m_data); }
    const E& error() const { return get<1>(m_data); }
    T value_or(T fallback) const { return has_value() ? get<0>(m_data) : fallback; }
  private:
    variant<T, E> m_data;
};

// --- monadic helpers emulating optional::and_then/transform/or_else (C++23) ---
template <typename T, typename F>
auto mAndThen(const optional<T>& o, F f) { return o ? f(*o) : nullopt; }
template <typename T, typename F>
auto mTransform(const optional<T>& o, F f) -> optional<decltype(f(*o))>
{
    if (o) { return f(*o); }
    return nullopt;
}
template <typename T, typename F>
optional<T> mOrElse(const optional<T>& o, F f) { return o ? o : f(); }

optional<int> Parse(const string& str)
{
    try { return stoi(str); }
    catch (...) { return {}; }
}

Expected<int, string> parseInteger(const string& str)
{
    try { return stoi(str); }
    catch (const invalid_argument&) { return { UnexpectedTag {}, "invalid stoi argument" }; }
    catch (const out_of_range&) { return { UnexpectedTag {}, "stoi argument out of range" }; }
}

int add(int a, int b) { return a + b; }

struct Foo {
    explicit Foo(int i, string s, bool b)
        : m_int { i }, m_str { move(s) }, m_bool { b } { }
    explicit Foo(string str, int i) : m_int { i }, m_str { move(str) }, m_bool { false } { }
    auto operator<=>(const Foo& rhs) const
    {
        return tie(m_int, m_str) <=> tie(rhs.m_int, rhs.m_str); // ignores m_bool
    }
    int m_int;
    string m_str;
    bool m_bool;
};

class MyVisitor {
  public:
    // (the book marks these static - a C++23 feature; plain operator() for -std=c++20)
    void operator()(int i) const { cout << "int: " << i << '\n'; }
    void operator()(const string& s) const { cout << "string: " << s << '\n'; }
    void operator()(float f) const { cout << "float: " << f << '\n'; }
};

int main()
{
    cout << "=== Vocabulary Types Tour ===\n\n";

    // --- 1. variant ---
    cout << "-- 1. variant --\n";
    variant<int, string, float> v;
    v = 12;
    v = 12.5f;
    v = "An std::string"s;
    cout << "  Type index: " << v.index() << '\n'
         << "  Contains an int: " << boolalpha << holds_alternative<int>(v) << '\n';
    cout << "  get<string>(v): " << get<string>(v) << '\n';
    try {
        cout << get<0>(v) << '\n';
    } catch (const bad_variant_access& ex) {
        cout << "  Exception: " << ex.what() << '\n';
    }
    string* theString { get_if<string>(&v) };
    int* theInt { get_if<int>(&v) };
    cout << "  Retrieved string: " << (theString ? *theString : "n/a") << '\n'
         << "  Retrieved int:    " << (theInt ? to_string(*theInt) : "n/a") << '\n';
    visit([](auto&& value) { cout << "  visit lambda: Value = " << value << '\n'; }, v);
    visit(MyVisitor {}, v);

    // monostate: default construct even when alternatives delete their default ctor
    struct Baz { Baz() = delete; Baz(int i) : m_i { i } { } int m_i; };
    struct Qux { Qux() = delete; Qux(int i) : m_i { i } { } int m_i; };
    variant<monostate, Baz, Qux> v2;
    cout << "  monostate default index: " << v2.index() << " (0 = monostate)\n\n";

    // --- 2. any ---
    cout << "-- 2. any --\n";
    any empty;
    any anInt { 3 };
    any aString { "An std::string."s };
    cout << boolalpha
         << "  empty.has_value = " << empty.has_value() << '\n'
         << "  anInt.has_value = " << anInt.has_value() << '\n'
         << "  anInt wrapped type = " << anInt.type().name() << '\n';
    int theIntVal { any_cast<int>(anInt) };
    cout << "  any_cast<int>(anInt) = " << theIntVal << '\n';
    try {
        int test { any_cast<int>(aString) };
        cout << test << '\n';
    } catch (const bad_any_cast& ex) {
        cout << "  Exception: " << ex.what() << '\n';
    }
    any something { 3 };
    something = "An std::string"s;
    cout << "  reassigned any now holds a string: " << boolalpha
         << (something.type() == typeid(string)) << '\n';
    vector<any> av;
    av.push_back(42);
    av.push_back("An std::string"s);
    cout << "  vector<any>[1] = " << any_cast<string>(av[1]) << "\n\n";

    // --- 3. pair and tuple ---
    cout << "-- 3. pair and tuple --\n";
    pair<int, string> p1 { 16, "Hello World" };
    pair p2 { true, 0.123f }; // CTAD
    cout << "  p1 = (" << p1.first << ", " << p1.second << ")\n"
         << "  p2 = (" << boolalpha << p2.first << ", " << p2.second << ")\n";
    using MyTuple = tuple<int, string, bool>;
    MyTuple t1 { 16, "Test", true };
    cout << "  t1 = (" << get<0>(t1) << ", " << get<1>(t1) << ", " << get<2>(t1) << ")\n"
         << "  Type of get<1>(t1) = " << typeid(get<1>(t1)).name() << '\n'
         << "  Type of element with index 2 = " << typeid(tuple_element<2, MyTuple>::type).name() << '\n'
         << "  String = " << get<string>(t1) << '\n'
         << "  Tuple Size = " << tuple_size<MyTuple>::value << '\n'
         << "  Tuple Size (decltype) = " << tuple_size<decltype(t1)>::value << '\n';
    tuple ctad { 16, "Test"s, true }; // CTAD, s literal for std::string
    cout << "  CTAD t1 = (" << get<0>(ctad) << ", " << get<1>(ctad) << ", " << boolalpha << get<2>(ctad) << ")\n";

    // references in tuples via ref()/cref()
    double d { 3.14 };
    string str1 { "Test" };
    tuple t2 { 16, ref(d), cref(d), ref(str1) }; // tuple<int, double&, const double&, string&>
    cout << "  d = " << d << '\n';
    get<1>(t2) *= 2;
    // get<2>(t2) *= 2;  // ERROR: third element is a const reference (cref)
    cout << "  after get<1>(t2) *= 2: d = " << d << '\n';
    auto t3 { make_tuple(16, ref(d), cref(d), ref(str1)) };
    (void)t3;

    // structured bindings
    tuple t4 { 16, "Test"s, true };
    auto [i, str, b] { t4 };
    cout << "  decomposed: i = " << i << ", str = \"" << str << "\", b = " << boolalpha << b << '\n';
    auto& [i2, str2, b2] { t4 };
    i2 *= 2;
    str2 = "Hello World";
    b2 = !b2;
    cout << "  modified via bindings: t4 = (" << get<0>(t4) << ", " << get<1>(t4) << ", " << get<2>(t4) << ")\n";

    // tie + ignore
    int ti { 0 };
    string tstr;
    bool tb { false };
    cout << "  before tie: i = " << ti << ", str = \"" << tstr << "\", b = " << boolalpha << tb << '\n';
    tie(ti, tstr, tb) = t1;
    cout << "  after tie:  i = " << ti << ", str = \"" << tstr << "\", b = " << tb << '\n';
    tie(ti, ignore, tb) = t1;

    // tuple_cat + comparison
    tuple tc1 { 16, "Test"s, true };
    tuple tc2 { 3.14, "string 2"s };
    auto tc3 { tuple_cat(tc1, tc2) };
    cout << "  tuple_cat size = " << tuple_size<decltype(tc3)>::value << " (5)\n";
    tuple cmp1 { 123, "def"s };
    tuple cmp2 { 123, "abc"s };
    cout << "  (123, \"def\") < (123, \"abc\"): " << (cmp1 < cmp2) << '\n';

    // operator<=> with tie on a custom class
    Foo f1 { 42, "Hello", false };
    Foo f2 { 42, "World", false };
    cout << "  f1 < f2 (comparing int+string only): " << (f1 < f2) << '\n'
         << "  f2 > f1: " << (f2 > f1) << '\n';

    // make_from_tuple + apply
    tuple myTuple { "Hello world.", 42 };
    auto foo { make_from_tuple<Foo>(myTuple) };
    cout << "  make_from_tuple<Foo>: str = " << foo.m_str << ", int = " << foo.m_int << '\n';
    cout << "  apply(add, (39, 3)) = " << apply(add, tuple { 39, 3 }) << "\n\n";

    // --- 4. optional monadic chain (emulated C++23) ---
    cout << "-- 4. optional monadic chain (emulated) --\n";
    for (;;) {
        cout << "Enter an integer (q to stop): " << flush;
        string input;
        if (!getline(cin, input)) { break; }
        cout << input << '\n'; // echo as a terminal would
        if (input == "q") { break; }
        auto result { mOrElse(
            mTransform(
                mAndThen(Parse(input), [](int value) -> optional<int> { return value * 2; }),
                [](int value) { return to_string(value); }),
            [] { return optional<string> { "No Integer" }; }) };
        cout << "    > Result: " << *result << '\n';
    }

    // --- 5. expected (emulated C++23) ---
    cout << "\n-- 5. expected (emulated) --\n";
    auto result1 { parseInteger("123456789") };
    if (result1.has_value()) { cout << "  result1 = " << result1.value() << '\n'; }
    if (result1) { cout << "  result1 = " << *result1 << '\n'; }
    cout << "  result1 = " << result1.value_or(0) << '\n';
    auto result2 { parseInteger("123456789123456") };
    if (!result2) { cout << "  result2 contains an error: " << result2.error() << '\n'; }
    auto result3 { parseInteger("abc") };
    if (!result3) { cout << "  result3 contains an error: " << result3.error() << '\n'; }
    cout << "  (std::expected also adds transform_error() and variant error types)\n";

    // --- 6. parse name=value (Exercise 24-3 style) ---
    cout << "\n-- 6. parse name=value (Exercise 24-3 style) --\n";
    const regex paramPattern { R"(([^=]+)=(.*))" };
    for (;;) {
        cout << "Enter name=value (q to stop): " << flush;
        string input;
        if (!getline(cin, input)) { break; }
        cout << input << '\n'; // echo as a terminal would
        if (input == "q") { break; }
        smatch m;
        if (regex_match(input, m, paramPattern)) {
            string name { m[1] };
            string value { m[2] };
            variant<bool, int, string> parsed;
            if (value == "true" || value == "false") {
                parsed = (value == "true");
            } else {
                try { parsed = stoi(value); }
                catch (...) { parsed = value; }
            }
            cout << "  name: " << name;
            if (holds_alternative<bool>(parsed)) {
                cout << ", type: bool, value: " << boolalpha << get<bool>(parsed) << '\n';
            } else if (holds_alternative<int>(parsed)) {
                cout << ", type: int, value: " << get<int>(parsed) << '\n';
            } else {
                cout << ", type: string, value: " << get<string>(parsed) << '\n';
            }
        } else {
            cout << "  '" << input << "' is not a name=value parameter!\n";
        }
    }

    return 0;
}
