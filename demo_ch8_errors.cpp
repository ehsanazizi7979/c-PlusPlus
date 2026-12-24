// Compile-time error demonstrations for Chapter 8 (select with -DCASE_...).
#include <string>
#include <utility>

#ifdef CASE_MOVE_FUNDAMENTAL
void test()
{
    int i = 1;
    std::move(i) = 42;     // ERROR: xvalue of fundamental type cannot be assigned to
}
#endif

#ifdef CASE_ADDR_MOVE
void test()
{
    std::string s{"hello"};
    auto ps = &std::move(s);  // ERROR: cannot take the address of an xvalue
}
#endif

#ifdef CASE_OVERLOAD_VAL_REF
struct X {};
void f(X);              // call by value
void f(const X&);       // call by const reference
void test()
{
    X v;
    f(v);               // ERROR: ambiguous between f(X) and f(const X&)
}
#endif

#ifdef CASE_RVRECURSE
void rvFunc(std::string&& str)
{
    rvFunc(str);        // ERROR: named parameter is an lvalue
}
#endif
