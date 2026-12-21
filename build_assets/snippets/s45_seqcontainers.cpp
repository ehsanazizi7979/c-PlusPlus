// s45_seqcontainers.cpp — Ch.15 §15.4 Sequence Containers & §15.5 Iterators (Lafore pp. 743–762)
// vector, list, deque — and iterators as the interface that lets ONE
// algorithm work on ALL of them (pp. 753-755).
#include <algorithm>
#include <deque>
#include <iostream>
#include <list>
#include <vector>
using namespace std;

// "iterators as an interface" (p. 753): works for ANY sequence container
template <class It>
void show(It first, It last, const char* label) {
    cout << "  " << label << ":";
    for (; first != last; ++first) cout << " " << *first;
    cout << "\n";
}

int main() {
    cout << "=== vector — contiguous, random access, fast push_back ===" << "\n";
    vector<int> vec;
    for (int i = 5; i >= 1; i--) vec.push_back(i * 10);   // 50 40 30 20 10
    show(vec.begin(), vec.end(), "raw      ");
    sort(vec.begin(), vec.end());                         // needs random access
    show(vec.begin(), vec.end(), "sorted   ");
    cout << "  vec[2] direct access = " << vec[2] << "\n";         // 30

    cout << "=== list — doubly linked, fast splice, no [] ===" << "\n";
    list<int> lst;
    lst.push_back(2);
    lst.push_back(4);
    lst.push_back(6);
    list<int>::iterator it = lst.begin();
    ++it;                                                  // points at 4
    lst.insert(it, 3);                                     // 2 3 4 6
    show(lst.begin(), lst.end(), "list     ");
    // list::sort exists (merge sort) — vector's sort can't work here
    lst.sort();
    show(lst.begin(), lst.end(), "lst.sort ");

    cout << "=== deque — push at BOTH ends (p. 750) ===" << "\n";
    deque<int> dq;
    dq.push_back(30);
    dq.push_back(40);
    dq.push_front(20);
    dq.push_front(10);
    show(dq.begin(), dq.end(), "deque    ");                  // 10 20 30 40

    cout << "=== ONE algorithm, THREE containers (p. 755) ===" << "\n";
    reverse(vec.begin(), vec.end());
    show(vec.begin(), vec.end(), "reverse v");
    reverse(dq.begin(), dq.end());
    show(dq.begin(), dq.end(), "reverse d");
    reverse(lst.begin(), lst.end());
    show(lst.begin(), lst.end(), "reverse l");

    cout << "=== iterators as smart pointers (p. 752) ===" << "\n";
    vector<int>::iterator vi = vec.begin();
    cout << "  *vi = " << *vi << "   *(vi+2) = " << *(vi + 2) << "\n";

    cout << "=== matching algorithms with containers (p. 755) ===" << "\n";
    cout << "  find on list  -> " << *find(lst.begin(), lst.end(), 30) << "\n";
    cout << "  count on deque-> " << count(dq.begin(), dq.end(), 10) << "\n";
    return 0;
}
