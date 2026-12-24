// Compile-time error demonstrations for Chapter 7 (select with -DCASE_...).
#include <utility>

#ifdef CASE_OVERLOAD_NOEXCEPT
struct Base {
    virtual void foo(int) noexcept;
    virtual void foo(int);      // ERROR: cannot overload only on noexcept
};
#endif

#ifdef CASE_OVERRIDE_NOEXCEPT
struct BadBase {
    virtual void foo(int) noexcept;
};
struct BadOverride : BadBase {
    void foo(int) override;            // ERROR: gives up noexcept guarantee
};
#endif

#ifdef CASE_CONDITIONAL_OVERRIDE
// Book §7.2.1: on platforms with sizeof(int) == 4, base is noexcept(true)
// but derived is noexcept(false) -> looser exception specification.
struct Base {
    virtual void func() noexcept(sizeof(int) < 8);
};
struct Derived : Base {
    void func() noexcept(sizeof(int) < 4) override;  // ERROR on sizeof(int)==4
};
#endif
