// Compile-time error demonstrations for Chapter 11 (select with -DCASE_...).
#include <string>
#include <utility>
#include <vector>

#ifdef CASE_ASSIGN_VECTOR_BOOL
// 11.3.2: vector<bool> returns a proxy prvalue, so auto& cannot bind
template <typename Coll, typename T>
void assign(Coll& coll, const T& value)
{
    for (auto& elem : coll) {
        elem = value;
    }
}
void test()
{
    std::vector<bool> collB{false, true, false};
    assign(collB, true);     // ERROR: cannot bind non-const lvalue ref to rvalue proxy
}
#endif

#ifdef CASE_CONST_AUTO_RREF
// 11.4: const auto&& is NOT a universal reference
void test()
{
    auto callFoo = [](const auto&& arg) { (void)arg; };
    std::string s{"lvalue"};
    callFoo(s);              // ERROR: const auto&& binds only to rvalues
}
#endif

#ifdef CASE_EXPLICIT_AUTO
// 11.5: explicitly specifying the deduced type removes universality
void callFoo(auto&& val) { (void)val; }
void test()
{
    std::string s{"lvalue"};
    callFoo<std::string>(s); // ERROR: parameter becomes std::string&&
}
#endif
