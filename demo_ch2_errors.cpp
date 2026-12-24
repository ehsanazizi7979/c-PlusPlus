// Compile-time error demonstrations for Chapter 2 (select with -DCASE_...).
// Each case is intentionally ill-formed; the compiler output proves which
// expressions cannot bind to which reference types.
#include <string>
#include <utility>

void foo(std::string&& rv);
void foo3(std::string& lr);

#ifdef CASE_REF
void test()
{
    std::string s{"hello"};
    std::string&& r1{s};   // ERROR: rvalue reference cannot bind to a named lvalue
    (void)r1;
}
#endif

#ifdef CASE_FOO
void test()
{
    std::string s{"hello"};
    foo(s);                // ERROR: foo() takes std::string&&, s is not marked movable
}
#endif

#ifdef CASE_NONCONST_LREF
void test()
{
    std::string s{"hello"};
    foo3(std::move(s));    // ERROR: std::move(s) cannot bind to non-const lvalue reference
}
#endif
