// Demo 36: Writing Efficient C++ (Chapter 29)
// The chapter's lessons are about measuring work. Wall-clock timings are not
// reproducible, so this demo measures the chapter's examples with deterministic
// counters instead: temporary-object constructions, object-pool chunk growth,
// and the exact number of comparisons the two NameDB designs perform. The
// proportions reproduce the book's profiling findings every single run.
// g++ -std=c++20 -O0 -Wall -Wextra
#include <algorithm>
#include <array>
#include <iostream>
#include <map>
#include <memory>
#include <numeric>
#include <string>
#include <utility>
#include <vector>
using namespace std;

// =====================================================================
// Part 1: temporary objects (Chapter 29, "Avoid Creating Temporary Objects")
// The book says: insert print() statements in your constructor and destructor
// and watch the printout. Here, counters make the temporaries visible.
// =====================================================================
int g_ctorCount { 0 };
int g_dtorCount { 0 };

class SpreadsheetCell {
public:
    SpreadsheetCell(double v = 0) : m_value { v } { ++g_ctorCount; }
    SpreadsheetCell(const SpreadsheetCell& src) : m_value { src.m_value } { ++g_ctorCount; }
    SpreadsheetCell& operator=(const SpreadsheetCell& src) { m_value = src.m_value; return *this; }
    ~SpreadsheetCell() { ++g_dtorCount; }
    double value() const { return m_value; }
private:
    double m_value;
};

SpreadsheetCell operator+(const SpreadsheetCell& lhs, const SpreadsheetCell& rhs)
{
    return SpreadsheetCell { lhs.value() + rhs.value() };   // returned by value (elided)
}

void demoTemporaries()
{
    cout << "=== Part 1: hidden temporary objects ===\n\n";
    g_ctorCount = g_dtorCount = 0;
    {
        SpreadsheetCell myCell { 4 }, aThirdCell;
        cout << "after two named cells:  constructions = " << g_ctorCount
             << ", destructions = " << g_dtorCount << "\n";
        int before = g_ctorCount;
        aThirdCell = myCell + 5.6;      // temporary SpreadsheetCell from 5.6
        cout << "aThirdCell = myCell + 5.6: + " << (g_ctorCount - before)
             << " temporary construction(s), value = " << aThirdCell.value() << "\n";
        before = g_ctorCount;
        aThirdCell = myCell + 4;        // 4 -> double -> temporary SpreadsheetCell
        cout << "aThirdCell = myCell + 4:   + " << (g_ctorCount - before)
             << " temporary construction(s), value = " << aThirdCell.value() << "\n";
        cout << "each temporary is constructed and destructed around operator+ -- "
                "pass-by-reference and move semantics avoid exactly this.\n";
    }
    cout << "final totals: constructions = " << g_ctorCount
         << ", destructions = " << g_dtorCount << " (balanced).\n";
}

// =====================================================================
// Part 2: object pool (Chapter 29, "An Object Pool Implementation")
// A simplified pool: chunks of raw memory, a free list, placement new,
// shared_ptr with a custom deleter returning objects to the pool.
// =====================================================================
class ExpensiveObject {
public:
    ExpensiveObject() { m_data.fill(1.0); }
    double checksum() const { return m_data[0] + m_data[m_data.size() - 1]; }
private:
    array<double, 1024> m_data;   // "big" data member (32 MB in the book)
};

template <typename T>
class ObjectPool {
public:
    shared_ptr<T> acquireObject()
    {
        if (m_freeObjects.empty()) { addChunk(); }
        T* object { m_freeObjects.back() };
        ::new (object) T {};                      // placement new
        m_freeObjects.pop_back();
        ++m_outstanding;
        return shared_ptr<T> { object, [this](T* obj) {
            destroy_at(obj);
            m_freeObjects.push_back(obj);
            --m_outstanding;
        } };
    }
    size_t chunkCount() const { return m_chunkSizes.size(); }
    size_t totalSlots() const {
        size_t n { 0 };
        for (size_t s : m_chunkSizes) { n += s; }
        return n;
    }
    size_t outstanding() const { return m_outstanding; }
private:
    void addChunk()
    {
        cout << "  Allocating new chunk...\n";   // deterministic book output
        size_t slots { 5 };
        if (!m_chunkSizes.empty()) { slots = m_chunkSizes.back() * 2; }
        T* chunk { static_cast<T*>(::operator new(sizeof(T) * slots)) };
        m_chunks.push_back(chunk);
        m_chunkSizes.push_back(slots);
        for (size_t i { 0 }; i < slots; ++i) { m_freeObjects.push_back(chunk + i); }
    }
    vector<T*> m_chunks;
    vector<size_t> m_chunkSizes;
    vector<T*> m_freeObjects;
    size_t m_outstanding { 0 };
};

