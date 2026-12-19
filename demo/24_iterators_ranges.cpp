// Demo 24: Understanding Iterators and the Ranges Library (Chapter 17)
// A tour of the iterator toolbox and lazy range pipelines: explicit
// iteration with distance(), ostream_iterator + back_inserter, reverse
// iterators, move iterators, ranges::sort with a projection, and views
// pipelines (iota/filter/transform/take) -- deterministic output.
// g++ -std=c++20.
#include <algorithm>
#include <iostream>
#include <iterator>
#include <ranges>
#include <string>
#include <vector>
using namespace std;

class Person
{
public:
    explicit Person(string first, string last)
        : m_firstName { move(first) }, m_lastName { move(last) } { }
    const string& getFirstName() const { return m_firstName; }
    const string& getLastName() const { return m_lastName; }
private:
    string m_firstName;
    string m_lastName;
};

class MoveableClass
{
public:
    MoveableClass() = default;
    MoveableClass(const MoveableClass&) { cout << "copy" << endl; }
    MoveableClass(MoveableClass&&) noexcept { cout << "move" << endl; }
};

int main()
{
    // Iterators as glorified pointers: iterate, find, measure with distance()
    vector values { 11, 22, 33, 44, 22, 11 };
    cout << "values:";
    for (auto iter { cbegin(values) }; iter != cend(values); ++iter) {
        cout << " " << *iter;
    }
    cout << endl;
    auto found { find(cbegin(values), cend(values), 22) };
    if (found != cend(values)) {
        cout << "first 22 at position " << distance(cbegin(values), found) << endl;
    }

    // ostream_iterator: print with a single algorithm call
    cout << "ostream_iterator: ";
    copy(cbegin(values), cend(values), ostream_iterator<int> { cout, " " });
    cout << endl;

    // back_inserter: insert, not overwrite -- no pre-sizing needed
    vector<int> doubled;
    copy(cbegin(values), cend(values), back_inserter(doubled));
    cout << "back_inserter copied " << doubled.size() << " elements" << endl;

    // reverse_iterator: find the LAST 22 by searching backward
    auto last { find(crbegin(values), crend(values), 22) };
    if (last != crend(values)) {
        cout << "last 22 at position "
             << distance(cbegin(values), prev(last.base())) << endl;
    }

    // move_iterator: move instead of copy
    vector<MoveableClass> source(2);
    cout << "constructing from move iterators:" << endl;
    vector<MoveableClass> target { make_move_iterator(begin(source)),
                                   make_move_iterator(end(source)) };

    // Constrained algorithm + projection: sort persons by first name
    vector persons { Person {"John", "White"}, Person {"Chris", "Blue"},
                     Person {"Anna", "Green"} };
    ranges::sort(persons, {}, &Person::getFirstName);
    cout << "sorted by first name:";
    for (const auto& person : persons) { cout << " " << person.getFirstName(); }
    cout << endl;

    // Lazy view pipeline: an infinite iota, filtered, transformed, truncated
    auto result { views::iota(10)
        | views::filter([](const auto& value) { return value % 2 == 0; })
        | views::transform([](const auto& value) { return value * 2; })
        | views::take(5) };
    cout << "iota|filter|transform|take: ";
    for (auto value : result) { cout << value << " "; }
    cout << endl;

    // split a string into words (lazy subranges)
    string lorem { "Lorem ipsum dolor sit amet" };
    cout << "words:";
    for (auto word : lorem | views::split(' ')) {
        cout << " " << string_view { word.begin(), word.end() };
    }
    cout << endl;
    return 0;
}
