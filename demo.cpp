// Live demo for Chapter 1 ("The Power of Move Semantics")
// of Nicolai M. Josuttis, "C++ Move Semantics - The Complete Guide".
//
// A small instrumented string + vector that mirrors the book's
// basics/motiv03.cpp and basics/motiv11.cpp examples. Compile the SAME
// source with -std=c++03 (no move semantics) and -std=c++17 (with move
// semantics), optionally with -fno-elide-constructors to disable NRVO.

#include <iostream>
#include <cstring>
#include <cstdlib>
#include <new>

#define NIL 0  // C++03 has no nullptr

// ---------------------------------------------------------------------
// Global allocation instrumentation (counts heap allocations/frees)
// ---------------------------------------------------------------------
static long g_allocs = 0;
static long g_frees = 0;
static long g_bytes = 0;
static long g_str_copies = 0;
static long g_str_moves = 0;
static long g_vec_moves = 0;

void* operator new(std::size_t n)
{
    void* p = std::malloc(n ? n : 1);
    if (!p) throw std::bad_alloc();
    ++g_allocs;
    g_bytes += static_cast<long>(n);
    return p;
}

void operator delete(void* p) throw()
{
    if (p) {
        ++g_frees;
        std::free(p);
    }
}

void* operator new[](std::size_t n)
{
    void* p = std::malloc(n ? n : 1);
    if (!p) throw std::bad_alloc();
    ++g_allocs;
    g_bytes += static_cast<long>(n);
    return p;
}

void operator delete[](void* p) throw()
{
    if (p) {
        ++g_frees;
        std::free(p);
    }
}

struct Snapshot {
    long allocs, frees, bytes, copies, moves, vecMoves;
};

static Snapshot takeSnapshot()
{
    Snapshot s = {g_allocs, g_frees, g_bytes, g_str_copies, g_str_moves, g_vec_moves};
    return s;
}

// ---------------------------------------------------------------------
// Naive instrumented string (like the book's class string in 1.2)
// ---------------------------------------------------------------------
class TrackedString {
private:
    int len;
    char* data;
public:
    TrackedString(const char* s = "")
        : len(static_cast<int>(std::strlen(s))), data(new char[len + 1])
    {
        std::memcpy(data, s, static_cast<std::size_t>(len + 1));
    }

    // Copy constructor: full deep copy
    TrackedString(const TrackedString& s)
        : len(s.len), data(new char[s.len + 1])
    {
        std::memcpy(data, s.data, static_cast<std::size_t>(len + 1));
        ++g_str_copies;
    }

#if __cplusplus >= 201103L
    // Move constructor: steal the memory, leave the source valid (empty)
    TrackedString(TrackedString&& s) noexcept
        : len(s.len), data(s.data)
    {
        s.data = NIL;
        s.len = 0;
        ++g_str_moves;
    }
#endif

    ~TrackedString() { delete[] data; }

    const char* c_str() const { return data ? data : ""; }
    int size() const { return len; }
    bool empty() const { return len == 0; }

    TrackedString operator+(const TrackedString& rhs) const
    {
        char* buf = new char[static_cast<std::size_t>(len + rhs.len + 1)];
        std::memcpy(buf, data, static_cast<std::size_t>(len));
        std::memcpy(buf + len, rhs.data, static_cast<std::size_t>(rhs.len + 1));
        TrackedString result(buf);
        delete[] buf;
        return result;
    }
};

// ---------------------------------------------------------------------
// Naive instrumented vector with value semantics
// ---------------------------------------------------------------------
template <typename T>
class TrackedVector {
private:
    T* elems;
    int sz;
    int cap;

    void destroyAll()
    {
        for (int i = 0; i < sz; ++i) elems[i].~T();
        if (elems) ::operator delete(elems);
        elems = NIL;
        sz = 0;
        cap = 0;
    }
public:
    TrackedVector() : elems(NIL), sz(0), cap(0) {}
    ~TrackedVector() { destroyAll(); }

    void reserve(int n)
    {
        if (n <= cap) return;
        T* p = static_cast<T*>(::operator new(sizeof(T) * static_cast<std::size_t>(n)));
        for (int i = 0; i < sz; ++i) new (p + i) T(elems[i]);
        for (int i = 0; i < sz; ++i) elems[i].~T();
        if (elems) ::operator delete(elems);
        elems = p;
        cap = n;
    }

    // Pre-C++11: the only overload
    void push_back(const T& elem)
    {
        if (sz == cap) reserve(cap ? cap * 2 : 1);
        new (elems + sz) T(elem);
        ++sz;
    }

#if __cplusplus >= 201103L
    // Since C++11: overload for callers who no longer need elem's value
    void push_back(T&& elem)
    {
        if (sz == cap) reserve(cap ? cap * 2 : 1);
        new (elems + sz) T(static_cast<T&&>(elem));
        ++sz;
    }
#endif