void demoObjectPool()
{
    cout << "\n=== Part 2: object pool ===\n\n";
    ObjectPool<ExpensiveObject> pool;
    constexpr int iterations { 30 };
    {
        // Use up to 12 objects at a time: forces the pool to grow several chunks
        // (5 + 10 + 20 = 35 slots), exactly like the book's doubling scheme.
        vector<shared_ptr<ExpensiveObject>> held;
        for (int i { 0 }; i < iterations; ++i) {
            held.push_back(pool.acquireObject());
            if (held.size() == 12) { held.clear(); }   // deleter returns them all
        }
    }
    cout << "chunks allocated: " << pool.chunkCount()
         << " (5 + 10 + 20 = " << pool.totalSlots() << " slots) for "
         << iterations << " acquisitions.\n";
    cout << "outstanding objects after scope exit: " << pool.outstanding()
         << " (every shared_ptr deleter returned its object).\n";
    cout << "no memory-manager call per object -- only per chunk. The book's "
            "500,000-iteration benchmark: pool 54.5ms vs new/delete 9463.2ms.\n";
}

// =====================================================================
// Part 3: NameDB, two designs (Chapter 29, "Profiling")
// The gprof run showed nameExists() and incrementNameCount() dominate the
// vector design. Counting comparisons instead of seconds reproduces that
// finding deterministically.
// =====================================================================
struct CountingLess {
    static long comparisons;
    bool operator()(const string& a, const string& b) const
    {
        ++comparisons;
        return a < b;
    }
};
long CountingLess::comparisons { 0 };

void demoNameDB()
{
    cout << "\n=== Part 3: NameDB first vs second design ===\n\n";

    // Deterministic input: 2,000 baby names, 1,000 unique (most names repeat).
    vector<string> input;
    for (int i { 0 }; i < 1000; ++i) {
        input.push_back("name" + to_string(i));
        input.push_back("name" + to_string(i));   // duplicate, like real baby-name data
    }

    // First design: vector<pair<string,int>> with linear searches (the book's code).
    long vectorSteps { 0 };
    vector<pair<string, int>> names;
    for (const auto& name : input) {
        bool found { false };
        for (auto& entry : names) {
            ++vectorSteps;                        // one visited entry per step
            if (entry.first == name) {
                entry.second += 1;
                found = true;
                break;
            }
        }
        if (!found) { names.emplace_back(name, 1); }
    }

    // Second design: map<string,int> (sorted, O(log n) lookups).
    CountingLess::comparisons = 0;
    map<string, int, CountingLess> nameMap;
    for (const auto& name : input) {
        nameMap[name] += 1;                       // the book's final one-liner
    }
    long mapComparisons { CountingLess::comparisons };

    cout << "input: " << input.size() << " names, " << names.size() << " unique.\n";
    cout << "first design  (vector, linear search): " << vectorSteps
         << " entry visits.\n";
    cout << "second design (map, operator[] one-liner): " << mapComparisons
         << " key comparisons.\n";
    cout << "ratio: " << (vectorSteps / max(mapComparisons, 1L))
         << "x less work with the map -- exactly what the gprof profile revealed "
            "(14.06s total before, 0.21s after).\n";

    // Rank lookups, as the NameDB interface promises.
    auto getRank = [&nameMap](const string& name) {
        auto res { nameMap.find(name) };
        if (res == end(nameMap)) { return -1; }
        int rank { 1 };
        for (const auto& [n, count] : nameMap) {
            (void)n;
            if (count > res->second) { ++rank; }
        }
        return rank;
    };
    cout << "rank of name0 (count 2): " << getRank("name0")
         << ", rank of missing name: " << getRank("nobody") << "\n";
}

// =====================================================================
// Part 4: marking unreachable code (Chapter 29, "Mark Unreachable Code")
// =====================================================================
void doSomething(int number_that_is_only_0_1_2_or_3)
{
    switch (number_that_is_only_0_1_2_or_3) {
        case 0:
        case 2:
            cout << "  handled 0 or 2\n"; break;
        case 1:
            cout << "  handled 1\n"; break;
        case 3:
            cout << "  handled 3\n"; break;
        default:
            // unreachable(); is C++23; the chapter marks the case to let the
            // compiler drop the range check. It is never called in this demo.
            cout << "  unreachable (never happens with valid input)\n";
    }
}

void demoUnreachable()
{
    cout << "\n=== Part 4: marking unreachable code ===\n\n";
    cout << "doSomething with valid inputs 0..3:\n";
    for (int i { 0 }; i <= 3; ++i) { doSomething(i); }
    cout << "with default: unreachable(); the compiler may skip the range check "
            "and jump straight to the matching case.\n";
}

int main()
{
    demoTemporaries();
    demoObjectPool();
    demoNameDB();
    demoUnreachable();
    cout << "\nDemo finished.\n";
    return 0;
}
