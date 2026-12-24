// Compile-time error demonstrations for Chapter 5 (select with -DCASE_...).
#include <utility>

class MyType {
    int v;
public:
    explicit MyType(int x = 0) : v(x) {}
    MyType(const MyType&) = default;
    MyType(MyType&&) = default;
    MyType& operator=(const MyType&) & = default;
    MyType& operator=(MyType&&) & = default;
};

#ifdef CASE_ASSIGN_TEMP
void test()
{
    MyType a{1};
    MyType{} = a;         // ERROR: assignment operators are &-qualified
}
#endif

#ifdef CASE_MIXED_QUAL
class C {
public:
    void foo() &&;
    void foo() const;     // ERROR: cannot mix reference and no-ref qualifiers
};
void test()
{
    C x;
    x.foo();              // ERROR: cannot overload foo() && and foo() const
}
#endif
