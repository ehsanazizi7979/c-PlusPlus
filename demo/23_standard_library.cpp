// Demo 23: Overview of the C++ Standard Library (Chapter 16)
// A tour of the toolbox: math constants and safe integer comparisons, bit
// manipulation, the default container (vector) with generic algorithms,
// map vs unordered_map, a priority_queue, and a string_view -- all with
// deterministic output. g++ -std=c++20.
#include <algorithm>
#include <bit>
#include <iostream>
#include <map>
#include <numbers>
#include <numeric>
#include <queue>
#include <string>
#include <string_view>
#include <unordered_map>
#include <utility>
#include <vector>
using namespace std;

int main()
{
    // Numerics: constants and safe mixed signed/unsigned comparison
    cout << "pi = " << numbers::pi << ", e = " << numbers::e << endl;
    cout << boolalpha
         << "-1 > 0u: " << (-1 > 0u) << " (the classic trap)" << endl
         << "cmp_greater(-1, 0u): " << cmp_greater(-1, 0u) << " (correct)" << endl;

    // Bit manipulation
    cout << "popcount(0b10101010u) = " << popcount(0b10101010u) << endl;
    uint8_t value { 0b11101011u };
    cout << "countl_one(0b11101011) = " << countl_one(value)
         << ", bit_ceil(11) = " << bit_ceil(11u) << endl;

    // vector: the default container + generic algorithms
    vector<int> numbers { 5, 2, 8, 1, 9, 4 };
    sort(numbers.begin(), numbers.end());
    cout << "sorted:";
    for (int n : numbers) cout << " " << n;
    cout << endl;
    cout << "binary_search(8): " << boolalpha
         << binary_search(numbers.begin(), numbers.end(), 8) << endl;
    cout << "accumulate = "
         << accumulate(numbers.begin(), numbers.end(), 0) << endl;
    auto [lo, hi] = minmax_element(numbers.begin(), numbers.end());
    cout << "min = " << *lo << ", max = " << *hi << endl;

    // map (sorted) vs unordered_map (hash table)
    map<string, int> ages { {"Alice", 30}, {"Bob", 25} };
    ages["Carol"] = 35;
    cout << "map keys in order:";
    for (const auto& [name, age] : ages) cout << " " << name;
    cout << endl;

    unordered_map<string, int> scores { {"alice", 10}, {"bob", 20} };
    cout << "unordered_map[\"bob\"] = " << scores["bob"] << endl;

    // priority_queue: serve highest priority first
    priority_queue<int> tasks;
    tasks.push(1); tasks.push(5); tasks.push(3);
    cout << "priority_queue pops:";
    while (!tasks.empty()) { cout << " " << tasks.top(); tasks.pop(); }
    cout << endl;

    // string_view: non-copying string view
    string_view greeting { "Hello, Standard Library!" };
    cout << greeting << " (" << greeting.size() << " chars)" << endl;
    return 0;
}
