"""Chapter 5 content for chapter1-summary.html.

All code listings are transcribed from Chapter 5, "Algorithms"
(book pages 133-172) of C++ High Performance, Second Edition
(Andrist & Sehr, Packt 2020), from the PDF stored in this repository.
"""
import build_html as H  # noqa: E402  (helpers: block, duo, data_uri)

# ---------------------------------------------------------------- figures ---
FIG5 = {
    1: H.data_uri("fig5_1_sorted.png"),
    2: H.data_uri("fig5_2_sentinel.png"),
    3: H.data_uri("fig5_3_itercats.png"),
    4: H.data_uri("fig5_4_remove.png"),
    5: H.data_uri("fig5_5_unique.png"),
    6: H.data_uri("fig5_6_grid.png"),
    7: H.data_uri("fig5_7a_strip.png"),
    8: H.data_uri("fig5_7b_strip.png"),
    9: H.data_uri("fig5_7c_strip.png"),
    10: H.data_uri("fig5_7d_strip.png"),
    11: H.data_uri("fig5_8b_strip.png"),
    12: H.data_uri("fig5_8c_strip.png"),
    13: H.data_uri("fig5_8d_strip.png"),
    14: H.data_uri("fig5_9_move.png"),
    15: H.data_uri("fig5_10_alloc.png"),
}

# --------------------------------------------------------------- listings ---
SORT_FLAVORS = r"""#include <algorithm>
#include <vector>
auto values = std::vector{9, 2, 5, 3, 4};
// Sort using the std algorithms
std::sort(values.begin(), values.end());
// Sort using the constrained algorithms under std::ranges
std::ranges::sort(values);
std::ranges::sort(values.begin(), values.end());"""

PRINT = r"""void print(auto&& r) {
  std::ranges::for_each(r, [](auto&& i) { std::cout << i << ' '; });
}"""

TRANSFORM = r"""auto in = std::vector{1, 2, 3, 4};
auto out = std::vector<int>(in.size());
auto lambda = [](auto&& i) { return i * i; };
std::ranges::transform(in, out.begin(), lambda);
print(out);
// Prints: "1 4 9 16" """

FILL = r"""auto v = std::vector<int>(4);
std::ranges::fill(v, -1);
print(v);
// Prints "-1 -1 -1 -1 " """

GENERATE = r"""auto v = std::vector<int>(4);
std::ranges::generate(v, std::rand);
print(v);
// Possible output: "1804289383 846930886 1681692777 1714636915 " """

IOTA = r"""auto v = std::vector<int>(6);
std::iota(v.begin(), v.end(), 0);
print(v); // Prints: "0 1 2 3 4 5 " """

SORT_EX = r"""auto v = std::vector{4, 3, 2, 3, 6};
std::ranges::sort(v);
print(v);       // Prints: "2 3 3 4 6 " """

FIND = r"""auto col = std::list{2, 4, 3, 2, 3, 1};
auto it = std::ranges::find(col, 2);
if (it != col.end()) {
  std::cout << *it << '\n';
}"""

BINSEARCH = r"""auto v = std::vector{2, 2, 3, 3, 3, 4, 5};    // Sorted!
bool found = std::ranges::binary_search(v, 3);
std::cout << std::boolalpha << found << '\n'; //   Output: true

// Be absolutely sure the collection is sorted:
assert(std::ranges::is_sorted(v));
// O(n), but only called when asserts are activated"""

LOWER = r"""auto v = std::vector{2, 2, 3, 3, 3, 4, 5};
auto it = std::ranges::lower_bound(v, 3);
if (it != v.end()) {
  auto index = std::distance(v.begin(), it);
  std::cout << index << '\n'; // Output: 2
}"""

UPPER = r"""const auto v = std::vector{2, 2, 3, 3, 3, 4, 5};
auto it = std::ranges::upper_bound(v, 3);
if (it != v.end()) {
  auto index = std::distance(v.begin(), it);
  std::cout << index << '\n'; // Output: 5
}"""

EQUAL_RANGE = r"""const auto v = std::vector{2, 2, 3, 3, 3, 4, 5};
auto subrange = std::ranges::equal_range(v, 3);
if (subrange.begin() != subrange.end()) {
  auto pos1 = std::distance(v.begin(), subrange.begin());
  auto pos2 = std::distance(v.begin(), subrange.end());
  std::cout << pos1 << " " << pos2 << '\n';
} // Output: "2 5" """

ANY_ALL_NONE = r"""const auto v = std::vector{3, 2, 2, 1, 0, 2, 1};
const auto is_negative = [](int i) { return i < 0; };

if (std::ranges::none_of(v, is_negative)) {
  std::cout << "Contains only natural numbers\n";
}
if (std::ranges::all_of(v, is_negative)) {
  std::cout << "Contains only negative numbers\n";
}
if (std::ranges::any_of(v, is_negative)) {
  std::cout << "Contains at least one negative number\n";
}"""

COUNT = r"""const auto numbers = std::list{3, 3, 2, 1, 3, 1, 3};
int n = std::ranges::count(numbers, 3);
std::cout << n;                    // Prints: 4"""

COUNT_SORTED = r"""const auto v = std::vector{0, 2, 2, 3, 3, 4, 5};
assert(std::ranges::is_sorted(v)); // O(n), but not called in release
auto r = std::ranges::equal_range(v, 3);
int n = std::ranges::size(r);
std::cout << n;                    // Prints: 2"""

CLAMP = r"""// The mutable-variable + if version:
const auto y_max = 100;
auto y = some_func();
if (y > y_max) {
  y = y_max;
}
// Avoid the mutable variable and the if with std::min():
const auto y = std::min(some_func(), y_max);
// Both bounds in one call with std::clamp() (C++17):
const auto y = std::clamp(some_func(), y_min, y_max);"""

MINMAX = r"""const auto v = std::vector{4, 2, 1, 7, 3, 1, 5};
const auto [min, max] = std::ranges::minmax(v);
std::cout << min << " " << max;      // Prints: "1 7" """

MIN_ELEMENT = r"""const auto v = std::vector{4, 2, 7, 1, 1, 3};
const auto it = std::ranges::min_element(v);
std::cout << std::distance(v.begin(), it); // Output: 3"""

SENTINEL_OP = r"""// The only requirement: the sentinel can be compared
// against the iterator:
bool operator!=(sentinel s, iterator i) {
  // ...
}"""

ITER_VEC = r"""auto vec = std::vector {
  'a','b','c','d'
};
auto first = vec.begin();
auto last = vec.end();"""

ITER_LOOP = r"""for (; first != last; ++first) {
  char value = *first; // Dereference iterator
  // ...
}"""

C_ARRAY = r"""char arr[] = {'a', 'b', 'c', 'd'};
char* end = arr + sizeof(arr);
for (char* it = arr; it != end; ++it) { // Stop at end
   std::cout << *it << ' ';
}
// Output: a b c d"""

RANGE_CONCEPT = r"""template<class T>
concept range = requires(T& t) {
  ranges::begin(t);
  ranges::end(t);
};"""

RANGES_COUNT = r"""auto vec = std::vector{1, 1, 0, 1, 1, 0, 0, 1};
std::cout << std::ranges::count(vec, 0); // Prints 3"""

REMOVE_ERASE = r"""// Example with std::remove()
auto v = std::vector{1,1,2,2,3,3};
auto new_end = std::remove(
  v.begin(), v.end(), 2);
v.erase(new_end, v.end());

// Example with std::unique()
auto v = std::vector{1,1,2,2,3,3};
auto new_end = std::unique(
  v.begin(), v.end());
v.erase(new_end, v.end());"""

OUTPUT_CRASH = r"""const auto square_func = [](int x) { return x * x; };
const auto v = std::vector{1, 2, 3, 4};
auto squared = std::vector<int>{};
std::ranges::transform(v, squared.begin(), square_func);
// squared is empty — the program will likely crash!"""

OUTPUT_RESIZE = r"""const auto square_func = [](int x) { return x * x; };
const auto v = std::vector{1, 2, 3, 4};
auto squared = std::vector<int>{};
squared.resize(v.size());
std::ranges::transform(v, squared.begin(), square_func);"""

OUTPUT_INSERT = r"""const auto square_func = [](int x) { return x * x; };
const auto v = std::vector{1, 2, 3, 4};
// Insert into back of vector using std::back_inserter
auto squared_vec = std::vector<int>{};
auto dst_vec = std::back_inserter(squared_vec);
std::ranges::transform(v, dst_vec, square_func);

// Insert into a std::set using std::inserter
auto squared_set = std::set<int>{};
auto dst_set = std::inserter(squared_set, squared_set.end());
std::ranges::transform(v, dst_set, square_func);"""

