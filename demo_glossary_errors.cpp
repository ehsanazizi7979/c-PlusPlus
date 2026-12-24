// Compile-time error demonstrations for the Glossary (select with -DCASE_...).
#include <memory>
#include <string>
#include <utility>

struct Incomplete;

#ifdef CASE_INCOMPLETE_SIZEOF
// An incomplete type may be pointed to, but its size is unknown.
void test(Incomplete* p)
{
    (void)p;
    sizeof(Incomplete);          // ERROR: invalid application of sizeof to incomplete type
}
#endif

#ifdef CASE_CONST_RVALUE_NOT_FORWARDING
// const T&& is NOT a forwarding/universal reference (T is not deducible as U&).
template <typename T>
void sink(const T&& arg) { (void)arg; }
void test()
{
    std::string s{"hello"};
    sink(s);                     // ERROR: cannot bind lvalue to const T&&
}
#endif

#ifdef CASE_RETURN_RVALUE_REF_LVALUE
// An auto&&/reference alias is not eligible for implicit move on return;
// lvalue result cannot copy a move-only object (NRVO is optional only for
// a named non-volatile automatic object of the return type).
std::unique_ptr<int> make()
{
    auto p = std::make_unique<int>(42);
    auto&& ref = p;
    return ref;                  // ERROR: cannot copy unique_ptr from lvalue
}
#endif
