// Demo 20: Mastering Standard Library Algorithms
// Adapted from Chapter 20 of Professional C++ (6th edition).
// C++20-safe on g++ 12: no <execution> parallel policies (need TBB), no C++23
// constrained-only algorithms (contains/fold) -- the HTML keeps the book code.
#include <algorithm>
#include <functional>
#include <iostream>
#include <iterator>
#include <list>
#include <map>
#include <numeric>
#include <random>
#include <ranges>
#include <string>
#include <vector>
using namespace std;

template <typename Container>
    requires requires(Container& c, int i) { c.push_back(i); }
void populateContainer(Container& cont, initializer_list<int> values)
{
    for (int value : values) { cont.push_back(value); }
}

template <typename Iterator>
void dumpRange(string_view message, Iterator begin, Iterator end)
{
    cout << message;
    for (auto iter { begin }; iter != end; ++iter) { cout << ' ' << *iter; }
    cout << endl;
}

int main()
{
    cout << "== find / find_if ==" << endl;
    vector<int> myVector;
    populateContainer(myVector, { 3, 4, 5, 6, 0 });
    auto endIt { cend(myVector) };
    for (int number : { 5, 8 }) {
        if (auto it { find(cbegin(myVector), endIt, number) }; it == endIt) {
            cout << "Could not find " << number << endl;
        } else {
            cout << "Found " << *it << endl;
        }
    }
    auto perfectScore { [](int num) { return num >= 100; } };
    vector<int> scores { 55, 99, 100, 42 };
    auto it { find_if(cbegin(scores), cend(scores), perfectScore) };
    if (it != cend(scores)) { cout << "Found a \"perfect\" score of " << *it << endl; }

    cout << "\n== accumulate ==" << endl;
    vector<int> values;
    populateContainer(values, { 1, 2, 3, 4, 5, 6, 7, 8, 9 });
    double sum { accumulate(cbegin(values), cend(values), 0.0) };
    cout << "arithmetic mean = " << sum / values.size() << endl;
    int mult { accumulate(cbegin(values), cend(values), 1, multiplies<>{}) };
    cout << "product = " << mult << endl;

    cout << "\n== search algorithms ==" << endl;
    vector<int> haystack { 5, 6, 9, 8, 8, 3 };
    auto beginIter { cbegin(haystack) };
    auto endIter { cend(haystack) };
    auto it2 { find_if_not(beginIter, endIter, [](int i) { return i < 8; }) };
    if (it2 != endIter) { cout << "First element not < 8 is " << *it2 << endl; }
    it2 = adjacent_find(beginIter, endIter);
    if (it2 != endIter) {
        cout << "Found two consecutive equal elements with value " << *it2 << endl;
    }
    vector<int> targets { 8, 9 };
    it2 = find_first_of(beginIter, endIter, cbegin(targets), cend(targets));
    if (it2 != endIter) { cout << "Found one of 8 or 9: " << *it2 << endl; }
    vector<int> sub { 8, 3 };
    it2 = search(beginIter, endIter, cbegin(sub), cend(sub));
    if (it2 != endIter) { cout << "Found subsequence {8,3}" << endl; }
    it2 = search_n(beginIter, endIter, 2, 8);
    if (it2 != endIter) { cout << "Found two consecutive 8s" << endl; }

    cout << "\n== specialized searchers ==" << endl;
    string text { "This is the haystack to search a needle in." };
    string toSearchFor { "needle" };
    boyer_moore_searcher searcher { cbegin(toSearchFor), cend(toSearchFor) };
    auto foundNeedle { search(cbegin(text), cend(text), searcher) };
    cout << (foundNeedle != cend(text) ? "Found the needle." : "Needle not found.") << endl;

    cout << "\n== comparison algorithms ==" << endl;
    vector<int> vecA { 1, 2, 3 };
    list<int> lstB { 1, 2, 3 };
    cout << boolalpha;
    cout << "equal: " << equal(cbegin(vecA), cend(vecA), cbegin(lstB), cend(lstB)) << endl;
    list<int> lstC { 1, 2, 4 };
    auto miss { mismatch(cbegin(vecA), cend(vecA), cbegin(lstC), cend(lstC)) };
    cout << "mismatch at offset " << distance(cbegin(vecA), miss.first) << endl;
    cout << "lexicographical_compare(A, C): "
         << lexicographical_compare(cbegin(vecA), cend(vecA), cbegin(lstC), cend(lstC)) << endl;
    cout << "all_of/any_of/none_of: "
         << all_of(cbegin(vecA), cend(vecA), [](int i) { return i > 0; }) << ' '
         << any_of(cbegin(vecA), cend(vecA), [](int i) { return i > 2; }) << ' '
         << none_of(cbegin(vecA), cend(vecA), [](int i) { return i < 0; }) << endl;

    cout << "\n== counting algorithms ==" << endl;
    int value { 3 };
    auto tally { count_if(cbegin(values), cend(values), [value](int i) { return i > value; }) };
    cout << "Found " << tally << " values > " << value << "." << endl;

    cout << "\n== generate / transform ==" << endl;
    vector<int> powers(6);
    int start { 1 };
    generate(begin(powers), end(powers), [&start] { start *= 2; return start; });
    cout << "powers of 2:"; for (int p : powers) { cout << ' ' << p; } cout << endl;
    vector<int> shifted(begin(values), begin(values) + 3);
    transform(begin(shifted), end(shifted), begin(shifted), [](int i) { return i + 100; });
    cout << "shifted:"; for (int s : shifted) { cout << ' ' << s; } cout << endl;
    vector<int> vec1 { 1, 2 }, vec2 { 11, 22 };
    transform(cbegin(vec1), cend(vec1), cbegin(vec2), begin(vec1),
        [](int a, int b) { return a + b; });
    cout << "summed pairs:"; for (int s : vec1) { cout << ' ' << s; } cout << endl;

    cout << "\n== copy family ==" << endl;
    vector<int> src { 1, 2, 3, 4, 5, 6 }, dst(src.size());
    copy(cbegin(src), cend(src), begin(dst));
    dumpRange("copy:", cbegin(dst), cend(dst));
    copy_backward(cbegin(src), cend(src), end(dst));
    dumpRange("copy_backward:", cbegin(dst), cend(dst));
    vector<int> evens(src.size());
    auto endCopied { copy_if(cbegin(src), cend(src), begin(evens), [](int i) { return i % 2 == 0; }) };
    evens.erase(endCopied, end(evens));
    dumpRange("copy_if evens:", cbegin(evens), cend(evens));

    cout << "\n== move / replace / erase / remove-erase ==" << endl;
    vector<string> from { "a", "b", "c" }, to(3);
    move(cbegin(from), cend(from), begin(to));
    cout << "moved:"; for (auto& s : to) { cout << ' ' << s; } cout << endl;
    vector<int> mix { 1, 2, 3, 4, 5, 6 };
    replace_if(begin(mix), end(mix), [](int i) { return i % 2 != 0; }, 0);
    cout << "replace_if odds->0:"; for (int m : mix) { cout << ' ' << m; } cout << endl;
    vector<string> words { "", "one", "", "two", "three" };
    erase_if(words, [](const string& str) { return str.empty(); });
    cout << "after erase_if:"; for (auto& w : words) { cout << ' ' << (w.empty() ? "\"\"" : w); } cout << endl;
    vector<string> legacy { "x", "", "y", "", "z" };
    auto ret { remove_if(begin(legacy), end(legacy), [](const string& s) { return s.empty(); }) };
    legacy.erase(ret, end(legacy));   // remove-erase idiom
    cout << "remove-erase:"; for (auto& w : legacy) { cout << ' ' << w; } cout << endl;

    cout << "\n== unique / shuffle / sample / reverse ==" << endl;
    vector<int> dups { 1, 1, 2, 2, 2, 3, 1 };
    sort(begin(dups), end(dups));
    auto last { unique(begin(dups), end(dups)) };
    dups.erase(last, end(dups));
    cout << "unique:"; for (int d : dups) { cout << ' ' << d; } cout << endl;
    vector<int> deck { 1, 2, 3, 4, 5, 6, 7, 8, 9 };
    default_random_engine generator { 42 };  // fixed seed for reproducible output
    shuffle(begin(deck), end(deck), generator);
    cout << "shuffled:"; for (int d : deck) { cout << ' ' << d; } cout << endl;
    vector<int> samples(4);
    sample(cbegin(deck), cend(deck), begin(samples), 4, generator);
    cout << "sampled:"; for (int s : samples) { cout << ' ' << s; } cout << endl;
    reverse(begin(samples), end(samples));
    cout << "reversed:"; for (int s : samples) { cout << ' ' << s; } cout << endl;

    cout << "\n== shifting elements ==" << endl;
    vector<int> shiftable { 11, 22, 33, 44, 55 };
    auto newEnd { shift_left(begin(shiftable), end(shiftable), 2) };
    shiftable.erase(newEnd, end(shiftable));
    cout << "shift_left(2):"; for (int s : shiftable) { cout << ' ' << s; } cout << endl;
    auto newBegin { shift_right(begin(shiftable), end(shiftable), 1) };
    shiftable.erase(begin(shiftable), newBegin);
    cout << "shift_right(1):"; for (int s : shiftable) { cout << ' ' << s; } cout << endl;

    cout << "\n== for_each / for_each_n ==" << endl;
    map<int, int> myMap { { 4, 40 }, { 5, 50 }, { 6, 60 } };
    for_each(cbegin(myMap), cend(myMap), [](const auto& p) {
        cout << p.first << " -> " << p.second << endl;
    });
    int total { 0 }, product { 1 };
    for_each(cbegin(shiftable), cend(shiftable), [&total, &product](int i) {
        total += i; product *= i;
    });
    cout << "The sum is " << total << "\nThe product is " << product << endl;
    vector<int> toDouble { 11, 22, 33, 44 };
    for_each(begin(toDouble), end(toDouble), [](auto& v) { v *= 2; });
    cout << "doubled:"; for (int d : toDouble) { cout << ' ' << d; } cout << endl;
    for_each_n(cbegin(myMap), 2, [](const auto& p) { cout << p.first << ' '; });
    cout << endl;

    cout << "\n== partition algorithms ==" << endl;
    vector<int> numbers { 11, 22, 33, 44, 55 }, vecOdd, vecEven;
    vecOdd.resize(numbers.size());
    vecEven.resize(numbers.size());
    auto pairIters { partition_copy(cbegin(numbers), cend(numbers),
        begin(vecEven), begin(vecOdd), [](int i) { return i % 2 == 0; }) };
    vecEven.erase(pairIters.first, end(vecEven));
    vecOdd.erase(pairIters.second, end(vecOdd));
    cout << "Even numbers:"; for (int e : vecEven) { cout << ' ' << e; } cout << endl;
    cout << "Odd numbers:"; for (int o : vecOdd) { cout << ' ' << o; } cout << endl;
    vector<int> mixed { 55, 44, 33, 22, 11 };
    partition(begin(mixed), end(mixed), [](int i) { return i % 2 == 0; });
    cout << "Partitioned result:"; for (int m : mixed) { cout << ' ' << m; } cout << endl;

    cout << "\n== sorting algorithms ==" << endl;
    vector<int> sortable { 5, 3, 9, 1, 7 };
    sort(begin(sortable), end(sortable), greater<>{});
    cout << "sorted desc:"; for (int s : sortable) { cout << ' ' << s; } cout << endl;
    nth_element(begin(sortable), begin(sortable) + 2, end(sortable), greater<>{});
    cout << "3rd largest value: " << sortable[2] << endl;
    vector<int> top5 { 12, 45, 2, 37, 8, 91, 64 };
    nth_element(begin(top5), begin(top5) + 4, end(top5), greater<>{});
    sort(begin(top5), begin(top5) + 5);
    cout << "5 largest sorted:";
    for_each_n(begin(top5), 5, [](const auto& e) { cout << ' ' << e; });
    cout << endl;

    cout << "\n== binary search algorithms ==" << endl;
    vector<int> sorted { 2, 4, 6, 8, 10 };
    auto iter { lower_bound(begin(sorted), end(sorted), 5) };
    sorted.insert(iter, 5);
    cout << "after inserting 5:"; for (int s : sorted) { cout << ' ' << s; } cout << endl;
    cout << boolalpha
         << "binary_search 6: " << binary_search(cbegin(sorted), cend(sorted), 6) << ", "
         << "binary_search 7: " << binary_search(cbegin(sorted), cend(sorted), 7) << endl;

    cout << "\n== set algorithms ==" << endl;
    vector<int> set1 { 5, 6, 7, 8 }, set2 { 8, 9, 10 }, result(set1.size() + set2.size());
    cout << boolalpha;
    if (includes(cbegin(set1), cend(set1), cbegin(set2), cend(set2))) {
        cout << "The second set is a subset of the first." << endl;
    }
    auto newEnd2 { set_union(cbegin(set1), cend(set1), cbegin(set2), cend(set2), begin(result)) };
    dumpRange("The union is:", begin(result), newEnd2);
    newEnd2 = set_intersection(cbegin(set1), cend(set1), cbegin(set2), cend(set2), begin(result));
    dumpRange("The intersection is:", begin(result), newEnd2);
    newEnd2 = set_difference(cbegin(set1), cend(set1), cbegin(set2), cend(set2), begin(result));
    dumpRange("The difference between set 1 and set 2 is:", begin(result), newEnd2);
    newEnd2 = set_symmetric_difference(cbegin(set1), cend(set1), cbegin(set2), cend(set2), begin(result));
    dumpRange("The symmetric difference is:", begin(result), newEnd2);
    vector<int> merged(set1.size() + set2.size());
    merge(cbegin(set1), cend(set1), cbegin(set2), cend(set2), begin(merged));
    dumpRange("Merged vector:", cbegin(merged), cend(merged));

    cout << "\n== minimum/maximum/clamp ==" << endl;
    int x { 4 }, y { 5 };
    cout << "Max is " << max(x, y) << "\nMin is " << min(x, y) << endl;
    auto [lo, hi] { minmax({ 2, 9, 3, 12 }) };
    cout << "Minmax of 4 elements is <" << lo << "," << hi << ">" << endl;
    vector<int> mmv { 11, 33, 22 };
    auto [minIt, maxIt] { minmax_element(cbegin(mmv), cend(mmv)) };
    cout << "minmax_element() result: <" << *minIt << "," << *maxIt << ">" << endl;
    cout << "clamp(-3,1,10) = " << clamp(-3, 1, 10)
         << ", clamp(22,1,10) = " << clamp(22, 1, 10) << endl;

    cout << "\n== numerical processing ==" << endl;
    vector<int> iotaVec(6);
    iota(begin(iotaVec), end(iotaVec), 5);
    cout << "iota from 5:"; for (int i : iotaVec) { cout << ' ' << i; } cout << endl;
    vector<int> rv { 1, 3, 6, 4, 6, 9 };
    cout << "accumulate = " << accumulate(cbegin(rv), cend(rv), 0)
         << ", reduce = " << reduce(cbegin(rv), cend(rv), 0) << endl;
    vector<int> v1 { 1, 2, 3, 4 }, v2 { 9, 8, 7, 6 };
    cout << "inner_product = " << inner_product(cbegin(v1), cend(v1), cbegin(v2), 0) << endl;
    cout << "transform_reduce squares sum = "
         << transform_reduce(cbegin(v1), cend(v1), 0, plus<>{}, [](int a) { return a * a; }) << endl;
    vector<int> scans(v1.size()), partial(v1.size());
    exclusive_scan(cbegin(v1), cend(v1), begin(scans), 0);
    partial_sum(cbegin(v1), cend(v1), begin(partial));
    dumpRange("exclusive_scan:", cbegin(scans), cend(scans));
    dumpRange("partial_sum:   ", cbegin(partial), cend(partial));

    cout << "\n== constrained (ranges) algorithms ==" << endl;
    vector<int> small { 1, 2, 3 };
    auto found { ranges::find(small, 2) };
    if (found != cend(small)) { cout << "ranges::find: " << *found << endl; }
    auto nextNumber { [counter = 0]() mutable { return ++counter; } };
    vector<int> generated(6);
    ranges::generate(generated, ref(nextNumber));
    cout << "ranges::generate:"; for (int g : generated) { cout << ' ' << g; } cout << endl;
    cout << "Four more next numbers: ";
    for (unsigned i { 0 }; i < 4; ++i) { cout << nextNumber() << ", "; }
    cout << endl;
    vector<int> decade { 1, 2, 3, 4, 5, 6, 7, 8, 9, 10 };
    ranges::for_each(decade | views::filter([](int value) { return value % 2 == 0; }),
        [](int& value) { value *= 10; });
    cout << "After: ";
    for (int d : decade) { cout << d << ' '; }
    cout << endl;

    fflush(stdout);
    return 0;
}
