// Chapter 12 live demo: Perfect Returning with decltype(auto)
// Compile: g++ -std=c++20 -O0 demo_ch12.cpp -o demo_ch12
#include <iostream>
#include <ostream>
#include <string>
#include <type_traits>
#include <utility>

/* ---- 12.1: auto vs decltype(auto) return type traits ---- */
static std::string nextString() { return "Let's dance"; }
static std::string& getRef(std::string& s) { return s; }
static std::string&& returnArg(std::string&& arg) { return std::move(arg); }
static std::ostream& print(std::ostream& strm, const std::string& val)
{
    return strm << "value: " << val;
}

template <typename Func, typename... Args>
static auto callAuto(Func f, Args&&... args)   // loses referenceness
{
    return f(std::forward<Args>(args)...);
}

template <typename Func, typename... Args>
static decltype(auto) call(Func f, Args&&... args)   // perfect returning (12.2.1)
{
    return f(std::forward<Args>(args)...);
}

/* ---- 12.2.2: deferred perfect returning ---- */
template <typename Func, typename... Args>
static decltype(auto) callDeferred(Func f, Args&&... args)
{
    decltype(auto) ret{f(std::forward<Args>(args)...)};
    // ... logging / initialization done before returning ...
    if constexpr (std::is_rvalue_reference_v<decltype(ret)>) {
        return std::move(ret);   // xvalue -> deduce rvalue reference
    } else {
        return ret;              // name -> deduce value or lvalue reference
    }
}

/* ---- 12.2.2: the parentheses trap (type-level check only, never called) ---- */
#pragma GCC diagnostic push
#pragma GCC diagnostic ignored "-Wreturn-local-addr"
template <typename Func, typename... Args>
static decltype(auto) callParenthesized(Func f, Args&&... args)
{
    decltype(auto) ret{f(std::forward<Args>(args)...)};
    return (ret);   // FATAL: expression (lvalue) -> always deduces lvalue reference!
}
#pragma GCC diagnostic pop

/* ---- 12.2.3: perfect returning in lambdas ---- */
static auto lambdaCall = [](auto f, auto&&... args) -> decltype(auto) {
    return f(std::forward<decltype(args)>(args)...);
};
static auto lambdaDeferred = [](auto f, auto&&... args) -> decltype(auto) {
    decltype(auto) ret = f(std::forward<decltype(args)>(args)...);
    if constexpr (std::is_rvalue_reference_v<decltype(ret)>) {
        return std::move(ret);
    } else {
        return ret;
    }
};

int main()
{
    std::cout << "=== Chapter 12 live demo: Perfect Returning with decltype(auto) ===\n\n";

    std::cout << "[12.2] decltype(auto) initialization rules (name vs. expression):\n";
    std::string s = "hello";
    std::string& r = s;
    decltype(auto) da1 = s;             std::cout << "  da1 = s            -> std::string\n";
    decltype(auto) da2(s);              std::cout << "  da2(s)             -> std::string\n";
    decltype(auto) da3{s};              std::cout << "  da3{s}             -> std::string\n";
    decltype(auto) da4 = r;             std::cout << "  da4 = r            -> std::string&\n";
    decltype(auto) da5 = std::move(s);  std::cout << "  da5 = std::move(s) -> std::string&&\n";
    decltype(auto) da6 = s + s;         std::cout << "  da6 = s + s        -> std::string (prvalue)\n";
    decltype(auto) da7 = s[0];          std::cout << "  da7 = s[0]         -> char&\n";
    decltype(auto) da8 = (s);           std::cout << "  da8 = (s)          -> std::string& (parens matter!)\n";
    static_assert(std::is_same_v<decltype(da1), std::string>);
    static_assert(std::is_same_v<decltype(da4), std::string&>);
    static_assert(std::is_same_v<decltype(da5), std::string&&>);
    static_assert(std::is_same_v<decltype(da6), std::string>);
    static_assert(std::is_same_v<decltype(da7), char&>);
    static_assert(std::is_same_v<decltype(da8), std::string&>);
    (void)da2; (void)da3;

    std::cout << "\n[12.1] auto return type strips reference: decltype(callAuto(getRef, s)) is "
              << (std::is_reference_v<decltype(callAuto(getRef, s))> ? "reference" : "VALUE (copy)") << '\n';
    std::cout << "        decltype(auto) call() preserves it: "
              << (std::is_same_v<decltype(call(getRef, s)), std::string&> ? "std::string&" : "?") << '\n';

    std::cout << "\n[12.2.1] Perfect returning with call(f, args...):\n";
    std::string val = call(nextString);
    std::cout << "  call(nextString) -> value: \"" << val << "\" (deduced std::string)\n";
    auto&& ref = call(returnArg, std::move(val));
    std::cout << "  call(returnArg, move(val)) -> std::string&& ref: \"" << ref << "\"\n";
    std::string moved = std::move(ref);
    std::cout << "  after move: val=\"" << val << "\", ref=\"" << ref << "\", moved=\"" << moved << "\"\n";
    call(print, std::cout, moved) << "  (call(print, ...) returned std::ostream&)\n";

    std::cout << "\n[12.2.2] Deferred perfect returning with decltype(auto) ret + if constexpr:\n";
    std::string v2 = callDeferred(nextString);
    std::cout << "  callDeferred(nextString) -> value: \"" << v2 << "\"\n";
    std::string& lref = callDeferred(getRef, v2);
    std::cout << "  callDeferred(getRef, v2) -> lvalue ref: \"" << lref << "\"\n";
    auto&& rref = callDeferred(returnArg, std::move(v2));
    std::cout << "  callDeferred(returnArg, move(v2)) -> rvalue ref: \"" << rref << "\"\n";
    static_assert(std::is_same_v<decltype(callDeferred(nextString)), std::string>);
    static_assert(std::is_same_v<decltype(callDeferred(getRef, v2)), std::string&>);
    static_assert(std::is_same_v<decltype(callDeferred(returnArg, std::move(v2))), std::string&&>);

    std::cout << "  Parentheses trap: decltype(callParenthesized(nextString)) is "
              << (std::is_same_v<decltype(callParenthesized(nextString)), std::string&>
                  ? "std::string& (DANGLING!)" : "unexpected") << '\n';

    std::cout << "\n[12.2.3] Perfect returning in lambdas -> decltype(auto):\n";
    std::string v3 = lambdaCall(nextString);
    std::cout << "  lambdaCall(nextString) -> \"" << v3 << "\"\n";
    std::string& lr3 = lambdaCall(getRef, v3);
    std::cout << "  lambdaCall(getRef, v3) -> lvalue ref: \"" << lr3 << "\"\n";
    auto&& rr3 = lambdaDeferred(returnArg, std::move(v3));
    std::cout << "  lambdaDeferred(returnArg, move(v3)) -> rvalue ref: \"" << rr3 << "\"\n";

    std::cout << "\nAll calls completed successfully.\n";
}
