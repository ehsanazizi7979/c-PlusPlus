// Compile-time error demonstrations for Chapter 10 (select with -DCASE_...).
#include <string>
#include <type_traits>
#include <utility>
#include <vector>

#ifdef CASE_MEMBER_RREF
// 10.2.1: rvalue reference to member type of a template parameter is NOT universal
template <typename T>
void insert(T& coll, typename T::value_type&& arg)
{
    coll.push_back(std::move(arg));
}
void test()
{
    std::vector<std::string> coll;
    std::string str{"lvalue"};
    insert(coll, str);       // ERROR: T::value_type&& binds only to rvalues
}
#endif

#ifdef CASE_CLASS_TEMPLATE_RREF
// 10.2.2: T&& in a class template (temploid) is an ordinary rvalue reference
template <typename T>
class Coll {
    std::vector<T> values;
public:
    void insert(T&& val) { values.push_back(std::move(val)); }
};
void test()
{
    Coll<std::string> coll;
    std::string str{"lvalue"};
    coll.insert(str);        // ERROR: cannot bind std::string&& to lvalue
}
#endif

#ifdef CASE_EXPLICIT_T
// 10.3.1: explicitly specifying the template argument removes universality
template <typename T>
void f(T&& arg)
{
    (void)arg;
}
void test()
{
    std::string s{"lvalue"};
    f<std::string>(s);       // ERROR: parameter is std::string&&, not universal
}
#endif

#ifdef CASE_CONFLICT_DEDUCTION
// 10.3.2: conflicting deduction of T from std::vector<T>& and T&&
template <typename T>
void insert(std::vector<T>& vec, T&& elem)
{
    vec.push_back(std::forward<T>(elem));
}
void test()
{
    std::vector<std::string> coll;
    std::string s;
    insert(coll, s);         // ERROR: T = std::string vs T = std::string&
}
#endif
