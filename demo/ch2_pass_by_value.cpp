// ch2_pass_by_value.cpp -- Chapter 2, Section 2.5: Passing by Value.
// Shows the book's key difference:
//   * fooByVal(std::string)      -- WILL use move semantics to initialise str
//   * fooByRRef(std::string&&)   -- MIGHT use it; binding alone moves nothing
// A tiny logging string makes the constructions visible.
// Build: g++ -std=c++11 -O2 -Wall -Wextra -fno-elide-constructors ch2_pass_by_value.cpp -o ch2_pbv && ./ch2_pbv
#include <cstring>
#include <iostream>
#include <utility>  // std::move
#include <vector>

struct TraceString {
    char* data = nullptr;
    int len = 0;
    static char* dup(const char* s, int n) { char* p = new char[n + 1]; std::memcpy(p, s, n + 1); return p; }
    explicit TraceString(const char* s) : data{dup(s, (int)std::strlen(s))}, len{(int)std::strlen(s)}
    { std::cout << "  ctor        \"" << data << "\"\n"; }
    TraceString(const TraceString& o) : data{o.len ? dup(o.data, o.len) : nullptr}, len{o.len}
    { std::cout << "  COPY-ctor   \"" << (data ? data : "") << "\"\n"; }
    TraceString(TraceString&& o) noexcept : data{o.data}, len{o.len}
    { o.data = nullptr; o.len = 0; std::cout << "  MOVE-ctor   \"" << (data ? data : "") << "\" (source emptied)\n"; }
    TraceString& operator=(TraceString&& o) noexcept
    { delete[] data; data = o.data; len = o.len; o.data = nullptr; o.len = 0;
      std::cout << "  MOVE-assign \"" << (data ? data : "") << "\"\n"; return *this; }
    ~TraceString() { delete[] data; }
    const char* c_str() const { return data ? data : ""; }
};

// Section 2.5: taking by value -- the parameter must be *constructed* from
// the argument, so a std::move()d argument is move-constructed into it.
void fooByVal(TraceString str) { std::cout << "  fooByVal body:      \"" << str.c_str() << "\"\n"; }

// Taking by rvalue reference -- no object is created by the call itself.
// Nothing is stolen unless the body chooses to move from the parameter.
void fooByRRef(TraceString&& str) { std::cout << "  fooByRRef body:     \"" << str.c_str() << "\" (borrowed, not copied/moved by the call)\n"; }

TraceString makeTrace() { return TraceString{"made-in-factory"}; }

int main()
{
    std::cout << "fooByVal(std::move(s1)) -- parameter is move-constructed:\n";
    TraceString s1{"hello"};
    fooByVal(std::move(s1));
    std::cout << "  s1 afterwards: \"" << s1.c_str() << "\" len=" << s1.len << "\n";

    std::cout << "\nfooByRRef(std::move(s2)) -- parameter just binds (no construction):\n";
    TraceString s2{"hello"};
    fooByRRef(std::move(s2));
    std::cout << "  s2 afterwards: \"" << s2.c_str() << "\" len=" << s2.len << " (unchanged: body stole nothing)\n";

    std::cout << "\nBy value from a temporary -- temporary is moved into the parameter:\n";
    fooByVal(makeTrace());

    std::cout << "\nBy rvalue reference from a temporary -- binds directly, no construction:\n";
    fooByRRef(makeTrace());  // (return value is still move-constructed into the caller's temporary with -fno-elide-constructors)
}
