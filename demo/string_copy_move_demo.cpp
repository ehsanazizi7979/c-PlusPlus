// string_copy_move_demo.cpp
// A logging version of the naive string class from Chapter 1, Sections
// 1.2.1 (copy constructor) and 1.2.2 (move constructor) of
// Josuttis, "C++ Move Semantics - The Complete Guide".
//
// It runs the same sequence as motiv11.cpp and prints every allocation,
// copy, move and free, so you can *see* that only the first push_back()
// copies -- everything whose value is no longer needed is moved by
// stealing the pointer (see Section 1.2.2).
//
// Build (the -fno-elide-constructors flag stops NRVO from hiding the
// return-value move, so every move shows up in the log):
//   g++ -std=c++11 -O2 -fno-elide-constructors string_copy_move_demo.cpp -o string_copy_move_demo
//   ./string_copy_move_demo

#include <cstring>
#include <iostream>
#include <utility>  // std::move
#include <vector>

namespace {
long allocations = 0;
long frees       = 0;
long copyOps     = 0;
long moveOps     = 0;

char* dupBuffer(const char* s, int len)
{
    ++allocations;
    char* p = new char[len + 1];        // allocate new memory
    std::memcpy(p, s, len + 1);         // and copy the characters
    return p;
}
}  // namespace

// --- Naive string, as in Section 1.2.1/1.2.2 (plus logging) ---------------
class String {
    int len;    // current number of characters
    char* data; // dynamic array of characters

    void release()
    {
        if (data != nullptr) {
            ++frees;
            std::cout << "  [free ] buffer \"" << data << "\"\n";
            delete[] data;
            data = nullptr;
            len = 0;
        }
    }

    struct AdoptTag {};
    String(char* p, int n, AdoptTag) : len{n}, data{p} {}  // take ownership, no alloc

    friend String operator+(const String&, const String&);

public:
    explicit String(const char* s)
        : len{static_cast<int>(std::strlen(s))}, data{nullptr}
    {
        data = dupBuffer(s, len);
        std::cout << "  [ctor ] String(\"" << s << "\")  alloc #" << allocations << "\n";
    }

    // Copy constructor (Section 1.2.1): full copy, new allocation.
    String(const String& s) : len{s.len}, data{nullptr}
    {
        ++copyOps;
        if (len > 0) {
            data = dupBuffer(s.data, len);
        }
        std::cout << "  [COPY ] copy-ctor from \"" << (s.data ? s.data : "(null)")
                  << "\"  alloc #" << allocations << "\n";
    }

    // Move constructor (Section 1.2.2): steal pointer, leave source empty.
    String(String&& s) noexcept : len{s.len}, data{s.data}
    {
        ++moveOps;
        s.data = nullptr;  // release the memory for the source value
        s.len = 0;         // and adjust the number of characters accordingly
        std::cout << "  [MOVE ] move-ctor stole \"" << (data ? data : "(null)")
                  << "\"  (source now len=0, data=nullptr)\n";
    }

    String& operator=(const String& s)  // copy assignment (not used by vector here)
    {
        ++copyOps;
        if (this != &s) {
            release();
            len = s.len;
            data = (len > 0) ? dupBuffer(s.data, len) : nullptr;
        }
        std::cout << "  [COPY ] copy-assign\n";
        return *this;
    }

    String& operator=(String&& s) noexcept  // move assignment
    {
        ++moveOps;
        if (this != &s) {
            release();
            len = s.len;
            data = s.data;
            s.data = nullptr;
            s.len = 0;
        }
        std::cout << "  [MOVE ] move-assign stole \"" << (data ? data : "(null)") << "\"\n";
        return *this;
    }

    ~String() { release(); }

    const char* c_str() const { return data ? data : ""; }
    int size() const { return len; }
};

String operator+(const String& a, const String& b)
{
    const int total = a.len + b.len;
    char* buf = new char[total + 1];
    ++allocations;
    std::memcpy(buf, a.data, a.len);
    std::memcpy(buf + a.len, b.data, b.len + 1);
    std::cout << "  [ctor ] operator+ made temporary \"" << buf
              << "\"  alloc #" << allocations << "\n";
    return String{buf, total, String::AdoptTag{}};  // moved/elided into push_back arg
}

// --- The book's example, with our logging String ---------------------------
std::vector<String> createAndInsert()
{
    std::vector<String> coll;
    coll.reserve(3);
    std::cout << "  [alloc] coll.reserve(3) -> vector buffer\n";
    ++allocations;

    String s{"data"};
    std::cout << "-- coll.push_back(s)          // s still needed  -> COPY\n";
    coll.push_back(s);

    std::cout << "-- coll.push_back(s + s)      // temporary       -> MOVE (automatic)\n";
    coll.push_back(s + s);

    std::cout << "-- coll.push_back(std::move(s)) // s no longer needed -> MOVE\n";
    coll.push_back(std::move(s));

    std::cout << "-- return coll;               // coll about to die -> MOVE / NRVO\n";
    return coll;
}

int main()
{
    std::vector<String> v;
    std::cout << "-- v = createAndInsert();     // returned temporary -> MOVE assignment\n";
    v = createAndInsert();

    std::cout << "\nv =";
    for (const auto& e : v) std::cout << " [" << e.c_str() << "]";
    std::cout << "\n\nTotals: allocations=" << allocations
              << "  frees(so far)=" << frees
              << "  copies=" << copyOps
              << "  moves=" << moveOps << "\n";
    std::cout << "Only the first push_back(s) copied. Every value that was\n"
                 "no longer needed was moved by stealing its buffer.\n";
}