FLOWER = r"""struct Flower {
    auto operator<=>(const Flower& f) const = default;
    bool operator==(const Flower&) const = default;
    int height_{};
};
auto garden = std::vector<Flower>{{67}, {28}, {14}};
// std::max_element() uses operator<()
auto tallest = std::max_element(garden.begin(), garden.end());
// std::find() uses operator==()
auto perfect = *std::find(garden.begin(), garden.end(), Flower{28});"""

CUSTOM_CMP = r"""auto names = std::vector<std::string> {
  "Ralph", "Lisa", "Homer", "Maggie", "Apu", "Bart"
};
std::sort(names.begin(), names.end(),
          [](const std::string& a,const std::string& b) {
            return a.size() < b.size(); });
// names is now "Apu", "Lisa", "Bart", "Ralph", "Homer", "Maggie"
// Find names with length 3
auto x = std::find_if(names.begin(), names.end(),
  [](const auto& v) { return v.size() == 3; });
// x points to "Apu" """

PROJECTIONS = r"""auto names = std::vector<std::string>{
  "Ralph", "Lisa", "Homer", "Maggie", "Apu", "Bart"
};
std::ranges::sort(names, std::less<>{}, &std::string::size);
// names is now "Apu", "Lisa", "Bart", "Ralph", "Homer", "Maggie"

// Find names with length 3
auto x = std::ranges::find(names, 3, &std::string::size);
// x points to "Apu" """

PLAYER_PROJ = r"""struct Player {
  std::string name_{};
  int level_{};
  float health_{};
  // ...
};
auto players = std::vector<Player>{
  {"Aki", 1, 9.f},
  {"Nao", 2, 7.f},
  {"Rei", 2, 3.f}};
auto level_and_health = [](const Player& p) {
  return std::tie(p.level_, p.health_);
};
// Order players by level, then health
std::ranges::sort(players, std::greater<>{}, level_and_health);"""

DUP_O_N2 = r"""template <typename Iterator>
auto contains_duplicates(Iterator first, Iterator last) {
  for (auto it = first; it != last; ++it)
    if (std::find(std::next(it), last, *it) != last)
      return true;
  return false;
}
// O(n^2) — does not qualify as a building-block algorithm"""

DUP_COPY = r"""template <typename Iterator>
auto contains_duplicates(Iterator first, Iterator last) {
  // As (*first) returns a reference, we have to get
  // the base type using std::decay_t
  using ValueType = std::decay_t<decltype(*first)>;
  auto c = std::vector<ValueType>(first, last);
  std::sort(c.begin(), c.end());
  return std::adjacent_find(c.begin(),c.end()) != c.end();
}
// O(n log n) — but it allocates, so it cannot be trusted
// not to throw"""

NON_GENERIC = r"""auto contains(const std::vector<int>& arr, int v) {
  for (int i = 0; i < arr.size(); ++i) {
    if (arr[i] == v) { return true; }
  }
  return false;
}"""

GENERIC_IT = r"""template <typename Iterator, typename T>
auto contains(Iterator begin, Iterator end, const T& v) {
  for (auto it = begin; it != end; ++it) {
    if (*it == v) { return true; }
  }
  return false;
}"""

GENERIC_RANGE = r"""auto contains(const auto& r, const auto& x) {
  auto it = std::begin(r);
  auto sentinel = std::end(r);
  return contains(it, sentinel, x);
}"""

GENERIC_CONSTRAINED = r"""auto contains(const std::ranges::range auto& r, const auto& x) {
  auto it = std::begin(r);
  auto sentinel = std::end(r);
  return contains(it, sentinel, x);
}"""

GRID = r"""struct Grid {
  Grid(std::size_t w, std::size_t h) : w_{w}, h_{h} {
    data_.resize(w * h);
  }
  auto get_row(std::size_t y); // Returns iterators or a range

  std::vector<int> data_{};
  std::size_t w_{};
  std::size_t h_{};
};"""

GET_ROW = r"""auto Grid::get_row(std::size_t y) {
  auto left = data_.begin() + w_ * y;
  auto right = left + w_;
  return std::make_pair(left, right);
}"""

GRID_USE = r"""auto grid = Grid{10, 10};
auto y = 3;
auto row = grid.get_row(y);
std::generate(row.first, row.second, std::rand);
auto num_fives = std::count(row.first, row.second, 5);"""

GET_ROW_SUBRANGE = r"""auto Grid::get_row(std::size_t y) {
  auto first = data_.begin() + w_ * y;
  auto sentinel = first + w_;
  return std::ranges::subrange{first, sentinel};
}"""

GET_ROW_COUNTED = r"""auto Grid::get_row(std::size_t y) {
  auto first = data_.begin() + w_ * y;
  return std::views::counted(first, w_);
}"""

GRID_USE_RANGES = r"""auto row = grid.get_row(y);
std::ranges::generate(row, std::rand);
auto num_fives = std::ranges::count(row, 5);"""

SORT3 = r"""auto v = std::vector{6, 3, 2, 7,
                     4, 1, 5};
auto it = v.begin() + v.size()/2;
std::ranges::sort(v);
std::nth_element(v.begin(), it,
                 v.end());
std::partial_sort(v.begin(), it,
                  v.end());"""

SORT3_COMBINE = r"""auto v = std::vector{6, 3, 2, 7,
                     4, 1, 5};
auto it = v.begin() + v.size()/2;
auto left = it - 1;
auto right = it + 2;
std::nth_element(v.begin(),
                 left, v.end());
std::partial_sort(left, right,
                  v.end());
std::nth_element(v.begin(), it,
                 v.end());
std::sort(it, v.end());
// ... and the other combination:
auto left = it - 1;
auto right = it + 2;
std::nth_element(v.begin(),
                 right, v.end());
std::partial_sort(v.begin(),
                  left, right);
std::sort(right, v.end());"""

CONFLICT_LOOP = r"""// Original version using a for-loop
auto conflicting = false;
for (const auto& info : infos) {
  if (info.params() == output.params()) {
    if (varies(info.flags())) {
      conflicting = true;
      break;
    }
  }
  else {
    conflicting = true;
    break;
  }
}"""

CONFLICT_ALGO = r"""// Version using standard algorithms
const auto in_conflict = [&](const auto& info) {
  return info.params() != output.params() || varies(info.flags());
};
const auto conflicting = std::ranges::any_of(infos, in_conflict);"""

MOVE_APPROACH1 = r"""template <typename Container>
auto move_n_elements_to_back(Container& c, std::size_t n) {
  // Copy the first n elements to the end of the container
  for (auto it = c.begin(); it != std::next(c.begin(), n); ++it) {
    c.emplace_back(std::move(*it));
  }
  // Erase the copied elements from front of container
  c.erase(c.begin(), std::next(c.begin(), n));
}
// UB: if emplace_back() reallocates, iterator it is invalid!"""

MOVE_APPROACH2 = r"""template <typename Container>
auto move_n_elements_to_back(Container& c, std::size_t n) {
  for (size_t i = 0; i < n; ++i) {
    auto value = *std::next(c.begin(), i);
    c.emplace_back(std::move(value));
  }
  c.erase(c.begin(), std::next(c.begin(), n));
}
// Safe, but std::next(it, n) is O(n) on std::list -> O(n^2)"""

MOVE_APPROACH3 = r"""template <typename Container>
auto move_n_elements_to_back(Container& c, std::size_t n) {
  auto new_begin = std::next(c.begin(), n);
  std::rotate(c.begin(), new_begin, c.end());
}
// No allocation (no throw), works with std::array,
// O(n) regardless of the container, may be hardware-optimized"""

FIND_SLOW = r"""template <typename It, typename Value>
auto find_slow(It first, It last, const Value& value) {
  for (auto it = first; it != last; ++it)
    if (*it == value)
      return it;
  return last;
}"""

