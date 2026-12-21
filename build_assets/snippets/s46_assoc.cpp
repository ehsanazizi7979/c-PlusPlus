// s46_assoc.cpp — Ch.15 §15.6 Associative Containers & §15.8 Function Objects (Lafore pp. 771–794)
// set / multiset / map keep elements SORTED BY KEY — plus storing
// user-defined objects and function objects modifying container behavior.
#include <functional>
#include <iostream>
#include <map>
#include <set>
using namespace std;

struct Person {
    string name;
    int age;
    Person(string n, int a) : name(n), age(a) {}
    bool operator<(const Person& r) const {   // set needs an ordering (p. 778)
        return age < r.age;                   // sort people by age
    }
};

int main() {
    cout << "=== set — unique keys, always sorted (p. 771) ===" << "\n";
    set<int> s;
    int raw[] = { 40, 10, 30, 10, 20 };
    for (int i = 0; i < 5; i++) s.insert(raw[i]);
    cout << "  after 5 inserts (two 10s):";
    for (set<int>::iterator i = s.begin(); i != s.end(); ++i) cout << " " << *i;
    cout << "\n";      // 10 20 30 40  — duplicate rejected, order kept
    cout << "  s.count(10) = " << s.count(10) << "   s.count(99) = "
         << s.count(99) << "\n";                                 // 1, 0

    cout << "=== multiset — sorted, duplicates allowed ===" << "\n";
    multiset<int> ms;
    for (int i = 0; i < 5; i++) ms.insert(raw[i]);
    cout << "  size after 5 inserts = " << ms.size() << "\n";     // 5

    cout << "=== map — key -> value, sorted by key (p. 775) ===" << "\n";
    map<string, int> scores;
    scores["Alice"] = 91;
    scores["Bob"] = 84;
    scores["Carol"] = 88;
    scores["Bob"] = 86;              // assignment, not a second entry
    cout << "  Bob -> " << scores["Bob"] << "\n";                 // 86
    cout << "  keys in order:";
    for (map<string, int>::iterator i = scores.begin(); i != scores.end(); ++i)
        cout << " " << i->first;
    cout << "\n";      // Alice Bob Carol  (sorted!)

    cout << "=== multimap — one key, many values ===" << "\n";
    multimap<string, string> tags;
    tags.insert(make_pair("stl", "vector"));
    tags.insert(make_pair("stl", "set"));
    tags.insert(make_pair("io", "fstream"));
    cout << "  stl tags: " << tags.count("stl") << "  ("
         << tags.find("stl")->second << ", ...)\n";               // 2

    cout << "=== a set of person objects (p. 778) ===" << "\n";
    set<Person> people;
    people.insert(Person("Alice", 30));
    people.insert(Person("Bob", 25));
    people.insert(Person("Carol", 35));
    for (set<Person>::iterator i = people.begin(); i != people.end(); ++i)
        cout << "  " << i->name << " (" << i->age << ")";         // sorted by age
    cout << "\n";

    cout << "=== function objects modify container behavior (p. 794) ===" << "\n";
    set<int, greater<int> > desc;      // predefined functor flips order
    for (int i = 0; i < 5; i++) desc.insert(raw[i]);
    cout << "  set<int, greater<int>>:";
    for (set<int, greater<int> >::iterator i = desc.begin(); i != desc.end(); ++i)
        cout << " " << *i;
    cout << "\n";      // 40 30 20 10
    return 0;
}
