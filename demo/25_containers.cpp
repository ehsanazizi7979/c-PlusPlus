// Demo 25: Standard Library Containers (Chapter 18)
// A tour of the container families with deterministic output: vector
// (insert/erase/capacity), deque, list (sort/unique/remove), forward_list
// (splice_after), array + span, the three adapters (queue, priority_queue,
// stack), map/multimap/set with lookup and equal_range, unordered_map
// bucket stats, and bitset bitwise operations. g++ -std=c++20.
#include <array>
#include <bitset>
#include <deque>
#include <forward_list>
#include <iostream>
#include <list>
#include <map>
#include <queue>
#include <set>
#include <span>
#include <stack>
#include <string>
#include <unordered_map>
#include <vector>
using namespace std;

void printSpan(span<const int> values)
{
    for (const auto& value : values) { cout << value << " "; }
    cout << endl;
}

int main()
{
    // vector: the default container
    vector<int> values { 1, 2, 3, 5 };
    values.insert(cbegin(values) + 3, 4);          // fix the gap
    values.insert(values.end(), { 6, 7 });         // book's C++23: values.append_range({6, 7})
    values.erase(cbegin(values) + 1, cbegin(values) + 3);
    cout << "vector: ";
    for (int v : values) { cout << v << " "; }
    cout << "| size " << values.size() << " capacity " << values.capacity() << endl;

    // deque: fast insert/remove at both ends
    deque<int> dq { 2, 3 };
    dq.push_front(1);
    dq.push_back(4);
    cout << "deque: " << dq.front() << ".." << dq.back() << " size " << dq.size() << endl;

    // list: special member algorithms
    list<string> words { "bathos", "aardvark", "bathos", "balderdash", "aardvark" };
    words.sort();
    words.unique();
    words.remove("balderdash");
    cout << "list:";
    for (const auto& w : words) { cout << " " << w; }
    cout << endl;

    // forward_list: before_begin() and splice_after()
    forward_list<int> list1 { 5, 6 };
    forward_list<int> list2 { 1, 2 };
    list1.splice_after(list1.before_begin(), list2);
    list1.push_front(0);
    cout << "forward_list: ";
    for (int v : list1) { cout << v << " "; }
    cout << endl;

    // array + span: one print function for them all
    array<int, 3> arr { 9, 8, 7 };
    int carr[] { 4, 5, 6 };
    cout << "array+span: ";
    printSpan(arr);
    printSpan(span<const int> { carr }.first(2));

    // queue: FIFO network packet buffer
    queue<int> packets;
    for (int i = 1; i <= 3; ++i) { packets.push(i); }
    cout << "queue pops:";
    while (!packets.empty()) { cout << " " << packets.front(); packets.pop(); }
    cout << endl;

    // priority_queue: highest priority first (max-heap)
    priority_queue<int> errors;
    errors.push(1); errors.push(10); errors.push(3);
    cout << "priority_queue tops:";
    while (!errors.empty()) { cout << " " << errors.top(); errors.pop(); }
    cout << endl;

    // stack: LIFO
    stack<int> recent;
    recent.push(1); recent.push(2); recent.push(3);
    cout << "stack pops:";
    while (!recent.empty()) { cout << " " << recent.top(); recent.pop(); }
    cout << endl;

    // map: sorted key/value pairs
    map<string, int> ages;
    ages.insert({ "Marc G.", 12 });
    ages["Warren B."] = 34;
    ages["Peter V.W."] = 56;
    cout << "map:";
    for (const auto& [name, age] : ages) { cout << " " << name << "=" << age; }
    cout << endl;
    if (auto it { ages.find("Marc G.") }; it != end(ages)) {
        cout << "found Marc G. with age " << it->second << endl;
    }
    ages.erase("Marc G.");
    cout << "map contains Marc G.: " << boolalpha << ages.contains("Marc G.") << endl;

    // multimap: multiple values per key via equal_range()
    multimap<string, string> buddies;
    buddies.insert({ "Harry", "Ron" });
    buddies.insert({ "Harry", "Hermione" });
    buddies.insert({ "Hagrid", "Harry" });
    auto [begin, end] { buddies.equal_range("Harry") };
    cout << "Harry's buddies:";
    for (auto iter { begin }; iter != end; ++iter) { cout << " " << iter->second; }
    cout << endl;

    // set: sorted unique elements
    set<string> acl { "mgregoire", "pvw", "mgregoire" };
    cout << "set:";
    for (const auto& user : acl) { cout << " " << user; }
    cout << " | size " << acl.size() << endl;

    // unordered_map: hash table with bucket statistics
    unordered_map<string, string> phoneBook {
        { "Marc G.", "123-456789" }, { "Scott K.", "654-987321" } };
    cout << "unordered_map has " << phoneBook.bucket_count() << " buckets, "
         << phoneBook.size() << " entries" << endl;

    // bitset: fixed-size bit sequence with bitwise operators
    bitset<10> bitsOne { string { "0011001100" } };
    bitset<10> bitsTwo { string { "0000111100" } };
    auto bitsThree { bitsOne & bitsTwo };
    bitsThree <<= 4;
    cout << "bitset: " << bitsThree.to_string() << endl;
    return 0;
}