FIND_FAST = r"""template <typename It, typename Value>
auto find_fast(It first, It last, const Value& value) {
  // Main loop unrolled into chunks of four
  auto num_trips = (last - first) / 4;
  for (auto trip_count = num_trips; trip_count > 0; --trip_count) {
    if (*first == value) {return first;} ++first;
    if (*first == value) {return first;} ++first;
    if (*first == value) {return first;} ++first;
    if (*first == value) {return first;} ++first;
  }
  // Handle the remaining elements
  switch (last - first) {
    case 3: if (*first == value) {return first;} ++first;
    case 2: if (*first == value) {return first;} ++first;
    case 1: if (*first == value) {return first;} ++first;
    case 0:
    default: return last;
  }
}
// From GNU libstdc++: std::find_if() unrolled, and std::find()
// is implemented using std::find_if()"""

CMP_ZERO = r"""// Compare with zero — uses `test` on x86:
auto cmp_zero(size_t val) {
  return val > 0;
}
// Compare with the other value — uses `cmp`:
auto cmp_val(size_t val) {
  return val > 42;
}"""

STUDENT = r"""struct Student {
  int year_{};
  int score_{};
  std::string name_{};
  // ...
};"""

GET_MAX_SCORE = r"""auto get_max_score(const std::vector<Student>& students, int year) {
  auto by_year = [=](const auto& s) { return s.year_ == year; };
  // The student list needs to be copied in
  // order to filter on the year
  auto v = std::vector<Student>{};
  std::ranges::copy_if(students, std::back_inserter(v), by_year);
  auto it = std::ranges::max_element(v, std::less{}, &Student::score_);
  return it != v.end() ? it->score_ : 0;
}
// Composing copy_if + max_element without a copy is what the
// Ranges library (next chapter) is for"""

# ------------------------------------------------------- demo presets (JS) ---
PRESETS5 = {
    "everyday": {
        "label": "Everyday algorithms (pp. 135–142)",
        "expect": "run",
        "note": "Book pp. 135–142: the tour of common algorithms — for_each, "
                "transform, fill/generate/iota, sort, find, none/all/any_of, "
                "count, minmax, min_element — every printed line matches the "
                "book's expected outputs.",
        "code": r"""#include <algorithm>
#include <numeric>
#include <vector>
#include <list>
#include <iostream>

// Book, pp.135-142 - solving everyday problems
void print(auto&& r) {
  std::ranges::for_each(r, [](auto&& i) { std::cout << i << ' '; });
}

int main() {
  // transform (p.136)
  auto in = std::vector{1, 2, 3, 4};
  auto out = std::vector<int>(in.size());
  std::ranges::transform(in, out.begin(),
                         [](auto&& i) { return i * i; });
  std::cout << "transform: "; print(out); std::cout << "\n";

  // fill + iota (pp.136-137)
  auto f = std::vector<int>(4);
  std::ranges::fill(f, -1);
  std::cout << "fill:      "; print(f); std::cout << "\n";
  auto iota_v = std::vector<int>(6);
  std::iota(iota_v.begin(), iota_v.end(), 0);
  std::cout << "iota:      "; print(iota_v); std::cout << "\n";

  // sort (p.137)
  auto v = std::vector{4, 3, 2, 3, 6};
  std::ranges::sort(v);
  std::cout << "sort:      "; print(v); std::cout << "\n";

  // find (p.137)
  auto col = std::list{2, 4, 3, 2, 3, 1};
  auto it = std::ranges::find(col, 2);
  std::cout << "find(col, 2): " << *it << "\n";

  // none_of / any_of (p.140)
  const auto w = std::vector{3, 2, 2, 1, 0, 2, 1};
  const auto is_negative = [](int i) { return i < 0; };
  if (std::ranges::none_of(w, is_negative))
    std::cout << "Contains only natural numbers\n";
  if (std::ranges::any_of(w, is_negative))
    std::cout << "Contains at least one negative number\n";

  // count (p.140)
  const auto numbers = std::list{3, 3, 2, 1, 3, 1, 3};
  std::cout << "count = " << std::ranges::count(numbers, 3) << "\n";

  // minmax + min_element (pp.141-142)
  const auto m = std::vector{4, 2, 1, 7, 3, 1, 5};
  const auto [mn, mx] = std::ranges::minmax(m);
  std::cout << "minmax: " << mn << " " << mx << "\n";
  const auto m2 = std::vector{4, 2, 7, 1, 1, 3};
  const auto mi = std::ranges::min_element(m2);
  std::cout << "min_element index: "
            << std::distance(m2.begin(), mi) << "\n";   // 3

  // clamp (p.141)
  std::cout << "clamp(150, 0, 100) = "
            << std::clamp(150, 0, 100) << "\n";
}""",
    },
    "binary": {
        "label": "Binary search family (pp. 138–140)",
        "expect": "run",
        "note": "Book pp. 138–140 on the sorted vector {2,2,3,3,3,4,5}: "
                "binary_search → true, lower_bound → index 2, upper_bound → "
                "index 5, equal_range → \"2 5\"; and O(log n) counting via "
                "equal_range on a sorted vector.",
        "code": r"""#include <algorithm>
#include <cassert>
#include <vector>
#include <iostream>

// Book, pp.138-140 - finding using binary search
int main() {
  auto v = std::vector{2, 2, 3, 3, 3, 4, 5};    // Sorted!
  assert(std::ranges::is_sorted(v));

  bool found = std::ranges::binary_search(v, 3);
  std::cout << std::boolalpha << "binary_search(v, 3): "
            << found << "\n";                    // true

  auto lo = std::ranges::lower_bound(v, 3);
  std::cout << "lower_bound index: "
            << std::distance(v.begin(), lo) << "\n";   // 2

  auto hi = std::ranges::upper_bound(v, 3);
  std::cout << "upper_bound index: "
            << std::distance(v.begin(), hi) << "\n";   // 5

  auto sub = std::ranges::equal_range(v, 3);
  std::cout << "equal_range: "
            << std::distance(v.begin(), sub.begin()) << " "
            << std::distance(v.begin(), sub.end()) << "\n"; // "2 5"

  // O(log n) count on a sorted random-access container (p.140)
  const auto w = std::vector{0, 2, 2, 3, 3, 4, 5};
  auto r = std::ranges::equal_range(w, 3);
  std::cout << "count via equal_range: "
            << std::ranges::size(r) << "\n";            // 2
}""",
    },
    "sortnth": {
        "label": "sort vs nth_element vs partial_sort (pp. 161–163)",
        "expect": "run",
        "note": "Book Table 5.3 (10,000,000 random ints): sort 760 ms, "
                "nth_element (median) 83 ms = 9.2x, partial_sort (first "
                "tenth) 378 ms = 2.0x. Same orders of magnitude here — you "
                "only pay for the part of the sorted range you need.",
        "code": r"""#include <algorithm>
#include <vector>
#include <random>
#include <chrono>
#include <iostream>

// Book, pp.161-163 - sorting only for the data you need
template <class F>
double time_ms(F&& f) {
  auto t0 = std::chrono::steady_clock::now();
  f();
  auto t1 = std::chrono::steady_clock::now();
  return std::chrono::duration<double, std::milli>(t1 - t0).count();
}

int main() {
  auto gen = std::mt19937{42};
  auto dist = std::uniform_int_distribution<>{0, 10'000'000};
  auto base = std::vector<int>(10'000'000);
  for (auto& x : base) x = dist(gen);

  auto r1 = base;
  auto t_sort = time_ms([&] { std::sort(r1.begin(), r1.end()); });

  auto r2 = base;
  auto t_nth = time_ms([&] {
    auto it = r2.begin() + r2.size() / 2;
    std::nth_element(r2.begin(), it, r2.end());   // median
  });

  auto r3 = base;
  auto t_part = time_ms([&] {
    auto it = r3.begin() + r3.size() / 10;
    std::partial_sort(r3.begin(), it, r3.end());  // first tenth
  });

  std::cout << "std::sort:         " << t_sort
            << " ms (1.0x)\n";
  std::cout << "std::nth_element:  " << t_nth
            << " ms (" << t_sort / t_nth << "x)\n";
  std::cout << "std::partial_sort: " << t_part
            << " ms (" << t_sort / t_part << "x)\n";
}""",
    },
    "moveback": {
        "label": "move_n_elements_to_back (pp. 166–168)",
        "expect": "run",
        "note": "Book Example 2: the index-based for-loop is correct but "
                "O(n²) on std::list (std::next(it, i) walks i nodes each "
                "step), while std::rotate() is O(n) on any container, "
                "allocates nothing and works with std::array. Timed on a "
                "20,000-element list — same result, different world.",
        "code": r"""#include <algorithm>
#include <list>
#include <numeric>
#include <chrono>
#include <iostream>

// Book, pp.166-168 - three approaches to move n elements to the back
template <class F>
double time_ms(F&& f) {
  auto t0 = std::chrono::steady_clock::now();
  f();
  auto t1 = std::chrono::steady_clock::now();
  return std::chrono::duration<double, std::milli>(t1 - t0).count();
}

// Approach 2: safe for-loop (safe at the expense of performance)
template <typename Container>
auto move_n_safe(Container& c, std::size_t n) {
  for (size_t i = 0; i < n; ++i) {
    auto value = *std::next(c.begin(), i);
    c.emplace_back(std::move(value));
  }
  c.erase(c.begin(), std::next(c.begin(), n));
}

// Approach 3: find and use a suitable standard library algorithm
template <typename Container>
auto move_n_rotate(Container& c, std::size_t n) {
  auto new_begin = std::next(c.begin(), n);
  std::rotate(c.begin(), new_begin, c.end());
}

int main() {
  constexpr std::size_t N = 20'000, K = 5'000;

  auto a = std::list<int>(N);
  std::iota(a.begin(), a.end(), 0);
  auto t1 = time_ms([&] { move_n_safe(a, K); });   // O(n^2) on list

  auto b = std::list<int>(N);
  std::iota(b.begin(), b.end(), 0);
  auto t2 = time_ms([&] { move_n_rotate(b, K); }); // O(n)

  std::cout << "for-loop (index): " << t1 << " ms\n";
  std::cout << std::boolalpha << "same result: "
            << (a == b) << "\n";
  std::cout << "std::rotate:      " << t2 << " ms  (x"
            << t1 / t2 << ")\n";
  std::cout << "(Approach 1 with iterators is UB on reallocation"
               " - not run)\n";
}""",
    },
    "findfast": {
        "label": "find_slow vs find_fast (pp. 168–169)",
        "expect": "run",
        "note": "Book Example 3 + Table 5.5: libstdc++ unrolls find_if's "
                "loop into chunks of four and iterates the trip count "
                "backward (compare-with-zero). Measured over 10M ints, "
                "repeated: expect roughly 1.07x — 'slightly faster … for "
                "free'.",
        "code": r"""#include <algorithm>
#include <vector>
#include <random>
#include <chrono>
#include <iostream>

// Book, pp.168-169 - the optimizations inside std::find()
template <typename It, typename Value>
auto find_slow(It first, It last, const Value& value) {
  for (auto it = first; it != last; ++it)
    if (*it == value)
      return it;
  return last;
}

template <typename It, typename Value>
auto find_fast(It first, It last, const Value& value) {
  // Main loop unrolled into chunks of four
  auto num_trips = (last - first) / 4;
  for (auto trip_count = num_trips; trip_count > 0; --trip_count) {
    if (*first == value) {return first;} ++first;
    if (*first == value) {return first;} ++first;
    if (*first == value) {return first;} ++first;
    if (*first == value) {return first;} ++first;
  }
  // Handle the remaining elements
  switch (last - first) {
    case 3: if (*first == value) {return first;} ++first;
    case 2: if (*first == value) {return first;} ++first;
    case 1: if (*first == value) {return first;} ++first;
    case 0:
    default: return last;
  }
}

template <class F>
double time_ms(F&& f) {
  auto t0 = std::chrono::steady_clock::now();
  f();
  auto t1 = std::chrono::steady_clock::now();
  return std::chrono::duration<double, std::milli>(t1 - t0).count();
}

int main() {
  auto gen = std::mt19937{7};
  auto dist = std::uniform_int_distribution<>{0, 1'000'000};
  auto v = std::vector<int>(10'000'000);
  for (auto& x : v) x = dist(gen);

  constexpr int reps = 200;
  auto sink = 0;
  auto t1 = time_ms([&] {
    for (int i = 0; i < reps; ++i)
      sink += find_slow(v.begin(), v.end(), -1) != v.end();
  });
  auto t2 = time_ms([&] {
    for (int i = 0; i < reps; ++i)
      sink += find_fast(v.begin(), v.end(), -1) != v.end();
  });
  std::cout << "find_slow: " << t1 << " ms (1.00x)\n";
  std::cout << "find_fast: " << t2 << " ms (" << t1 / t2 << "x)\n";
  std::cout << "(book: 3.06 vs 3.26 ms, ~1.07x; sink=" << sink << ")\n";
}""",
    },
    "projections": {
        "label": "Projections (pp. 152–153)",
        "expect": "run",
        "note": "Book pp. 152–153: constrained algorithms take a "
                "projection instead of a hand-written comparator — sort "
                "strings by size with &std::string::size, find the size-3 "
                "name, and order players by (level, health) via std::tie. "
                "Same results as the lambda versions, far less code.",
        "code": r"""#include <algorithm>
#include <vector>
#include <string>
#include <tuple>
#include <iostream>

// Book, pp.152-153 - constrained algorithms use projections
struct Player {
  std::string name_{};
  int level_{};
  float health_{};
};

void print(const auto& names) {
  for (const auto& n : names) std::cout << n << ' ';
  std::cout << '\n';
}

int main() {
  // Sort by length with a projection instead of a comparator (p.152)
  auto names = std::vector<std::string>{
    "Ralph", "Lisa", "Homer", "Maggie", "Apu", "Bart"
  };
  std::ranges::sort(names, std::less<>{}, &std::string::size);
  std::cout << "sorted by size: "; print(names);
  // -> sizes 3,4,4,5,5,6 (order among equal sizes unspecified)

  // Find names with length 3 (p.152)
  auto x = std::ranges::find(names, 3, &std::string::size);
  std::cout << "first size-3 name: " << *x << "\n";   // Apu

  // Lambda projection combining multiple properties (p.153)
  auto players = std::vector<Player>{
    {"Aki", 1, 9.f},
    {"Nao", 2, 7.f},
    {"Rei", 2, 3.f}};
  auto level_and_health = [](const Player& p) {
    return std::tie(p.level_, p.health_);
  };
  std::ranges::sort(players, std::greater<>{}, level_and_health);
  std::cout << "players: ";
  for (const auto& p : players)
    std::cout << p.name_ << "(L" << p.level_ << ") ";
  std::cout << "\n";   // Nao(L2) Rei(L2) Aki(L1)
}""",
    },
}