    TrackedVector(const TrackedVector& other) : elems(NIL), sz(0), cap(0)
    {
        reserve(other.sz);
        for (int i = 0; i < other.sz; ++i) push_back(other.elems[i]);
    }

#if __cplusplus >= 201103L
    TrackedVector(TrackedVector&& other) noexcept
        : elems(other.elems), sz(other.sz), cap(other.cap)
    {
        other.elems = NIL;
        other.sz = 0;
        other.cap = 0;
        ++g_vec_moves;
    }

    TrackedVector& operator=(TrackedVector&& other) noexcept
    {
        if (this != &other) {
            destroyAll();
            elems = other.elems;
            sz = other.sz;
            cap = other.cap;
            other.elems = NIL;
            other.sz = 0;
            other.cap = 0;
            ++g_vec_moves;
        }
        return *this;
    }
#endif

    TrackedVector& operator=(const TrackedVector& other)
    {
        if (this != &other) {
            TrackedVector tmp(other);
            destroyAll();
            elems = tmp.elems;
            sz = tmp.sz;
            cap = tmp.cap;
            tmp.elems = NIL;
            tmp.sz = 0;
            tmp.cap = 0;
        }
        return *this;
    }

    int size() const { return sz; }
    const T& operator[](int i) const { return elems[i]; }
};

// ---------------------------------------------------------------------
// The book's example: createAndInsert() + assignment to v
// ---------------------------------------------------------------------
static TrackedVector<TrackedString> createAndInsert()
{
    TrackedVector<TrackedString> coll;
    coll.reserve(3);

    TrackedString s = "data";
    coll.push_back(s);              // insert string object: copy
    coll.push_back(s + s);          // insert temporary string
#if __cplusplus >= 201103L
    coll.push_back(std::move(s));   // "I no longer need the value of s"
#else
    coll.push_back(s);              // no std::move() before C++11
#endif
    return coll;
}

static void printCounters(const char* label, Snapshot before, Snapshot after)
{
    std::cout << label << "\n";
    std::cout << "  heap allocations : " << (after.allocs - before.allocs) << "\n";
    std::cout << "  heap frees       : " << (after.frees - before.frees) << "\n";
    std::cout << "  bytes allocated  : " << (after.bytes - before.bytes) << "\n";
    std::cout << "  string copies    : " << (after.copies - before.copies) << "\n";
    std::cout << "  string moves     : " << (after.moves - before.moves) << "\n";
    std::cout << "  vector moves     : " << (after.vecMoves - before.vecMoves) << "\n";
}

int main()
{
    // Warm up iostreams so their internal buffers do not distort counts.
    std::cout << "=== Chapter 1 live demo: createAndInsert() ===\n" << std::flush;

#if __cplusplus >= 201103L
    std::cout << "Mode: C++11+ (move semantics enabled";
#else
    std::cout << "Mode: C++03 (before move semantics";
#endif
#ifdef NO_ELIDE
    std::cout << ", NRVO disabled (-fno-elide-constructors)";
#else
    std::cout << ", NRVO available";
#endif
    std::cout << ")\n\n" << std::flush;

    Snapshot before = takeSnapshot();
    {
        TrackedVector<TrackedString> v;
        v = createAndInsert();
        std::cout << "Result: v.size() = " << v.size()
                  << ", v[0] = \"" << v[0].c_str() << "\""
                  << ", v[1] = \"" << v[1].c_str() << "\""
                  << ", v[2] = \"" << v[2].c_str() << "\"\n" << std::flush;
    }
    Snapshot after = takeSnapshot();
    printCounters("Counts for the whole createAndInsert() + assignment scenario:", before, after);

    // Small demonstrations of the remaining Chapter 1 rules
    std::cout << "\n=== Extra Chapter 1 checks ===\n";
    {
        Snapshot b = takeSnapshot();
        TrackedString a = "data";
        TrackedString bcopy = a;                   // copy
        std::cout << "copy: bcopy = \"" << bcopy.c_str() << "\"\n";
#if __cplusplus >= 201103L
        TrackedString c = std::move(bcopy);        // move: steal memory
        std::cout << "move: c = \"" << c.c_str() << "\", moved-from bcopy is valid, "
                  << (bcopy.empty() ? "empty here" : "unspecified value") << "\n";

        const TrackedString k = "const data";
        TrackedString d = std::move(k);            // const => copy fallback
        std::cout << "std::move(const): d = \"" << d.c_str() << "\" (copied, not moved)\n";
#else
        (void)a;
#endif
        Snapshot a2 = takeSnapshot();
        std::cout << "  copies=" << (a2.copies - b.copies)
                  << ", moves=" << (a2.moves - b.moves) << "\n";
    }

#if __cplusplus >= 201103L
    {
        TrackedVector<int> iv;
        int x = 42;
        iv.push_back(std::move(x));   // compiles, no effect for int
        std::cout << "std::move(int): x = " << x << ", iv[0] = " << iv[0] << " (plain copy)\n";
    }
#endif

    return 0;
}
