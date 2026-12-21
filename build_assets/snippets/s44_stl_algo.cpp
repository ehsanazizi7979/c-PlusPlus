// s44_stl_algo.cpp — Ch.15 §15.2 Algorithms & §15.3 Function Objects (Lafore pp. 732–742)
// The algorithm layer of the STL: find, count, sort, search, merge,
// for_each, transform — driven by function objects.
#include <algorithm>
#include <functional>
#include <iostream>
#include <vector>
using namespace std;

struct Person {
    string name;
    int age;
    Person(string n, int a) : name(n), age(a) {}
};

// a function object YOU write (p. 789): keeps state between calls
struct AccumAge {
    int total;
    AccumAge() : total(0) {}
    void operator()(const Person& p) { total += p.age; }
};

int main() {
    vector<int> v;
    int raw[] = { 42, 7, 19, 3, 88, 19, 7 };
    v.assign(raw, raw + 7);

    cout << "=== find / count (pp. 735-736) ===" << "\n";
    vector<int>::iterator f = find(v.begin(), v.end(), 19);
    cout << "  find(19)  -> offset " << (f - v.begin()) << "\n";        // 2
    cout << "  count(19) -> " << count(v.begin(), v.end(), 19) << "\n"; // 2
    cout << "  count(99) -> " << count(v.begin(), v.end(), 99) << "\n"; // 0

    cout << "=== sort (p. 737) ===" << "\n";
    sort(v.begin(), v.end());
    cout << "  sorted:";
    for (size_t i = 0; i < v.size(); i++) cout << " " << v[i];
    cout << "\n";   // 3 7 7 19 19 42 88

    cout << "=== binary search on sorted range (p. 737) ===" << "\n";
    cout << "  binary_search(19) -> " << boolalpha
         << binary_search(v.begin(), v.end(), 19) << "\n";              // true
    cout << "  binary_search(20) -> "
         << binary_search(v.begin(), v.end(), 20) << "\n";              // false

    cout << "=== merge two sorted ranges (p. 738) ===" << "\n";
    int a1[] = { 1, 4, 9 }, a2[] = { 2, 5, 7 };
    int out[6];
    merge(a1, a1 + 3, a2, a2 + 3, out);
    cout << "  merged:";
    for (int i = 0; i < 6; i++) cout << " " << out[i];
    cout << "\n";   // 1 2 4 5 7 9

    cout << "=== for_each + predefined function objects (pp. 739-742) ===" << "\n";
    vector<Person> people;
    people.push_back(Person("Alice", 30));
    people.push_back(Person("Bob", 25));
    people.push_back(Person("Carol", 35));

    for_each(people.begin(), people.end(), AccumAge());   // stateless use
    AccumAge acc;   // stateful functor (p. 789): for_each RETURNS it
    acc = for_each(people.begin(), people.end(), acc);    // assign the copy back
    cout << "  total age (your functor) = " << acc.total << "\n";       // 90

    cout << "=== transform: apply a function into a result (p. 742) ===" << "\n";
    vector<int> ages;
    transform(people.begin(), people.end(), back_inserter(ages),
              mem_fn(&Person::age));
    cout << "  ages:";
    for (size_t i = 0; i < ages.size(); i++) cout << " " << ages[i];
    cout << "\n";   // 30 25 35

    vector<int> doubled(v.size());
    transform(v.begin(), v.end(), doubled.begin(), negate<int>());
    cout << "  negate<int>() over sorted v:";
    for (size_t i = 0; i < doubled.size(); i++) cout << " " << doubled[i];
    cout << "\n";
    return 0;
}