# --------------------------------------------------------------- TOC chips ---
TOC5 = "\n      ".join([
    '<a href="#ch5-overview">5 · Overview</a>',
    '<a href="#ch5-intro">5 · Algorithm library</a>',
    '<a href="#ch5-everyday">5 · Everyday problems</a>',
    '<a href="#ch5-iterators">5 · Iterators &amp; ranges</a>',
    '<a href="#ch5-features">5 · Features</a>',
    '<a href="#ch5-generic">5 · Generic algorithms</a>',
    '<a href="#ch5-partial">5 · Partial sorting</a>',
    '<a href="#ch5-loops">5 · vs for-loops</a>',
    '<a href="#ch5-takeaways">5 · Takeaways</a>',
    '<a href="#ch5-demo">5 · Live demo</a>',
])

# ------------------------------------------------------------ chapter body ---
CH5_BODY = r"""
<section id="ch5-overview">
  <h2>43 · Chapter 5 — Algorithms (pp. 133–172)</h2>
  <p>
    Containers like <code>std::vector</code> and <code>std::string</code>
    appear in almost every C++ code base — but in the author's experience,
    <strong>standard library algorithms are much less frequently used</strong>,
    even though they offer the same benefits as containers:
  </p>
  <ul>
    <li>They are <strong>building blocks</strong> when solving complex problems;</li>
    <li>They are <strong>well documented</strong> (references, books, videos);</li>
    <li>Many C++ programmers are <strong>already familiar</strong> with them;</li>
    <li>Their <strong>space and runtime costs are known</strong> (complexity guarantees);</li>
    <li>Their implementations are <strong>well crafted and efficient</strong>.</li>
  </ul>
  <p>
    On top of that, lambdas, execution policies, concepts and ranges have made
    the algorithms <strong>more powerful and friendlier to use</strong>. In this
    chapter: the algorithms of the standard library; <strong>iterators and
    ranges</strong> — the glue between containers and algorithms; how to
    implement a <strong>generic algorithm</strong>; and best practices.
  </p>
</section>

<section id="ch5-intro">
  <h2>44 · Introducing the standard library algorithms</h2>
  <p>
    A brief history lesson first. The <strong>STL</strong> (Standard Template
    Library) was the name of a 1990s addition containing algorithms,
    containers, iterators and function objects — the name stuck, although the
    C++ standard never mentions it, speaking instead of the
    <strong>standard library</strong> and its parts (the Iterator library, the
    Algorithm library, …). C++20 then added the <strong>Ranges
    library</strong> (<code>&lt;ranges&gt;</code>, next chapter), which
    overloaded <em>all</em> previously existing algorithms with versions
    <strong>constrained by C++ concepts</strong>. The book calls these the
    <strong>constrained algorithms</strong> — so every algorithm comes in two
    flavors:
  </p>
  __C5_SORTFLAVORS__
  <p>
    Both versions live in <code>&lt;algorithm&gt;</code>, distinguished by
    namespace and signature. <strong>Recommendation: use the new constrained
    algorithms whenever possible.</strong>
  </p>
</section>

<section id="ch5-everyday">
  <h2>45 · Solving everyday problems</h2>
  <p>
    A taste of the common scenarios the library solves (for a complete
    overview the book recommends the CppCon talk <em>105 STL Algorithms in
    Less Than an Hour</em> by Jonathan Boccara).
  </p>

  <h3>Iterating over a sequence</h3>
  <p>A short generic helper that works with any printable container:</p>
  __C5_PRINT__
  <p>
    <code>for_each()</code> calls the provided function once per element; the
    return value is ignored — ideal for side effects like printing. Its
    general sibling <code>transform()</code> <em>stores</em> the return value
    in an output sequence:
  </p>
  __C5_TRANSFORM__

  <h3>Generating elements</h3>
  __C5_FILL__
  __C5_GENERATE__
  <p>
    <code>generate()</code> calls a function per element (here
    <code>std::rand()</code>). The last generator: <code>std::iota()</code>
    from <code>&lt;numeric&gt;</code> fills increasing values:
  </p>
  __C5_IOTA__

  <h3>Sorting elements</h3>
  __C5_SORTEX__

  <h3>Finding elements</h3>
  <p>
    <code>find()</code> needs no sorted collection; worst case it inspects
    everything — <strong>O(n)</strong>. Not found? It returns
    <code>end()</code>:
  </p>
  __C5_FIND__

  <h3>Finding using binary search</h3>
  <p>
    If the collection is <strong>sorted</strong>, use
    <code>binary_search()</code>, <code>equal_range()</code>,
    <code>upper_bound()</code> or <code>lower_bound()</code> — on random-access
    containers guaranteed <strong>O(log n)</strong> (as Chapter 3 measured).
    The running example is a sorted vector:
  </p>
  <figure class="fig">
    <img src="__C5_FIG1__" alt="Row of seven sorted numbers 2 2 3 3 3 4 5">
    <figcaption>Figure 5.1: A sorted std::vector with seven elements (chapter, p. 138)</figcaption>
  </figure>
  __C5_BINSEARCH__
  <p>
    <code>lower_bound()</code> finds the <em>first</em> 3, and
    <code>upper_bound()</code> the element <em>past the last</em> 3 —
    <code>std::distance()</code> turns the iterator into an index:
  </p>
  __C5_LOWER__
  __C5_UPPER__
  <p>Both at once with <code>equal_range()</code>, the subrange of 3s:</p>
  __C5_EQUALRANGE__

  <h3>Testing for certain conditions</h3>
  <p>
    <code>all_of()</code>, <code>any_of()</code> and <code>none_of()</code>
    take a range, a unary predicate and an optional projection:
  </p>
  __C5_ANYALLNONE__
  <p>
    <em>"Once you get into the habit of using them, you will never look back
    and start writing these by hand again."</em>
  </p>

  <h3>Counting elements</h3>
  __C5_COUNT__
  <p>
    Linear — but on a sorted random-access container,
    <code>equal_range()</code> counts in <strong>O(log n)</strong>:
  </p>
  __C5_COUNTSORTED__

  <h3>Minimum, maximum, and clamping</h3>
  <p>
    Too often we hand-write mutable clamping code that
    <code>std::min()</code> / <code>std::max()</code> / (since C++17)
    <code>std::clamp()</code> express in one line:
  </p>
  __C5_CLAMP__
  <p>Extreme values of an unsorted sequence, with structured bindings:</p>
  __C5_MINMAX__
  <p>
    <code>min_element()</code> / <code>max_element()</code> return an
    <em>iterator</em> to the extreme element instead of the value:
  </p>
  __C5_MINELEMENT__
  <p>
    The runtime cost of every algorithm is specified in the C++ standard — to
    understand how those guarantees hold across <em>different containers</em>,
    we need iterators and ranges.
  </p>
</section>

<section id="ch5-iterators">
  <h2>46 · Iterators and ranges</h2>
  <p>
    <strong>Iterators are the glue between data structures and
    algorithms.</strong> Algorithms operate on iterators rather than container
    types, which makes them generic and container-agnostic. At its core an
    iterator is an object representing <strong>a position in a sequence</strong>
    with two responsibilities: <em>navigating</em> the sequence and
    <em>reading/writing</em> the value at the current position. C++'s
    differentiator: it <strong>mimics the syntax of raw memory pointers</strong>
    — step and dereference — even if internally it may be a heavy object
    walking a tree-like <code>std::map</code>.
  </p>

  <h3>Sentinel values and past-the-end iterators</h3>
  <p>
    A <strong>sentinel</strong> marks the end of a sequence (the
    <code>'\0'</code> of a C string is the classic example) so you can iterate
    without knowing the size in advance. Constrained algorithms take an
    iterator for the first element and a sentinel for the end — the only
    requirement is that the two can be compared:
  </p>
  __C5_SENTINELOP__
  <p>
    The trick is to use a <strong>past-the-end iterator</strong> as the
    sentinel — an iterator pointing at the imagined element <em>after</em> the
    last one:
  </p>
  __C5_ITERVEC__
  <figure class="fig">
    <img src="__C5_FIG2__" alt="Vector a b c d with begin at a and end one past d">
    <figcaption>The last iterator points past 'd' (chapter, p. 144)</figcaption>
  </figure>
  __C5_ITERLOOP__
  <p>
    Compare against the sentinel, but <strong>never dereference it</strong> —
    the same concept as with built-in C arrays:
  </p>
  __C5_CARRAY__

  <h3>Ranges</h3>
  <p>
    A <strong>range</strong> replaces iterator-sentinel pairs. The
    <code>&lt;ranges&gt;</code> header defines concepts like
    <code>input_range</code>, <code>random_access_range</code>, … all
    refinements of the most basic one:
  </p>
  __C5_RANGECONCEPT__
  <p>
    Any type exposing <code>begin()</code> and <code>end()</code> is a range.
    Standard containers return same-type iterators/sentinels (a
    <code>common_range</code>); C++20 views may not —
    <code>std::views::common</code> converts them. Because every standard
    container fulfills the range concept, constrained algorithms accept
    ranges directly:
  </p>
  __C5_RANGESCOUNT__

  <h3>Iterator categories</h3>
  <p>Navigation operations: <code>++</code>/<code>std::next</code>,
     <code>--</code>/<code>std::prev</code>, <code>+=</code>/<code>std::advance</code>;
     reading/writing by dereferencing (<code>*it</code>). Data sources such as
     files or network streams additionally imply a step on every read/write —
     you can only touch each position once. Different algorithms need
     different powers: counting needs read+step; filling needs write+step;
     binary search needs read+jump. These requirements are categorized into
     <strong>six iterator categories</strong>:</p>
  <figure class="fig">
    <img src="__C5_FIG3__" alt="Hierarchy diagram of the six iterator categories with arrows">
    <figcaption>Figure 5.2: The six iterator categories and their relation to each other (chapter, p. 147)</figcaption>
  </figure>
  <p>
    Arrows mean "also has all capabilities of the pointed-at category" — a
    bidirectional iterator can be passed where a forward iterator is required.
    The six concepts:
  </p>
  <ul>
    <li><code>std::input_iterator</code> — read only, step forward (once);
        one-pass algorithms like <code>std::count()</code>;
        <code>std::istream_iterator</code>;</li>
    <li><code>std::output_iterator</code> — write only, step forward (once);
        <code>std::ostream_iterator</code>;</li>
    <li><code>std::forward_iterator</code> — read/write, step forward,
        re-readable; <code>std::forward_list</code>;</li>
    <li><code>std::bidirectional_iterator</code> — plus step backward;
        <code>std::list</code>;</li>
    <li><code>std::random_access_iterator</code> — plus O(1) jump;
        <code>std::deque</code>;</li>
    <li><code>std::contiguous_iterator</code> — random access <em>and</em>
        contiguous memory: <code>std::string</code>, <code>std::vector</code>,
        <code>std::array</code>, <code>std::span</code>,
        <code>std::valarray</code>.</li>
  </ul>
  <p>
    These categories are how the standard ties an algorithm's
    <strong>time-complexity guarantee</strong> to the iterators it operates
    on — the same <code>O(log n)</code> binary search holds across different
    containers because the iterator category demands it.
  </p>
</section>

<section id="ch5-features">
  <h2>47 · Features of the standard algorithms</h2>

  <h3>Algorithms do not change the size of the container</h3>
  <p>
    <code>&lt;algorithm&gt;</code> functions only rearrange elements inside
    the given range — <strong>never add or delete</strong>. So
    <code>std::remove()</code> and <code>std::unique()</code> don't actually
    remove anything: they move the kept elements to the front and return the
    new end — followed by the erase step:
  </p>
  __C5_REMOVEERASE__
  <div class="figs">
    <figure class="fig">
      <img src="__C5_FIG4__" alt="Resulting vector after remove and erase">
      <figcaption>Result after remove() + erase() (p. 149)</figcaption>
    </figure>
    <figure class="fig">
      <img src="__C5_FIG5__" alt="Resulting vector after unique and erase">
      <figcaption>Result after unique() + erase() (p. 149)</figcaption>
    </figure>
  </div>
  <p>
    C++20's <code>std::erase()</code> / <code>std::erase_if()</code> do it in
    one call (Chapter 4). Also: algorithms that <em>produce</em> output can't
    allocate — the data must already exist:
  </p>

  <h3>Algorithms with output require allocated data</h3>
  __C5_OUTPUTCRASH__
  <p>Either preallocate …</p>
  __C5_OUTPUTRESIZE__
  <p>… or use insert iterators that enlarge the container while iterating:</p>
  __C5_OUTPUTINSERT__
  <p>
    And if you know the final size of a vector, <code>reserve()</code> first
    to avoid repeated reallocations.
  </p>

  <h3>Default comparisons — operator==() and operator&lt;()</h3>
  <p>
    Algorithms rely on <code>==</code> and <code>&lt;</code>. With the
    three-way comparison <code>&lt;=&gt;</code> the compiler generates both:
  </p>
  __C5_FLOWER__

  <h3>Custom comparator functions</h3>
  <p>
    When the default ordering isn't right (e.g. sort strings by length), pass
    a comparator — the <code>_if</code> variants take predicates:
  </p>
  __C5_CUSTOMCMP__

  <h3>Constrained algorithms use projections</h3>
  <p>
    The <code>std::ranges</code> versions replace most custom comparators
    with <strong>projections</strong> — a function extracting the key to
    compare on:
  </p>
  __C5_PROJECTIONS__
  <p>
    Projections can be lambdas combining several properties — order players
    by level, then health, without writing a comparison at all:
  </p>
  __C5_PLAYERPROJ__

  <h3>Algorithms require move operators not to throw</h3>
  <p>
    Algorithms shuffle elements with <code>std::swap()</code> and
    <code>std::move()</code> <strong>only if the move constructor/assignment
    are noexcept</strong> — otherwise elements are copied (the same strong
    exception-safety rule Chapter 4 saw in <code>vector</code>). If you
    implement moves, <code>std::swap()</code> uses them automatically.
  </p>

  <h3>Algorithms have complexity guarantees</h3>
  <p>
    Everything in <code>&lt;algorithm&gt;</code> is specified in big-O,
    allocates nothing, and never exceeds O(n log n) — algorithms that don't
    qualify are simply not included. A duplicates check, attempt one:
    O(n²)…
  </p>
  __C5_DUPO_N2__
  <p>
    …attempt two: copy + sort + <code>adjacent_find()</code> = O(n log n),
    but it allocates, so it can't be trusted not to throw — excluded too
    (exceptions: <code>stable_sort()</code>, <code>inplace_merge()</code>,
    <code>stable_partition()</code> may allocate):
  </p>
  __C5_DUPCOPY__

  <h3>Just as fast as the C library — often faster</h3>
  <p>
    <code>memcpy()</code>, <code>memmove()</code>, <code>memcmp()</code>,
    <code>memset()</code> are not faster than <code>std::copy()</code>,
    <code>std::equal()</code>, <code>std::fill()</code> — the modern standard
    library <em>resorts to those very C functions where plausible</em>, giving
    performance <em>and</em> type safety (and rightly refusing
    <code>memcpy</code> for non-trivially-copyable types). The star example:
    <strong><code>std::sort()</code> vs <code>qsort()</code></strong> —
    qsort's function-pointer comparator can't be inlined, the template's can.
  </p>
</section>

<section id="ch5-generic">
  <h2>48 · Writing and using generic algorithms</h2>
  <p>
    Transform a non-generic algorithm into a generic one, step by step. The
    starting point only works for <code>std::vector&lt;int&gt;</code>:
  </p>
  __C5_NONGENERIC__
  <p>Replace the container with two iterators and the type with a template parameter:</p>
  __C5_GENERICIT__
  <p>
    Then accept a range instead of a pair (abbreviated function-template
    syntax), moving <code>begin()</code>/<code>end()</code> inside:
  </p>
  __C5_GENERICRANGE__
  <p>Last step — constrain the parameter:</p>
  __C5_GENERICCONSTRAINED__
  <div class="callout">
    <b>The only requirement on your data structure:</b> it must expose
    <code>begin()</code> and <code>end()</code> (or be a range). That's how
    custom types join the whole algorithm ecosystem without combinatorial
    explosion.
  </div>

  <h3>Data structures usable by generic algorithms</h3>
  <p>
    A two-dimensional <code>Grid</code> built on a one-dimensional vector —
    rows exposed as iterator pairs:
  </p>
  __C5_GRID__
  <figure class="fig">
    <img src="__C5_FIG6__" alt="Grid cells mapped onto a flat vector with row iterator pairs">
    <figcaption>Figure 5.3: Two-dimensional grid built upon a one-dimensional vector (chapter, p. 158)</figcaption>
  </figure>
  __C5_GETROW__
  <p>The row pair plugs straight into standard algorithms:</p>
  __C5_GRIDUSE__
  <p>
    <code>std::pair</code> is clumsy though — nothing says first/second is a
    half-open range. The Ranges library (next chapter) offers strongly-typed
    alternatives:
  </p>
  __C5_GETROWSUBRANGE__
  __C5_GETROWCOUNTED__
  <p>…so constrained algorithms accept the row directly:</p>
  __C5_GRIDUSERANGES__
</section>

<section id="ch5-partial">
  <h2>49 · Best practices: constrained algorithms &amp; partial sorting</h2>
  <p><strong>Use the constrained algorithms</strong> (<code>std::ranges</code>):
     they support projections (no hand-written comparators), take ranges
     instead of iterator pairs, and — being constrained by concepts — produce
     <em>descriptive compile errors</em>. (The book itself uses the
     iterator-based forms in places because not all implementations supported
     the constrained ones at the time of writing.)</p>

  <h3>Sorting only for the data you need to retrieve</h3>
  <p>
    The library has three basic sorts — <code>sort()</code>,
    <code>partial_sort()</code>, <code>nth_element()</code> (plus variants
    like <code>stable_sort()</code>). Many tasks only need <em>part</em> of a
    sorted range: a <strong>median</strong> needs the middle value; a body
    scanner for the middle 80% needs two values at the 10% marks. A complete
    sort can often be avoided:
  </p>
  __C5_SORT3__
  <figure class="fig">
    <img src="__C5_FIG7__" alt="Range strip fully sorted by std::sort">
    <img src="__C5_FIG8__" alt="Range strip partially ordered by nth_element">
    <img src="__C5_FIG9__" alt="Range strip partially ordered by partial_sort">
    <img src="__C5_FIG10__" alt="Range strip showing non-sorted remainder">
    <figcaption>Sorted and non-sorted elements of a range using different algorithms (chapter, p. 161)</figcaption>
  </figure>
  <p>Complexity with <em>m</em> = the sub-range fully sorted:</p>
  <table class="btable">
    <caption>Table 5.2: Algorithmic complexity (chapter, p. 161)</caption>
    <tr><th>Algorithm</th><th>Complexity</th></tr>
    <tr><td><code>std::sort()</code></td><td>O(n log n)</td></tr>
    <tr><td><code>std::partial_sort()</code></td><td>O(n log m)</td></tr>
    <tr><td><code>std::nth_element()</code></td><td>O(n)</td></tr>
  </table>
  <p>
    Combine them to inspect parts of a range <em>as if</em> it were fully
    sorted — many ways to avoid sorting everything:
  </p>
  __C5_SORT3COMBINE__
  <figure class="fig">
    <img src="__C5_FIG7__" alt="Range strip fully sorted reference row">
    <img src="__C5_FIG11__" alt="Combination of nth_element and partial_sort result">
    <img src="__C5_FIG12__" alt="Second combination result strip">
    <img src="__C5_FIG13__" alt="Third combination result strip">
    <figcaption>Combining algorithms and corresponding partially ordered results (chapter, p. 162)</figcaption>
  </figure>
  <p>
    Performance on <strong>10,000,000 random ints</strong> (author's machine):
  </p>
  <table class="btable">
    <caption>Table 5.3: Benchmark results for partial sort algorithms (chapter, p. 163)</caption>
    <tr><th>Operation</th><th>Code (r = the range)</th><th>Time (Speedup)</th></tr>
    <tr><td>Sort</td><td><code>std::sort(r.begin(), r.end());</code></td><td>760 ms (1.0x)</td></tr>
    <tr><td>Find median</td><td><code>auto it = r.begin() + r.size() / 2;<br>std::nth_element(r.begin(), it, r.end());</code></td><td>83 ms (9.2x)</td></tr>
    <tr><td>Sort first tenth of range</td><td><code>auto it = r.begin() + r.size() / 10;<br>std::partial_sort(r.begin(), it, r.end());</code></td><td>378 ms (2.0x)</td></tr>
  </table>
</section>

<section id="ch5-loops">
  <h2>50 · Use standard algorithms over raw for-loops</h2>
  <p>
    Complex algorithms are usually <em>combinations</em> of a few simple
    standard algorithms (<code>transform</code>, <code>any_of</code>,
    <code>copy_if</code>, <code>find</code>, …). Four reasons to prefer them:
  </p>
  <ul>
    <li><strong>Performance</strong> — even "trivial" algorithms are optimally designed in non-obvious ways;</li>
    <li><strong>Safety</strong> — hand loops overlook corner cases;</li>
    <li><strong>Future-proof</strong> — swap in SIMD/parallel/GPU versions later (Chapter 14) without touching call sites;</li>
    <li><strong>Documentation</strong> — the algorithm's name states the intent.</li>
  </ul>

  <h3>Example 1: Readability issues and mutable variables</h3>
  <p>From a real code base (names disguised) — nested loop with a mutable flag:</p>
  __C5_CONFLICTLOOP__
  <p>
    Hard to grasp when/why <code>conflicting</code> becomes true. The
    algorithm version: <strong>no mutable variables</strong>, the condition
    is the predicate:
  </p>
  __C5_CONFLICTALGO__

  <h3>Example 2: Unfortunate exceptions and performance problems</h3>
  <p>
    Task: move the first <em>n</em> elements from the front of a container to
    the back:
  </p>
  <figure class="fig">
    <img src="__C5_FIG14__" alt="Range with first three elements highlighted to move to the back">
    <figcaption>Figure 5.4: Moving the first three elements to the back of a range (chapter, p. 165)</figcaption>
  </figure>
  <p><strong>Approach 1 — a traditional for-loop.</strong> Copy while
     iterating, then erase — looks plausible:</p>
  __C5_MOVEAPPROACH1__
  <figure class="fig">
    <img src="__C5_FIG15__" alt="Diagram of reallocation during emplace_back invalidating iterators">
    <figcaption>Figure 5.5: Allocating and deallocating in order to move elements to the back of a range (chapter, p. 166)</figcaption>
  </figure>
  <p>
    <strong>Severe problem:</strong> if <code>emplace_back()</code>
    reallocates mid-iteration, iterator <code>it</code> dangles —
    <strong>undefined behavior</strong>, best case a crash.
  </p>
  <p><strong>Approach 2 — index-based, safe but O(n²) on lists.</strong>
     No crash, but <code>std::next(it, i)</code> is O(i) on
     <code>std::list</code> and invoked every step:</p>
  __C5_MOVEAPPROACH2__
  <p>
    Limitations: doesn't work with fixed-size containers
    (<code>std::array</code> — no <code>emplace_back</code>), and may throw
    on allocation.
  </p>
  <p><strong>Approach 3 — find the suitable standard algorithm.</strong>
     <code>std::rotate()</code> does exactly this job:</p>
  __C5_MOVEAPPROACH3__
  <p>
    Advantages: no allocation (no throw), works with <code>std::array</code>,
    <strong>O(n) regardless of the container</strong>, and may be
    hardware-optimized. Real-world code contains approaches 1 and 2 all the
    time — while the library waits to solve the problem.
  </p>

  <h3>Example 3: Exploiting the standard library optimizations</h3>
  <p>The obvious implementation of find:</p>
  __C5_FINDSLOW__
  <p>
    In GNU libstdc++ (used by gcc), with random-access iterators
    (<code>vector</code>, <code>string</code>, <code>deque</code>,
    <code>array</code>), <code>std::find()</code> — implemented via
    <code>find_if()</code> — has its main loop <strong>unrolled into chunks
    of four</strong>:
  </p>
  __C5_FINDFAST__
  <table class="btable">
    <caption>Table 5.5: find_fast() uses optimizations found in libstdc++. Find an integer in a std::vector of 10,000,000 elements (chapter, p. 169)</caption>
    <tr><th>Algorithm</th><th>Time</th><th>Speedup</th></tr>
    <tr><td><code>find_slow()</code></td><td>3.06 ms</td><td>1.00x</td></tr>
    <tr><td><code>find_fast()</code></td><td>3.26 ms</td><td>1.07x</td></tr>
  </table>
  <p class="note" style="font-size:13.5px; color:var(--muted)">
    <em>Note:</em> the book's text states find_fast is ~1.07× faster, so the
    two times in the printed table appear transposed (3.26 ms → 3.06 ms
    would give exactly 1.07×). Either way: <strong>"slightly — and by
    slightly I really mean slightly; but you get it for free."</strong>
    The same unrolled <code>find_if()</code> backs <code>any_of()</code>,
    <code>all_of()</code>, <code>none_of()</code>, <code>search()</code>,
    <code>remove_if()</code> and more.
  </p>
  <p>
    <strong>"Compare with zero" optimization:</strong> the trip count runs
    <em>backward</em> so the loop compares against zero — on x86 that's
    <code>test</code> instead of <code>cmp</code>:
  </p>
  __C5_CMPZERO__
  <table class="btable">
    <caption>Table 5.6: The difference in assembly output, gcc 9.2 (chapter, p. 170)</caption>
    <tr><th>Action</th><th>C++</th><th>Assembler x86</th></tr>
    <tr><td>Compare with zero</td><td><code>auto cmp_zero(size_t val) {<br>&nbsp;&nbsp;return val &gt; 0;<br>}</code></td><td><code>test edi, edi<br>setne al<br>ret</code></td></tr>
    <tr><td>Compare with the other value</td><td><code>auto cmp_val(size_t val) {<br>&nbsp;&nbsp;return val &gt; 42;<br>}</code></td><td><code>cmp edi, 42<br>setba al<br>ret</code></td></tr>
  </table>
  <div class="callout warn">
    <b>Do not rearrange your handmade loops</b> to chase this kind of
    optimization unless it's a (very) hot spot — it destroys readability.
    Let the algorithms handle these tricks.
  </div>

  <h3>Avoiding container copies</h3>
  <p>
    The chapter's closing problem: combining algorithms forces copies. To
    find the second-year student with the highest score:
  </p>
  __C5_STUDENT__
  __C5_GETMAXSCORE__
  <p>
    Tempting to hand-roll a custom algorithm — but the next chapter shows
    the real fix: <strong>composing algorithms</strong> is the key motivation
    for the Ranges library.
  </p>
</section>

<section id="ch5-takeaways">
  <h2>51 · Chapter 5 — key takeaways</h2>
  <ol>
    <li><strong>Algorithms as building blocks:</strong> for_each/transform,
        fill/generate/iota, sort, find, the binary-search family,
        all/any/none_of, count, min/max/clamp — each with its standard-specified
        complexity;</li>
    <li><strong>Two flavors:</strong> classic iterator-pair
        (<code>std::sort</code>) and C++20 constrained
        (<code>std::ranges::sort</code>) — prefer the constrained ones:
        ranges instead of pairs, projections instead of comparators,
        concept-checked with descriptive errors;</li>
    <li><strong>Iterators are the glue</strong> — six categories from
        input to contiguous; the category an algorithm requires is exactly
        what its complexity guarantee rests on; ranges wrap
        iterator+sentinel pairs behind <code>begin()</code>/<code>end()</code>;</li>
    <li><strong>Algorithms never change container size</strong>
        (remove/unique + erase, or C++20 <code>std::erase</code>), never
        allocate for output (preallocate or use insert iterators), compare
        with <code>==</code>/<code>&lt;</code> (or a projection), and only
        move when moves are <code>noexcept</code>;</li>
    <li><strong>Complexity club rules:</strong> no allocation, never worse
        than O(n log n) — that's why <code>contains_duplicates</code> O(n²)
        and copy+sort versions don't qualify;</li>
    <li><strong>Generic by design:</strong> any type exposing
        begin/end (or a range) plugs into the whole ecosystem —
        <code>Grid</code> rows as pairs, subranges or
        <code>views::counted()</code>;</li>
    <li><strong>Sort only what you need:</strong> median →
        <code>nth_element</code> (O(n), 9.2× in the book's benchmark),
        first tenth → <code>partial_sort</code> (O(n log m), 2.0×) instead
        of full sort;</li>
    <li><strong>Algorithms beat hand loops:</strong> safer (the
        reallocation UB story), O(n) via <code>rotate</code> vs O(n²) index
        loops, plus libstdc++'s unrolling/compare-with-zero you get for
        free — readability first, don't hand-optimize;</li>
    <li><strong>Copies when composing</strong> remain the open problem —
        fixed in Chapter 6 by composing with views.</li>
  </ol>
</section>

<section id="ch5-demo">
  <h2>52 · Live demo — run Chapter 5's code</h2>
  <p>
    The same sandbox: <code>g++ -std=c++20 -O1</code>, real timings on your
    machine. Six presets covering the chapter's core claims — every output
    trace matches the book's expected results.
  </p>
  <div class="demo-box" data-demo="ch5">
    <div class="demo-head">
      <div class="presets"></div>
      <div class="status"></div>
    </div>
    <textarea class="code-area" spellcheck="false" aria-label="C++ source code"></textarea>
    <div class="demo-actions">
      <button class="run">▶ Run</button>
      <button class="reset">↺ Reset</button>
    </div>
    <pre class="output"></pre>
    <p class="note"></p>
  </div>
</section>
"""

