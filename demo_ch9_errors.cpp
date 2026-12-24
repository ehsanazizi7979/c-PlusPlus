// Compile-time error demonstrations for Chapter 9 (select with -DCASE_...).
#include <string>
#include <utility>
#include <vector>

struct X {};

#ifdef CASE_CONST_T_RREF
// const T&& is NOT a universal/forwarding reference (book p. 145)
template <typename T>
void callFoo(const T&& arg)
{
    (void)arg;
}
void test()
{
    const X c;
    callFoo(c);              // ERROR: c is an lvalue, const T&& binds only to rvalues
}
#endif

#ifdef CASE_ALIAS_RREF
// An rvalue reference to a non-template-parameter type is ordinary (book p. 148)
using Coll = std::vector<std::string>;
void ordinaryColl(Coll&& arg)
{
    (void)arg;
}
void test()
{
    Coll v;
    ordinaryColl(v);         // ERROR: cannot bind Coll&& to lvalue
}
#endif

#ifdef CASE_MOVE_IN_UNIVERSAL
// Using std::move() unconditionally in a universal reference (book p. 149)
void foo(X&);
template <typename T>
void callFoo(T&& arg)
{
    foo(std::move(arg));     // ERROR for lvalue arguments: foo(X&) cannot take X&&
}
void test()
{
    X v;
    callFoo(v);
}
#endif
