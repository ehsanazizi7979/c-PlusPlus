// Compile-time error demonstrations for Chapter 12 (select with -DCASE_...).
#include <string>
#include <type_traits>
#include <utility>

static std::string&& returnArg(std::string&& arg) { return std::move(arg); }

#ifdef CASE_QUALIFIED_DECLTYPE_AUTO
// decltype(auto) cannot be combined with extra qualifiers (book p. 187)
void test()
{
    std::string s{"hello"};
    const decltype(auto)& da1{s};   // ERROR: qualifiers not allowed with decltype(auto)
}
#endif

#ifdef CASE_POINTER_DECLTYPE_AUTO
void test()
{
    std::string s{"hello"};
    decltype(auto)* da2{&s};        // ERROR: decltype(auto) cannot have a pointer declarator
}
#endif

#ifdef CASE_RETURN_RREF_AS_LVALUE
// Simply returning a named decltype(auto) local fails for rvalue references (book p. 190)
template <typename Func, typename... Args>
decltype(auto) badDeferred(Func f, Args&&... args)
{
    decltype(auto) ret{f(std::forward<Args>(args)...)};
    return ret;                     // ERROR when f() returns std::string&&
}
void test()
{
    std::string s{"hello"};
    auto&& r = badDeferred(returnArg, std::move(s));
    (void)r;
}
#endif