REPLACEMENTS = {
    "__C5_SORTFLAVORS__": lambda: H.block("C++ — iterator-based and constrained", SORT_FLAVORS),
    "__C5_PRINT__": lambda: H.block("C++", PRINT),
    "__C5_TRANSFORM__": lambda: H.block("C++", TRANSFORM),
    "__C5_FILL__": lambda: H.block("C++", FILL),
    "__C5_GENERATE__": lambda: H.block("C++", GENERATE),
    "__C5_IOTA__": lambda: H.block("C++", IOTA),
    "__C5_SORTEX__": lambda: H.block("C++", SORT_EX),
    "__C5_FIND__": lambda: H.block("C++", FIND),
    "__C5_BINSEARCH__": lambda: H.block("C++", BINSEARCH),
    "__C5_LOWER__": lambda: H.block("C++", LOWER),
    "__C5_UPPER__": lambda: H.block("C++", UPPER),
    "__C5_EQUALRANGE__": lambda: H.block("C++", EQUAL_RANGE),
    "__C5_ANYALLNONE__": lambda: H.block("C++", ANY_ALL_NONE),
    "__C5_COUNT__": lambda: H.block("C++", COUNT),
    "__C5_COUNTSORTED__": lambda: H.block("C++", COUNT_SORTED),
    "__C5_CLAMP__": lambda: H.block("C++ — three variants", CLAMP),
    "__C5_MINMAX__": lambda: H.block("C++", MINMAX),
    "__C5_MINELEMENT__": lambda: H.block("C++", MIN_ELEMENT),
    "__C5_SENTINELOP__": lambda: H.block("C++", SENTINEL_OP),
    "__C5_ITERVEC__": lambda: H.block("C++", ITER_VEC),
    "__C5_ITERLOOP__": lambda: H.block("C++", ITER_LOOP),
    "__C5_CARRAY__": lambda: H.block("C++", C_ARRAY),
    "__C5_RANGECONCEPT__": lambda: H.block("C++20", RANGE_CONCEPT),
    "__C5_RANGESCOUNT__": lambda: H.block("C++20", RANGES_COUNT),
    "__C5_REMOVEERASE__": lambda: H.block("C++ — remove and unique", REMOVE_ERASE),
    "__C5_OUTPUTCRASH__": lambda: H.block("C++ — the crash", OUTPUT_CRASH),
    "__C5_OUTPUTRESIZE__": lambda: H.block("C++ — preallocate", OUTPUT_RESIZE),
    "__C5_OUTPUTINSERT__": lambda: H.block("C++ — insert iterators", OUTPUT_INSERT),
    "__C5_FLOWER__": lambda: H.block("C++", FLOWER),
    "__C5_CUSTOMCMP__": lambda: H.block("C++", CUSTOM_CMP),
    "__C5_PROJECTIONS__": lambda: H.block("C++20 — the same with projections", PROJECTIONS),
    "__C5_PLAYERPROJ__": lambda: H.block("C++20", PLAYER_PROJ),
    "__C5_DUPO_N2__": lambda: H.block("C++", DUP_O_N2),
    "__C5_DUPCOPY__": lambda: H.block("C++", DUP_COPY),
    "__C5_NONGENERIC__": lambda: H.block("C++", NON_GENERIC),
    "__C5_GENERICIT__": lambda: H.block("C++", GENERIC_IT),
    "__C5_GENERICRANGE__": lambda: H.block("C++", GENERIC_RANGE),
    "__C5_GENERICCONSTRAINED__": lambda: H.block("C++20", GENERIC_CONSTRAINED),
    "__C5_GRID__": lambda: H.block("C++", GRID),
    "__C5_GETROW__": lambda: H.block("C++", GET_ROW),
    "__C5_GRIDUSE__": lambda: H.block("C++", GRID_USE),
    "__C5_GETROWSUBRANGE__": lambda: H.block("C++20 — strongly typed range", GET_ROW_SUBRANGE),
    "__C5_GETROWCOUNTED__": lambda: H.block("C++20 — the lazy version", GET_ROW_COUNTED),
    "__C5_GRIDUSERANGES__": lambda: H.block("C++20", GRID_USE_RANGES),
    "__C5_SORT3__": lambda: H.block("C++ — three ways to sort", SORT3),
    "__C5_SORT3COMBINE__": lambda: H.block("C++ — combining them", SORT3_COMBINE),
    "__C5_CONFLICTLOOP__": lambda: H.block("C++ — original for-loop", CONFLICT_LOOP),
    "__C5_CONFLICTALGO__": lambda: H.block("C++20 — standard algorithms", CONFLICT_ALGO),
    "__C5_MOVEAPPROACH1__": lambda: H.block("C++ — approach 1 (UB!)", MOVE_APPROACH1),
    "__C5_MOVEAPPROACH2__": lambda: H.block("C++ — approach 2", MOVE_APPROACH2),
    "__C5_MOVEAPPROACH3__": lambda: H.block("C++ — approach 3", MOVE_APPROACH3),
    "__C5_FINDSLOW__": lambda: H.block("C++", FIND_SLOW),
    "__C5_FINDFAST__": lambda: H.block("C++ — from GNU libstdc++", FIND_FAST),
    "__C5_CMPZERO__": lambda: H.block("C++", CMP_ZERO),
    "__C5_STUDENT__": lambda: H.block("C++", STUDENT),
    "__C5_GETMAXSCORE__": lambda: H.block("C++", GET_MAX_SCORE),
    **{f"__C5_FIG{i}__": (lambda i=i: FIG5[i]) for i in range(1, 16)},
}


def build_ch5_body() -> str:
    """Assemble the chapter-5 HTML with all listings/figures embedded."""
    body = CH5_BODY
    for ph, fn in REPLACEMENTS.items():
        body = body.replace(ph, fn())
    return body
