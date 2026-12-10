// Appendix A - "Beyond Effective C++": Effective STL, Containers and
// vector/string groups (Items 1, 14, 17): choose containers with care,
// reserve to avoid reallocations, trim excess capacity with the swap trick.
// Original re-implementation with measurable behaviour.
#include <algorithm>
#include <chrono>
#include <deque>
#include <iostream>
#include <list>
#include <string>
#include <vector>

using Clock = std::chrono::steady_clock;

template <typename F>
double ms(F f) {
    auto t0 = Clock::now();
    f();
    return std::chrono::duration<double, std::milli>(Clock::now() - t0).count();
}

int main() {
    const int N = 200000;

    std::cout << "Item 1 - choose your containers with care (build + traverse "
              << N << " ints):\n";
    double tv = ms([] { std::vector<int> v; for (int i = 0; i < 200000; ++i) v.push_back(i);
                        volatile long s = 0; for (int x : v) s += x; (void)s; });
    double td = ms([] { std::deque<int> d;  for (int i = 0; i < 200000; ++i) d.push_back(i);
                        volatile long s = 0; for (int x : d) s += x; (void)s; });
    double tl = ms([] { std::list<int> l;   for (int i = 0; i < 200000; ++i) l.push_back(i);
                        volatile long s = 0; for (int x : l) s += x; (void)s; });
    std::cout << "    vector: " << tv << " ms   deque: " << td
              << " ms   list: " << tl << " ms\n";
    std::cout << "    contiguous memory wins the traversal; list pays per-node\n"
                 "    allocation. 'Container-independent code' is an illusion.\n";

    std::cout << "Item 14 - reserve avoids reallocations:\n";
    std::vector<int> grow;
    int reallocs = 0; size_t cap = 0;
    for (int i = 0; i < N; ++i) {
        if (grow.capacity() != cap) { cap = grow.capacity(); ++reallocs; }
        grow.push_back(i);
    }
    std::cout << "    without reserve: " << reallocs
              << " reallocations, final capacity " << grow.capacity() << "\n";
    std::vector<int> pre; pre.reserve(N);
    int reallocs2 = 0; size_t cap2 = 0;
    for (int i = 0; i < N; ++i) {
        if (pre.capacity() != cap2) { cap2 = pre.capacity(); ++reallocs2; }
        pre.push_back(i);
    }
    std::cout << "    with reserve(N): " << reallocs2
              << " reallocations, final capacity " << pre.capacity() << "\n";

    std::cout << "Item 17 - the swap trick trims excess capacity:\n";
    std::vector<int> big; big.reserve(1 << 20);
    for (int i = 0; i < 8; ++i) big.push_back(i);
    std::cout << "    before: size " << big.size() << ", capacity " << big.capacity() << "\n";
    std::vector<int>(big).swap(big);           // copy only what is used, swap guts
    std::cout << "    after : size " << big.size() << ", capacity " << big.capacity() << "\n";
    std::string s; s.reserve(4096); s = "trim me";
    std::string(s).swap(s);                    // works for string too
    std::cout << "    string trimmed to capacity " << s.capacity() << "\n";

    std::cout << "container choice is a design decision: measure, then pick.\n";
}
