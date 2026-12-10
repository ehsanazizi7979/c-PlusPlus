"""Chapter 4 content for chapter1-summary.html.

All code listings are transcribed from Chapter 4, "Data Structures"
(book pages 99-132) of C++ High Performance, Second Edition
(Andrist & Sehr, Packt 2020), from the PDF stored in this repository.
"""
import build_html as H  # noqa: E402  (helpers: block, duo, data_uri)

# ---------------------------------------------------------------- figures ---
FIG4 = {
    1: H.data_uri("fig4_1_cells.png"),
    2: H.data_uri("fig4_2_cores.png"),
    3: H.data_uri("fig4_3_matrix.png"),
    4: H.data_uri("fig4_4_2d1d.png"),
    5: H.data_uri("fig4_5_stride1.png"),
    6: H.data_uri("fig4_6_stride.png"),
    7: H.data_uri("fig4_7_vecsize.png"),
    8: H.data_uri("fig4_8_deque.png"),
    9: H.data_uri("fig4_9_list.png"),
    10: H.data_uri("fig4_10_fwdlist.png"),
    11: H.data_uri("fig4_11_tree.png"),
    12: H.data_uri("fig4_12_buckets.png"),
    13: H.data_uri("fig4_13_strview.png"),
    14: H.data_uri("fig4_14_linearcheck.png"),
    15: H.data_uri("fig4_15_user.png"),
    16: H.data_uri("fig4_16_authsep.png"),
    17: H.data_uri("fig4_17_uservec.png"),
    18: H.data_uri("fig4_18_parallel.png"),
}

# --------------------------------------------------------------- listings ---
SYSCTL = r"""sysctl -a hw

hw.memsize: 17179869184
hw.cachelinesize: 64
hw.l1icachesize: 32768
hw.l1dcachesize: 32768
hw.l2cachesize: 262144
hw.l3cachesize: 8388608"""

LATENCY = r"""Latency numbers (extract from Peter Norvig's "Teach yourself
programming in ten years", 2001; full table credited to Jeff Dean):

L1 cache reference        0.5 ns
L2 cache reference          7 ns
Main memory reference     100 ns"""

THRASH = r"""constexpr auto kL1CacheCapacity = 32768; // The L1 Data cache size
constexpr auto kSize = kL1CacheCapacity / sizeof(int);
using MatrixType = std::array<std::array<int, kSize>, kSize>;
auto cache_thrashing(MatrixType& matrix) {
  auto counter = 0;
  for (auto i = 0; i < kSize; ++i) {
    for (auto j = 0; j < kSize; ++j) {
      matrix[i][j] = counter++;
    }
  }
}"""

THRASH_CHANGED = r"""// ...by only changing the line in the inner loop, the time
// increases from 40 ms to over 800 ms:
matrix[j][i] = counter++;"""

PERSON_MOVES = r"""Person(Person&& other) {         // Will be copied
   // ...
}
Person(Person&& other) noexcept { // Will be moved
   // ...
}"""

STATIC_ASSERT = r"""static_assert(std::is_nothrow_move_constructible<Person>::value);"""

EMPLACE = r"""persons.emplace_back("John", 65);"""

ERASE = r"""auto v = std::vector{-1, 5, 2, -3, 4, -5, 5};
std::erase(v, 5);                               // v: [-1,2,-3,4,-5]
std::erase_if(v, [](auto x) { return x < 0; }); // v: [2, 4]"""

ARRAY_OK = r"""auto a = std::array<int, 16>{};
auto b = std::array<int, 1024>{};

// a and b are not the same type, so the size must be specified:
auto f(const std::array<int, 1024>& input) {
  // ...
}

f(a);  // Does not compile, f requires an int array of size 1024"""

ARRAY_DECAY = r"""// input looks like an array, but is in fact a pointer
auto f(const int input[]) {
  // ...
}

int a[16];
int b[1024];
f(a); // Compiles, but unsafe"""

FILE_READ = r"""auto in = std::ifstream{"file.txt", std::ios::binary | std::ios::ate};
if (in.is_open()) {
  auto size = in.tellg();
  auto content = std::string(size, '\0');
  in.seekg(0);
  in.read(&content[0], size);
  // "content" now contains the entire file
}"""

BAD_HASH = r"""auto my_hash = [](const Person& person) {
  return 47; // Bad, don't do this!
};"""

PERSON_EQ = r"""auto person_eq = [](const Person& lhs, const Person& rhs) {
  return lhs.name() == rhs.name() && lhs.age() == rhs.age();
};"""

PERSON_HASH = r"""#include <boost/functional/hash.hpp>
auto person_hash = [](const Person& person) {
  auto seed = size_t{0};
  boost::hash_combine(seed, person.name());
  boost::hash_combine(seed, person.age());
  return seed;
};"""

SET_CREATE = r"""using Set = std::unordered_set<Person, decltype(person_hash),
                               decltype(person_eq)>;
auto persons = Set{100, person_hash, person_eq};"""

DOCUMENT = r"""class Document {
public:
  Document(std::string title) : title_{std::move(title)} {}
private:
  std::string title_;
  // ...
};"""

HIT = r"""struct Hit {
  float rank_{};
  std::shared_ptr<Document> document_;
};"""

SORT_HITS_A = r"""template<typename It>
auto sort_hits(It begin, It end, size_t m) -> std::vector<Hit> {
  auto cmp = [](const Hit& a, const Hit& b) {
    return a.rank_ > b.rank_; // Note, we are using greater than
  };
  auto queue = std::priority_queue<Hit, std::vector<Hit>,
                                   decltype(cmp)>{cmp};"""

SORT_HITS_B = r"""  for (auto it = begin; it != end; ++it) {
    if (queue.size() < m) {
      queue.push(*it);
    }
    else if (it->rank_ > queue.top().rank_) {
      queue.pop();
      queue.push(*it);
    }
  }"""

SORT_HITS_C = r"""  auto result = std::vector<Hit>{};
  while (!queue.empty()) {
    result.push_back(queue.top());
    queue.pop();
  }
  std::reverse(result.begin(), result.end());
  return result;
} // end of sort_hits()"""

SV_STRING = r"""auto some_func(const std::string& s) {
  // process s ...
}
some_func("A string literal"); // Creates a std::string"""

SV_VIEW = r"""auto some_func(std::string_view s) { // Pass by value
  // process s ...
}
some_func("A string literal");       // No std::string constructed"""

SPAN_F1 = r"""// buffer looks like an array, but is in fact a pointer
auto f1(float buffer[]) {
  const auto n = std::size(buffer);   // Does not compile!
  for (auto i = 0u; i < n; ++i) {     // Size is lost!
    // ...
  }
}"""

SPAN_F2 = r"""auto f2(float buffer[], size_t n) {
  for (auto i = 0u; i < n; ++i) {
    // ...
  }
}

// The call site of f2() — error-prone and tedious:
float a[256];
f2(a, 256);
f2(a, sizeof(a)/sizeof(a[0])); // A common tedious pattern
f2(a, std::size(a));"""

SPAN_F3 = r"""auto f3(std::span<float> buffer) {  // Pass by value
  for (auto&& b : buffer) {         // Range-based for-loop
    // ...
  }
}

float a[256];
f3(a);          // OK! Array is passed as a span with size
auto v = std::vector{1.f, 2.f, 3.f, 4.f};
f3(v);          // OK!"""

CONTAINS = r"""auto bag = std::multiset<std::string>{}; // Our bag-of-words
// Fill bag with words ...
auto word = std::string{"bayes"};       // Our word we want to find

if (bag.count(word) > 0) {              // Counts ALL matches - overhead
  // ...
}
if (bag.find(word) != bag.end()) {      // Returns all matches - overhead
  // ...
}
if (bag.lower_bound(word) != bag.end()) { // Pre-C++20 recommendation
  // ...
}
if (bag.contains(word)) { // C++20: efficient and with clear intent
  // ...
}"""

SMALL_BIG = r"""struct SmallObject {
  std::array<char, 4> data_{};
  int score_{std::rand()};
};

struct BigObject {
 std::array<char, 256> data_{};
 int score_{std::rand()};
};"""

SIZEOF_OUT = r"""std::cout << sizeof(SmallObject); // Possible output is 8
std::cout << sizeof(BigObject);   // Possible output is 260"""

MILLION = r"""auto small_objects = std::vector<SmallObject>(1'000'000);
auto big_objects = std::vector<BigObject>(1'000'000);"""

SUM_SCORES = r"""template <class T>
auto sum_scores(const std::vector<T>& objects) {
  ScopedTimer t{"sum_scores"};    // See chapter 3

  auto sum = 0;
  for (const auto& obj : objects) {
    sum += obj.score_;
  }
  return sum;
}"""

SUM_CALLS = r"""auto sum = 0;
sum += sum_scores(small_objects);
sum += sum_scores(big_objects);
// On the author's machine: ~1 ms small vs ~10 ms big"""

USER = r"""struct User {
  std::string name_;
  std::string username_;
  std::string password_;
  std::string security_question_;
  std::string security_answer_;
  short level_{};
  bool is_playing_{};
};"""

NUM_LEVEL = r"""auto num_users_at_level(const std::vector<User>& users, short level) {
  ScopedTimer t{"num_users_at_level (using 128 bytes User)"};

  auto num_users = 0;
  for (const auto& user : users)
    if (user.level_ == level)
      ++num_users;
  return num_users;
}"""

NUM_PLAYING = r"""auto num_playing_users(const std::vector<User>& users) {
  ScopedTimer t{"num_playing_users (using 128 bytes User)"};

  return std::count_if(users.begin(), users.end(),
    [](const auto& user) {
      return user.is_playing_;
    });
}"""

OUT_128 = r"""11 ms num_users_at_level (using 128 bytes User)
10 ms num_playing_users (using 128 bytes User)"""

AUTH_SPLIT = r"""struct AuthInfo {
  std::string username_;
  std::string password_;
  std::string security_question_;
  std::string security_answer_;
};

struct User {
  std::string name_;
  std::unique_ptr<AuthInfo> auth_info_;
  short level_{};
  bool is_playing_{};
};"""

OUT_40 = r"""4 ms num_users_at_level with User
3 ms num_playing_users with User"""

PAR_LEVEL = r"""auto num_users_at_level(const std::vector<int>& users, short level) {
  ScopedTimer t{"num_users_at_level using int vector"};
  return std::count(users.begin(), users.end(), level);
}"""

PAR_PLAYING = r"""auto num_playing_users(const std::vector<bool>& users) {
  ScopedTimer t{"num_playing_users using vector<bool>"};
  return std::count(users.begin(), users.end(), true);
}"""

PAR_SETUP = r"""auto users = std::vector<User>(1'000'000);
auto levels = std::vector<short>(1'000'000);
auto playing_users = std::vector<bool>(1'000'000);

// Initialize data
// ...

auto num_at_level_5 = num_users_at_level(levels, 5);
auto num_playing = num_playing_users(playing_users);
// Counting with the levels array: ~0.7 ms (vs 11 ms with 128-byte User)
// Counting with vector<bool>:      ~0.03 ms (bit array!)"""

# ------------------------------------------------------- demo presets (JS) ---
PRESETS4 = {
    "thrash": {
        "label": "Cache thrashing (p. 102)",
        "expect": "run",
        "note": "Book p. 102: filling a matrix with matrix[i][j] (stride-1, "
                "spatial locality) versus matrix[j][i] (large stride, cache "
                "miss every access). The chapter measured 40 ms vs 800 ms; "
                "here the same ~20x gap appears (2048×2048 instead of the "
                "book's 8192×8192 to keep the demo light).",
        "code": r"""#include <vector>
#include <chrono>
#include <iostream>

// Book, p.102 - cache thrashing: row-major vs column-major access
constexpr auto kSize = 2048;  // the book uses 8192 = L1 size / sizeof(int)

template <class F>
double time_ms(F&& f) {
  auto t0 = std::chrono::steady_clock::now();
  f();
  auto t1 = std::chrono::steady_clock::now();
  return std::chrono::duration<double, std::milli>(t1 - t0).count();
}

int main() {
  auto matrix = std::vector<int>(size_t(kSize) * kSize);

  // Fast version: matrix[i][j] - sequential, stride-1 accesses
  auto fast = time_ms([&] {
    auto counter = 0;
    for (auto i = 0; i < kSize; ++i)
      for (auto j = 0; j < kSize; ++j)
        matrix[size_t(i) * kSize + j] = counter++;
  });

  // Slow version: matrix[j][i] - large stride, cache miss every time
  auto slow = time_ms([&] {
    auto counter = 0;
    for (auto i = 0; i < kSize; ++i)
      for (auto j = 0; j < kSize; ++j)
        matrix[size_t(j) * kSize + i] = counter++;
  });

  std::cout << "matrix[i][j] (row-major):    " << fast << " ms\n";
  std::cout << "matrix[j][i] (cache misses): " << slow << " ms\n";
  std::cout << "slowdown: x" << slow / fast << "\n";
  std::cout << "(book: 40 ms vs over 800 ms)\n";
}""",
    },
    "smallbig": {
        "label": "Small vs big objects (pp. 123–124)",
        "expect": "run",
        "note": "Book pp. 123–124: summing scores of 1M 8-byte objects "
                "versus 1M 260-byte objects — the large vector streams far "
                "more memory through the cache hierarchy. The chapter "
                "measured ~1 ms vs ~10 ms; expect a similar ~10x here.",
        "code": r"""#include <vector>
#include <array>
#include <cstdlib>
#include <chrono>
#include <iostream>

// Book, pp.123-124 - iterating small vs big objects
struct SmallObject {
  std::array<char, 4> data_{};
  int score_{std::rand()};
};

struct BigObject {
  std::array<char, 256> data_{};
  int score_{std::rand()};
};

template <class F>
double time_ms(F&& f) {
  auto t0 = std::chrono::steady_clock::now();
  f();
  auto t1 = std::chrono::steady_clock::now();
  return std::chrono::duration<double, std::milli>(t1 - t0).count();
}

template <class T>
auto sum_scores(const std::vector<T>& objects, long long& out) {
  out = 0;
  for (const auto& obj : objects)
    out += obj.score_;
}

int main() {
  auto small_objects = std::vector<SmallObject>(1'000'000);
  auto big_objects = std::vector<BigObject>(1'000'000); // ~260 MB
  std::cout << "sizeof SmallObject = " << sizeof(SmallObject)
            << ", sizeof BigObject = " << sizeof(BigObject) << "\n";

  long long ss = 0, sb = 0;
  auto t1 = time_ms([&] { sum_scores(small_objects, ss); });
  auto t2 = time_ms([&] { sum_scores(big_objects, sb); });
  std::cout << "sum small: " << t1 << " ms   sum big: " << t2
            << " ms   x" << t2 / t1 << "\n";
  std::cout << "checksums: " << ss << " " << sb << "\n";
}""",
    },
    "user": {
        "label": "Shrinking the User class (pp. 125–127)",
        "expect": "run",
        "note": "Book pp. 125–127: iterating 1M users — a fat class (5 "
                "strings) versus a split class with a pointer to AuthInfo. "
                "The chapter went 11 ms → 4 ms (128 → 40 bytes); here you'll "
                "see sizeof 168 → 48 (libstdc++ strings) with a similar "
                "multi-x iteration speedup.",
        "code": r"""#include <vector>
#include <string>
#include <memory>
#include <chrono>
#include <iostream>

// Book, pp.125-127 - shrink the class to speed up iteration
struct UserFull {
  std::string name_;
  std::string username_;
  std::string password_;
  std::string security_question_;
  std::string security_answer_;
  short level_{};
  bool is_playing_{};
};

struct AuthInfo {
  std::string username_;
  std::string password_;
  std::string security_question_;
  std::string security_answer_;
};

struct User {
  std::string name_;
  std::unique_ptr<AuthInfo> auth_info_;
  short level_{};
  bool is_playing_{};
};

template <class F>
double time_ms(F&& f) {
  auto t0 = std::chrono::steady_clock::now();
  f();
  auto t1 = std::chrono::steady_clock::now();
  return std::chrono::duration<double, std::milli>(t1 - t0).count();
}

template <class T>
auto num_users_at_level(const std::vector<T>& users, short level) {
  auto n = 0;
  for (const auto& u : users)
    if (u.level_ == level) ++n;
  return n;
}

int main() {
  auto full = std::vector<UserFull>(1'000'000);
  auto small = std::vector<User>(1'000'000);
  for (int i = 0; i < 1'000'000; ++i) {
    full[i].level_ = i % 20;
    small[i].level_ = i % 20;
  }
  std::cout << "sizeof full User = " << sizeof(UserFull)
            << ", split User = " << sizeof(User) << "\n";

  int a = 0, b = 0;
  auto t1 = time_ms([&] { a = num_users_at_level(full, (short)5); });
  auto t2 = time_ms([&] { b = num_users_at_level(small, (short)5); });
  std::cout << "count with full User:  " << t1 << " ms (" << a << " users)\n";
  std::cout << "count with split User: " << t2 << " ms (" << b << " users)\n";
  std::cout << "speedup: x" << t1 / t2 << "\n";
}""",
    },
    "stringview": {
        "label": "string_view substr (pp. 117–119)",
        "expect": "run",
        "note": "Book pp. 117–119: string_view::substr() is O(1) — just a "
                "pointer and size — while std::string::substr() must copy "
                "and null-terminate, O(n). Taking 100k substrings of a "
                "1000-char string makes the difference measurable; string_view "
                "also never allocates.",
        "code": r"""#include <string>
#include <string_view>
#include <chrono>
#include <iostream>

// Book, pp.117-119 - avoiding copies with string_view
template <class F>
double time_ms(F&& f) {
  auto t0 = std::chrono::steady_clock::now();
  f();
  auto t1 = std::chrono::steady_clock::now();
  return std::chrono::duration<double, std::milli>(t1 - t0).count();
}

int main() {
  auto s = std::string(1000, 'x');
  std::string_view sv{s};

  std::string sink;
  auto t1 = time_ms([&] {          // O(n): copies + null terminator
    for (int i = 0; i < 100'000; ++i)
      sink = s.substr(100, 100);
  });
  std::string_view vsink;
  auto t2 = time_ms([&] {          // O(1): pointer arithmetic only
    for (int i = 0; i < 100'000; ++i)
      vsink = sv.substr(100, 100);
  });
  std::cout << "100k std::string::substr:    " << t1 << " ms\n";
  std::cout << "100k string_view::substr:    " << t2 << " ms  (x"
            << t1 / t2 << ")\n";
  std::cout << "view points into the string: "
            << (vsink.data() == s.data() + 100 ? "yes" : "no") << "\n";
}""",
    },
    "sorthits": {
        "label": "Top-m hits with priority_queue (pp. 115–117)",
        "expect": "run",
        "note": "Book pp. 115–117: keep only the m best hits while iterating "
                "with plain forward iterators — O(n log m) time, O(m) memory "
                "— instead of sorting everything. The min-heap keeps the "
                "lowest-ranked kept hit at the top for cheap replacement.",
        "code": r"""#include <vector>
#include <string>
#include <memory>
#include <forward_list>
#include <queue>
#include <algorithm>
#include <iostream>

// Book, pp.115-117 - sort_hits() using a priority queue
class Document {
public:
  Document(std::string title) : title_{std::move(title)} {}
private:
  std::string title_;
public:
  const std::string& title() const { return title_; }
};

struct Hit {
  float rank_{};
  std::shared_ptr<Document> document_;
};

template<typename It>
auto sort_hits(It begin, It end, size_t m) -> std::vector<Hit> {
  auto cmp = [](const Hit& a, const Hit& b) {
    return a.rank_ > b.rank_; // Note, we are using greater than
  };
  auto queue = std::priority_queue<Hit, std::vector<Hit>,
                                   decltype(cmp)>{cmp};
  for (auto it = begin; it != end; ++it) {
    if (queue.size() < m) {
      queue.push(*it);
    }
    else if (it->rank_ > queue.top().rank_) {
      queue.pop();
      queue.push(*it);
    }
  }
  auto result = std::vector<Hit>{};
  while (!queue.empty()) {
    result.push_back(queue.top());
    queue.pop();
  }
  std::reverse(result.begin(), result.end());
  return result;
} // end of sort_hits()

int main() {
  // The search only provides forward iterators (as in the book's scenario)
  auto hits = std::forward_list<Hit>{};
  float ranks[] = {3.1f, 9.5f, 1.2f, 7.7f, 5.0f, 8.8f, 2.4f, 6.6f};
  int i = 0;
  for (auto r : ranks)
    hits.push_front(Hit{r, std::make_shared<Document>(
        "doc" + std::to_string(i++))});

  auto top3 = sort_hits(hits.begin(), hits.end(), 3);
  std::cout << "top 3 hits:\n";
  for (const auto& h : top3)
    std::cout << "  " << h.rank_ << " - " << h.document_->title() << "\n";
  std::cout << "O(n log m) time, O(m) memory\n";
}""",
    },
    "bits": {
        "label": "vector<bool> is a bit array (p. 130)",
        "expect": "run",
        "note": "Book p. 130: std::vector<bool> stores 1 bit per element, so "
                "counting can process 64 bits at a time (the chapter measured "
                "~0.03 ms for 1M flags). Three measurements: std::count over "
                "vector<bool> (implementation-dependent), the same count over "
                "vector<char>, and a word-level popcount over the packed bits "
                "= the book's 0.03 ms.",
        "code": r"""#include <vector>
#include <cstdint>
#include <algorithm>
#include <chrono>
#include <iostream>

// Book, p.130 - vector<bool> as a bit array (64-bit processing)
template <class F>
double time_ms(F&& f) {
  auto t0 = std::chrono::steady_clock::now();
  f();
  auto t1 = std::chrono::steady_clock::now();
  return std::chrono::duration<double, std::milli>(t1 - t0).count();
}

int main() {
  constexpr int N = 1'000'000;
  auto bits = std::vector<bool>(N);    // 1 bit per element  (~125 KB)
  auto bytes = std::vector<char>(N);   // 1 byte per element (~1 MB)
  for (int i = 0; i < N; i += 2) {
    bits[i] = true;
    bytes[i] = 1;
  }

  long c1 = 0, c2 = 0;
  auto t1 = time_ms([&] {
    c1 = std::count(bits.begin(), bits.end(), true);
  });
  auto t2 = time_ms([&] {
    c2 = std::count(bytes.begin(), bytes.end(), (char)1);
  });

  // What a bit array enables when processed 64 bits at a time:
  auto words = std::vector<uint64_t>(N / 64, 0x5555555555555555ULL);
  long long pc = 0;
  auto t3 = time_ms([&] {
    for (auto w : words) pc += __builtin_popcountll(w);
  });

  std::cout << "std::count on vector<bool>: " << t1 << " ms (" << c1 << ")\n";
  std::cout << "std::count on vector<char>: " << t2 << " ms (" << c2 << ")\n";
  std::cout << "word popcount, 1M packed bits: " << t3 << " ms (" << pc
            << ")  <- the book's ~0.03 ms\n";
}""",
    },
}

# --------------------------------------------------------------- TOC chips ---
TOC4 = "\n      ".join([
    '<a href="#ch4-overview">4 · Overview</a>',
    '<a href="#ch4-memory">4 · Computer memory</a>',
    '<a href="#ch4-sequence">4 · Sequence containers</a>',
    '<a href="#ch4-associative">4 · Associative containers</a>',
    '<a href="#ch4-adaptors">4 · Priority queues</a>',
    '<a href="#ch4-views">4 · Views</a>',
    '<a href="#ch4-perf">4 · Performance tips</a>',
    '<a href="#ch4-parallel">4 · Parallel arrays</a>',
    '<a href="#ch4-takeaways">4 · Takeaways</a>',
    '<a href="#ch4-demo">4 · Live demo</a>',
])

# ------------------------------------------------------------ chapter body ---
CH4_BODY = r"""
<section id="ch4-overview">
  <h2>33 · Chapter 4 — Data Structures (pp. 99–132)</h2>
  <p>
    After analyzing and measuring performance (Chapter 3), this chapter is
    about <strong>choosing and using data structures from the standard
    library</strong> — and to understand why some structures work so well on
    today's computers, it starts with the basics of
    <strong>computer memory</strong>. In this chapter you will learn about:
  </p>
  <ul>
    <li>The <strong>properties of computer memory</strong>;</li>
    <li>The standard library <strong>containers</strong>: sequence containers and associative containers;</li>
    <li>The standard library <strong>container adaptors</strong>;</li>
    <li><strong>Parallel arrays</strong>.</li>
  </ul>
</section>

<section id="ch4-memory">
  <h2>34 · The properties of computer memory</h2>
  <p>
    C++ treats memory as a <strong>sequence of 1-byte cells</strong>, each with
    an address; accessing a byte by its address is constant-time, O(1),
    independent of the total number of cells. A 32-bit machine can address
    2<sup>32</sup> bytes (~4 GB); a 64-bit machine 2<sup>64</sup> — hardly any
    risk of running out of addresses:
  </p>
  <figure class="fig">
    <img src="__C4_FIG1__" alt="Row of byte-sized memory cells with hexadecimal addresses">
    <figcaption>Figure 4.1: A sequence of memory cells (chapter, p. 100)</figcaption>
  </figure>
  <p>
    But from a programmer's perspective it's tempting — and wrong — to assume
    every cell is equally quick to reach. The <strong>memory hierarchy</strong>
    matters increasingly: RAM has become much slower relative to today's
    processors. A machine with one CPU and four cores, each with its own L1
    and L2 caches and a shared L3:
  </p>
  <figure class="fig">
    <img src="__C4_FIG2__" alt="Processor diagram with four cores and L1i, L1d, L2, L3 cache boxes">
    <figcaption>Figure 4.2: A processor with four cores; L1i, L1d, L2 and L3 are memory caches (chapter, p. 100)</figcaption>
  </figure>
  <p>The author's 2018 MacBook Pro reports (via <code>sysctl -a hw</code>):</p>
  __C4_SYSCTL__
  <p>
    Key numbers: <strong>hw.cachelinesize = 64 bytes</strong> — when you
    access one byte, the machine fetches an entire 64-byte
    <em>cache line</em> (block); caches track 64-byte blocks, not bytes. The
    caches (32 KB L1i, 32 KB L1d, 256 KB L2, 8 MB L3) are <strong>tiny
    compared to main memory</strong> (16 GB). Roughly, there are
    <strong>orders of magnitude of latency between adjacent layers</strong>:
  </p>
  __C4_LATENCY__
  <p>
    Structuring data so caches can be fully utilized has a
    <strong>dramatic effect on performance</strong>:
    <span class="pill">temporal locality — recently used data is likely still cached</span>
    <span class="pill">spatial locality — nearby data was likely fetched with the same cache line</span>
  </p>

  <h3>Cache thrashing</h3>
  <p>
    Constantly wiping out cache lines in inner loops causes
    <strong>cache thrashing</strong>:
  </p>
  __C4_THRASH__
  <p>
    This takes about <strong>40 ms</strong> on the author's machine — but
    changing only the inner-loop line to the following raises it to
    <strong>over 800 ms</strong>:
  </p>
  __C4_THRASH_CHANGED__
  <p>
    With <code>matrix[i][j]</code> most accesses hit the L1 cache; with
    <code>matrix[j][i]</code> every access misses. The mental image of a 2-D
    matrix doesn't match reality — there is no 2-dimensional memory:
  </p>
  <figure class="fig">
    <img src="__C4_FIG3__" alt="Grid representing a 3x3 matrix">
    <figcaption>Figure 4.3: A 3×3 matrix (chapter, p. 102)</figcaption>
  </figure>
  <figure class="fig">
    <img src="__C4_FIG4__" alt="The matrix laid out as one flat row of cells">
    <figcaption>Figure 4.4: A 2-dimensional matrix in a 1-dimensional memory space (chapter, p. 103)</figcaption>
  </figure>
  <p>
    It's one contiguous array laid out row by row. The fast version walks it
    sequentially — <strong>stride-1</strong>:
  </p>
  <div class="figs">
    <figure class="fig">
      <img src="__C4_FIG5__" alt="Arrows stepping to each next cell in order">
      <figcaption>Figure 4.5: Fast sequential stride-1 accesses (p. 103)</figcaption>
    </figure>
    <figure class="fig">
      <img src="__C4_FIG6__" alt="Arrows jumping across rows with a large stride">
      <figcaption>Figure 4.6: Slow access using a larger stride (p. 103)</figcaption>
    </figure>
  </div>
  <p>
    The slow pattern is substantially slower due to <strong>poor spatial
    locality</strong>. Modern processors also have a <strong>prefetcher</strong>
    that recognizes access patterns and prefetches likely-needed data — it
    performs best for smaller strides (see <em>Computer Systems: A
    Programmer's Perspective</em> by Bryant &amp; O'Hallaron for more).
  </p>
  <div class="callout">
    <b>Section summary:</b> even though memory accesses are constant-time,
    <em>caching can have dramatic effects on the actual time</em> — always
    bear this in mind when using or implementing data structures.
  </div>
</section>

<section id="ch4-sequence">
  <h2>35 · Sequence containers</h2>
  <p>
    A <strong>container</strong> is a data structure holding a collection of
    elements and <em>managing their memory</em> — stack objects can be handed
    over and the container copies them onto the free store. Access goes
    through <strong>iterators</strong> (think: pointers with container-specific
    operators; covered properly in Chapter 5): array-like containers provide
    <em>random-access</em> iterators supporting <code>+</code>/<code>-</code>,
    linked lists only <code>++</code>/<code>--</code>.
  </p>
  <p>
    The three categories: <strong>sequence containers</strong>,
    <strong>associative containers</strong> and
    <strong>container adaptors</strong>. Before choosing a sequence container,
    the book says to answer four questions:
  </p>
  <ol>
    <li>What is the number of elements (order of magnitude)?</li>
    <li>What are the usage patterns? How often add / read / delete / rearrange?</li>
    <li>Where in the sequence do you add most often — end, beginning, middle?</li>
    <li>Do you need to sort the elements? Or do you even care about the order?</li>
  </ol>

  <h3>Vectors and arrays</h3>
  <p>
    <code>std::vector</code> is probably the most commonly used container, and
    for good reason: a dynamically growing array with
    <strong>guaranteed-contiguous elements</strong> — constant-time indexed
    access and <em>excellent traversal performance thanks to spatial
    locality</em>. A vector has a <strong>size</strong> (elements held) and a
    <strong>capacity</strong> (elements it can hold before reallocating):
  </p>
  <figure class="fig">
    <img src="__C4_FIG7__" alt="Vector buffer with size smaller than capacity">
    <figcaption>Figure 4.7: Size and capacity of a std::vector (chapter, p. 105)</figcaption>
  </figure>
  <p>
    <code>push_back()</code> is fast while size &lt; capacity; when full, the
    vector allocates a new buffer and moves everything — amortized constant
    time, as Chapter 3 analyzed. When rearranging objects, a
    <code>vector&lt;Person&gt;</code> <strong>moves only if the move
    constructor is noexcept</strong>; otherwise it copies to guarantee strong
    exception safety:
  </p>
  __C4_MOVES__
  <p>
    Internally the vector uses <code>std::move_if_noexcept</code>; verify at
    compile time with <code>&lt;type_traits&gt;</code>:
  </p>
  __C4_STATIC__
  <p>
    For newly created objects, <code>emplace_back()</code> constructs in place
    instead of constructing-then-copying/moving:
  </p>
  __C4_EMPLACE__
  <p>
    The capacity changes only when: an element is added at capacity ==
    size; <code>reserve()</code> is called; or <code>shrink_to_fit()</code>
    is called. <code>clear()</code> empties a vector but does <em>not</em>
    change capacity — these memory guarantees make the vector usable in
    <strong>real-time contexts</strong>. Since C++20, erase with the free
    functions <code>std::erase()</code> / <code>std::erase_if()</code>
    (replacing the erase-remove idiom from Chapter 5):
  </p>
  __C4_ERASE__
  <p>
    <code>std::array</code> is the fixed-size alternative — stack-managed,
    with the size baked into the type:
  </p>
  __C4_ARRAY__
  <p>
    That "tedious" size in the signature is actually the
    <strong>big advantage</strong> over C arrays, which lose their size when
    passed to a function — <strong>array decay</strong> (a source of many
    bound-related bugs; avoided later with <code>std::span</code>):
  </p>
  __C4_DECAY__

  <h3>Deque</h3>
  <p>
    When you frequently add elements to <em>both ends</em>, use
    <code>std::deque</code> (double-ended queue): usually a collection of
    fixed-size arrays — index access stays O(1), but elements are
    <strong>not contiguous</strong>:
  </p>
  <figure class="fig">
    <img src="__C4_FIG8__" alt="Deque as several separate fixed-size blocks">
    <figcaption>Figure 4.8: A possible layout of std::deque (chapter, p. 108)</figcaption>
  </figure>

  <h3>List and forward_list</h3>
  <p>
    <code>std::list</code> is a <strong>doubly linked list</strong> (iterate
    both ways); <code>std::forward_list</code> is singly linked — choose it
    when you never traverse backward and save the back-pointers' memory.
    forward_list is optimized for very short lists: an empty one occupies
    <strong>one word</strong>, making it viable for sparse data. Neither is
    contiguous — <strong>iterating a linked list generates far more cache
    misses than a vector</strong>:
  </p>
  <div class="figs">
    <figure class="fig">
      <img src="__C4_FIG9__" alt="Nodes linked with next and previous pointers">
      <figcaption>Figure 4.9: std::list is a doubly linked list (p. 108)</figcaption>
    </figure>
    <figure class="fig">
      <img src="__C4_FIG10__" alt="Nodes linked with next pointers only">
      <figcaption>Figure 4.10: std::forward_list is a singly linked list (p. 108)</figcaption>
    </figure>
  </div>
  <p>
    Lists are also the <strong>only containers supporting splicing</strong> —
    transferring elements between lists without copying or moving, so two
    lists can be concatenated in <strong>O(1)</strong> (other containers need
    at least linear time).
  </p>

  <h3>The basic_string</h3>
  <p>
    <code>std::string</code> is a typedef for
    <code>std::basic_string&lt;char&gt;</code>. Historically it wasn't
    guaranteed contiguous — <strong>C++17 fixed that</strong>, so strings can
    be passed to APIs requiring character arrays. Reading a whole file:
  </p>
  __C4_FILEREAD__
  <p>
    (Opening with <code>std::ios::ate</code> puts the indicator at the end so
    <code>tellg()</code> gives the file size; then seek to the beginning and
    read.) Most implementations use <strong>small object optimization</strong>
    — no dynamic memory for small strings (discussed later in the book).
  </p>
</section>

<section id="ch4-associative">
  <h2>36 · Associative containers</h2>
  <p>
    Associative containers place elements <strong>based on the element
    itself</strong> — you can't choose the position like with
    <code>push_back()</code>; elements are added so they can be found without
    scanning. Two main categories:
  </p>
  <ul>
    <li><strong>Ordered</strong> (tree-based): elements ordered by
        <code>&lt;</code>; add/delete/find all <strong>O(log n)</strong> —
        <code>std::set</code>, <code>std::map</code>, <code>std::multiset</code>,
        <code>std::multimap</code>;</li>
    <li><strong>Unordered</strong> (hash-table-based): elements compared with
        <code>==</code> and hashable; add/delete/find all
        <strong>O(1)</strong> — <code>std::unordered_set</code>,
        <code>std::unordered_map</code> and their multi- variants.</li>
  </ul>
  <p>
    Since C++20 all associative containers have
    <code>contains()</code> — use it instead of <code>count()</code> or
    <code>find()</code> when you only need existence.
  </p>

  <h3>Ordered sets and maps</h3>
  <p>
    Insert/delete/search in <strong>O(log n)</strong>, implemented as some
    self-balancing binary search tree — keeping the tree approximately
    balanced controls its height and therefore worst-case access time. No
    pre-allocation: typically one allocation per insert, freed per erase.
  </p>
  <figure class="fig">
    <img src="__C4_FIG11__" alt="Balanced binary tree of height log n">
    <figcaption>Figure 4.11: The height of the tree is O(log n) if it's balanced (chapter, p. 111)</figcaption>
  </figure>
  <div class="callout warn">
    <b>Always use the specialized functions</b> — <code>contains()</code>,
    <code>empty()</code> — instead of <code>count() &gt; 0</code> or
    <code>size() == 0</code>. They're guaranteed to be the most efficient.
  </div>

  <h3>Unordered sets and maps</h3>
  <p>
    Hash tables: elements live in an <strong>array of buckets</strong>; a hash
    function computes an integer key, limited to the array size (e.g. via
    modulo) to pick the bucket. In theory amortized O(1) insert/add/delete —
    in practice the difference vs trees may be small unless you store a lot of
    elements. The catch is <strong>hash collisions</strong>: two unequal
    elements landing on the same index. The standard library uses
    <strong>separate chaining</strong> — each bucket is itself a container:
  </p>
  <figure class="fig">
    <img src="__C4_FIG12__" alt="Eight buckets, three of which contain chained elements">
    <figcaption>Figure 4.12: Each bucket contains 0 or more elements (chapter, p. 112)</figcaption>
  </figure>
  <p><strong>Hash and equals.</strong> Keys need both a hash and an equals
     function. The contract: <em>equal keys must produce the same hash</em>
     (unequal keys may collide). A good hash is quick and spreads keys evenly.
     Valid but terrible:</p>
  __C4_BADHASH__
  <p>All keys land in one bucket → find becomes O(n) instead of O(1). For a
     <code>Person</code> key, define equality over all members in the hash:</p>
  __C4_EQ__
  __C4_HASH__
  <p>(No standard hash-combine exists yet — Boost's one-liner is the usual
     choice.) Then create the set:</p>
  __C4_SET__
  <div class="callout">
    <b>Rule of thumb:</b> hash over <em>exactly</em> the members used in the
     equals function — hashing fewer is correct but inefficient; hashing
     members <em>not</em> in equals is a disaster (equal objects become
     unfindable).
  </div>
  <p><strong>Hash policy.</strong> The <strong>load factor</strong> is the
     average elements per bucket (100 buckets + 50 elements = 0.5). When the
     <code>max_load_factor</code> is reached, the table grows and
     <strong>rehashes</strong> everything; <code>rehash()</code> and
     <code>reserve()</code> trigger it manually.</p>
</section>

<section id="ch4-adaptors">
  <h2>37 · Container adaptors and priority queues</h2>
  <p>
    Three adaptors: <code>std::stack</code> (LIFO), <code>std::queue</code>
    (FIFO) and <code>std::priority_queue</code>. They represent
    <strong>abstract data types</strong> built on an underlying sequence
    container — e.g. a stack can be backed by vector, list, deque or anything
    with <code>back()</code>, <code>push_back()</code>,
    <code>pop_back()</code>. The chapter focuses on the useful-but-forgotten
    <code>priority_queue</code>:
  </p>
  <ul>
    <li><strong>Constant-time lookup</strong> of the highest-priority element (by <code>&lt;</code>);</li>
    <li>Insert and delete in <strong>logarithmic time</strong>;</li>
    <li><strong>Partially ordered</strong> — cheaper than a fully sorted structure when you only need the top elements.</li>
  </ul>
  <p>The worked example: a document search returning only the top <em>m</em>
     hits by rank — usable even with mere <strong>forward iterators</strong>,
     where <code>std::sort()</code> wouldn't work:</p>
  __C4_DOCUMENT__
  __C4_HIT__
  <p>
    The interface takes any forward iterator. A min-heap (note the
    <code>&gt;</code> in the comparator) keeps the <em>lowest</em>-ranked of
    the kept hits at the top:
  </p>
  __C4_SORTHITS_A__
  <p>Keep at most m elements — the best seen so far:</p>
  __C4_SORTHITS_B__
  <p>Drain the queue into a vector and reverse:</p>
  __C4_SORTHITS_C__
  <div class="callout">
    <b>Complexity:</b> memory O(m); time <strong>O(n · log m)</strong> — n
    iterations, each possibly a push/pop of O(log m). Beats
    <code>std::sort()</code> when m ≪ n, and works where
    <code>std::partial_sort()</code> can't (no random-access iterators).
  </div>
</section>

<section id="ch4-views">
  <h2>38 · Using views: string_view and span</h2>
  <p>
    <code>std::string_view</code> (C++17) and <code>std::span</code> (C++20)
    are <strong>not containers</strong> — they are lightweight
    <strong>views</strong> (slices) of contiguous elements: small objects
    copied by value, <strong>no allocation, no lifetime guarantees</strong> —
    non-owning reference types.
  </p>

  <h3>Avoiding copies with string_view</h3>
  <p>
    A <code>string_view</code> is a pointer to an immutable buffer plus a
    size — together fully defining a substring range. It may point at a
    <code>std::string</code>, a string literal, or a memory-mapped file:
  </p>
  <figure class="fig">
    <img src="__C4_FIG13__" alt="string_view object with pointer and size pointing into a string's buffer">
    <figcaption>Figure 4.13: A std::string_view pointing at memory owned by a std::string (chapter, p. 118)</figcaption>
  </figure>
  <p>
    No null terminator required (a <code>std::string</code> always stores an
    extra one for <code>c_str()</code>) — so
    <strong><code>string_view::substr()</code> is O(1)</strong> versus
    <code>std::string::substr()</code>'s O(n). Passing strings to functions
    also wins: no temporary <code>std::string</code> built for literals:
  </p>
  __C4_SV__

  <h3>Eliminating array decay with std::span</h3>
  __C4_SPAN1__
  <p>Adding a size parameter works but is error-prone and tedious:</p>
  __C4_SPAN2__
  <p>
    <code>std::span</code> holds pointer <em>and</em> size in one object —
    the single type for passing sequences, working with raw arrays and
    vectors alike:
  </p>
  __C4_SPAN3__
  <p>
    Differences: <code>span</code>'s memory is <strong>mutable</strong> while
    <code>string_view</code> is always const; <code>string_view</code> has
    string-specific <code>hash()</code>/<code>substr()</code>; and
    <code>span</code> has no <code>compare()</code>.
  </p>
</section>

<section id="ch4-perf">
  <h2>39 · Some performance considerations</h2>

  <h3>Balancing complexity guarantees and overhead</h3>
  <p>
    Complexity matters only for <strong>sufficiently large</strong> datasets —
    every container carries an <strong>overhead cost</strong> that dominates
    small ones. What's "sufficiently large" for you? Measure. And thanks to
    caches, <strong>cache-friendly structures usually win</strong> — which
    speaks in favor of <code>std::vector</code>: low overhead, contiguous
    storage, fast access and traversal:
  </p>
  <figure class="fig">
    <img src="__C4_FIG14__" alt="Two curves crossing: linear O(n) below logarithmic O(log n) until a threshold">
    <figcaption>Figure 4.14: For small n, the O(n) algorithm beats the higher-overhead O(log n) one (chapter, p. 121)</figcaption>
  </figure>

  <h3>Knowing and using the appropriate API functions</h3>
  <p>
    Use <code>contains()</code> to test existence and <code>empty()</code> to
    test emptiness — clearer intent <em>and</em> better performance
    (<code>size()</code> on a linked list is O(n); <code>empty()</code> is
    O(1)). Before C++20 you had to detour:
  </p>
  __C4_CONTAINS__
  <p>
    The general rule: <strong>if a function is designed for your container,
    use it</strong> — it will be efficient and express intent. Don't hand-craft
    workarounds — the zero-overhead principle applies to these functions
    particularly well; don't try to outsmart the library implementors.
  </p>
</section>

<section id="ch4-parallel">
  <h2>40 · Parallel arrays</h2>
  <p>
    The chapter's lengthier example: iterating array-like data faster by
    exploiting spatial locality — <strong>keep objects small</strong>. Two
    test structs differing only in data-array size:
  </p>
  __C4_SMALLBIG__
  __C4_SIZEOF__
  __C4_MILLION__
  <p>Sum the scores of one million of each (timer from Chapter 3):</p>
  __C4_SUMSCORES__
  __C4_SUMCALLS__
  <p>
    On the author's computer: <strong>~1 ms for small objects vs ~10 ms for
    big objects</strong> — same cache-hierarchy reason as the thrashing
    example. How to use this in real code? Split large classes:
  </p>

  <h3>Splitting the User class</h3>
  __C4_USER__
  <p>
    <code>sizeof(User)</code> is <strong>128 bytes</strong> on 64-bit (the
    name is used often; authentication data rarely):
  </p>
  <figure class="fig">
    <img src="__C4_FIG15__" alt="User object as one large block of five strings, short and bool">
    <figcaption>Figure 4.15: Memory layout of the User class (chapter, p. 125)</figcaption>
  </figure>
  <p>
    All users live in a <code>std::vector</code>, and two hot global
    functions iterate over all of them:
  </p>
  __C4_NUMLEVEL__
  __C4_NUMPLAYING__
  __C4_OUT128__
  <p>
    Hypothesis: a smaller User class iterates faster. Move the rarely-used
    authentication fields into their own struct behind a pointer:
  </p>
  __C4_AUTHSPLIT__
  <p>
    That shrinks <code>User</code> from <strong>128 → 40 bytes</strong> (here:
    168 → 48 with libstdc++'s larger <code>std::string</code>) and improves
    cohesion — total memory doesn't drop, but the iteration target does:
  </p>
  <figure class="fig">
    <img src="__C4_FIG16__" alt="User object shrunk to name, pointer, level, bool with AuthInfo separate">
    <figcaption>Figure 4.16: Authentication information kept in a separate class (chapter, p. 127)</figcaption>
  </figure>
  __C4_OUT40__
  <p><strong>Both functions run more than twice as fast.</strong></p>

  <h3>Going further: parallel arrays</h3>
  <div class="callout warn">
    <b>Warning from the book:</b> this optimization often has too many
    drawbacks to be viable — don't apply it without thinking twice.
  </div>
  <p>
    Split the structures as before, but instead of pointers, store the fields
    in <strong>separate arrays of equal size</strong> — objects sharing an
    index form the original object (alignment/padding: Chapter 7):
  </p>
  <figure class="fig">
    <img src="__C4_FIG17__" alt="Contiguous vector of 40-byte User objects">
    <figcaption>Figure 4.17: User objects stored contiguously in a vector (chapter, p. 128)</figcaption>
  </figure>
  <figure class="fig">
    <img src="__C4_FIG18__" alt="Three parallel arrays of levels, flags and names aligned by index">
    <figcaption>Figure 4.18: Memory layout when using three parallel arrays (chapter, p. 128)</figcaption>
  </figure>
  <p>
    Hot functions now touch only the array they need — wrappers around
    <code>std::count()</code>:
  </p>
  __C4_PARLEVEL__
  __C4_PARPLAYING__
  __C4_PARSETUP__
  <p>
    Recap of <code>num_users_at_level()</code> over one million users:
    <strong>11 ms</strong> (128-byte User) → <strong>4 ms</strong> (40-byte
    User) → <strong>0.7 ms</strong> (levels array only) — a dramatic change.
    <code>num_playing_users()</code> drops to <strong>~0.03 ms</strong>
    because <code>std::vector&lt;bool&gt;</code> is <strong>not a normal
    vector</strong> — it's a <strong>bit array</strong>: count/find process
    64 bits at a time (or more with SIMD). Its future is unclear — it might
    be deprecated in favor of <code>std::bitset</code>/a dynamic bitset
    (<code>boost::dynamic_bitset</code> exists already).
  </p>
  <h3>The drawbacks of parallel arrays</h3>
  <ul>
    <li>Extracting fields <strong>breaks structure and encapsulation</strong> — sometimes splitting makes sense, sometimes it destroys abstraction;</li>
    <li>Keeping arrays <strong>in sync</strong> (same index everywhere) is <strong>implicit, hard to maintain and error-prone</strong>;</li>
    <li>A performance paradox: algorithms touching <em>one</em> extracted field get much faster, but algorithms needing <em>several</em> fields become <strong>substantially slower</strong> (multiple arrays, scattered access).</li>
  </ul>
  <div class="callout">
    <b>Final advice:</b> nothing comes without a cost. Don't consider parallel
    arrays before facing a real performance issue; <strong>always opt for sound
    design first</strong> and favor explicit relationships between objects
    over implicit ones — then measure.
  </div>
</section>

<section id="ch4-takeaways">
  <h2>41 · Chapter 4 — key takeaways</h2>
  <ol>
    <li><strong>Memory is hierarchical:</strong> 64-byte cache lines, tiny
        caches vs huge RAM, orders-of-magnitude latency jumps — structure data
        for <em>temporal</em> and <em>spatial</em> locality or suffer cache
        thrashing (the i-j vs j-i matrix: 40 ms vs 800 ms);</li>
    <li><strong>Contiguity wins:</strong> <code>vector</code> and
        <code>string</code> dominate because contiguous layout + low overhead
        = cache-friendly traversal; linked lists pay in cache misses even
        though their asymptotics look fine;</li>
    <li><strong>Know the four questions</strong> (size, usage pattern, insert
        position, ordering) before picking a sequence container; the
        complexity guarantees only matter past a threshold — for small n,
        the "slower" O(n) algorithm wins (Figure 4.14);</li>
    <li><strong>Moves need noexcept</strong> — vectors copy otherwise
        (strong exception safety); use <code>emplace_back</code>,
        <code>std::erase</code>/<code>std::erase_if</code> (C++20);</li>
    <li><strong>Associative:</strong> trees = ordered, O(log n), need
        <code>&lt;</code>; hash tables = unordered, amortized O(1), need
        <code>==</code> + hash. Hash exactly the members used in equals;
        mind the load factor / rehashing;</li>
    <li><strong>Priority queues</strong> give top-m selection in O(n log m)
        time and O(m) memory with only forward iterators;</li>
    <li><strong>Views don't own:</strong> <code>string_view</code> (O(1)
        substr, no temporary strings at call sites) and <code>span</code>
        (kills array decay) — but no lifetime guarantees;</li>
    <li><strong>Use the right API:</strong> <code>contains()</code>,
        <code>empty()</code> — clearer intent and guaranteed efficient;</li>
    <li><strong>Shrink what you iterate:</strong> 128 → 40 → 0 bytes of
        per-element payload (parallel arrays) took 11 ms → 4 ms → 0.7 ms —
        but parallel arrays break encapsulation, invite sync bugs and slow
        multi-field access: <strong>design first, measure, then decide</strong>.</li>
  </ol>
</section>

<section id="ch4-demo">
  <h2>42 · Live demo — run Chapter 4's code</h2>
  <p>
    Same sandbox compiler as the previous playgrounds: press
    <strong>Run</strong> and the code is compiled with
    <code>g++ -std=c++20 -O1</code> and executed — real timings below (your
    machine's numbers will differ; the trends won't). Every preset is a
    runnable adaptation of a listing from this chapter.
  </p>
  <div class="demo-box" data-demo="ch4">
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
    "__C4_SYSCTL__": lambda: H.block("shell output — sysctl -a hw (macOS)", SYSCTL),
    "__C4_LATENCY__": lambda: H.block("Latency numbers", LATENCY),
    "__C4_THRASH__": lambda: H.block("C++", THRASH),
    "__C4_THRASH_CHANGED__": lambda: H.block("C++ — the one-line change", THRASH_CHANGED),
    "__C4_MOVES__": lambda: H.block("C++", PERSON_MOVES),
    "__C4_STATIC__": lambda: H.block("C++", STATIC_ASSERT),
    "__C4_EMPLACE__": lambda: H.block("C++", EMPLACE),
    "__C4_ERASE__": lambda: H.block("C++20", ERASE),
    "__C4_ARRAY__": lambda: H.block("C++", ARRAY_OK),
    "__C4_DECAY__": lambda: H.block("C++ — array decay", ARRAY_DECAY),
    "__C4_FILEREAD__": lambda: H.block("C++", FILE_READ),
    "__C4_BADHASH__": lambda: H.block("C++", BAD_HASH),
    "__C4_EQ__": lambda: H.block("C++", PERSON_EQ),
    "__C4_HASH__": lambda: H.block("C++", PERSON_HASH),
    "__C4_SET__": lambda: H.block("C++", SET_CREATE),
    "__C4_DOCUMENT__": lambda: H.block("C++", DOCUMENT),
    "__C4_HIT__": lambda: H.block("C++", HIT),
    "__C4_SORTHITS_A__": lambda: H.block("C++ — interface + min-heap setup", SORT_HITS_A),
    "__C4_SORTHITS_B__": lambda: H.block("C++ — keep only the top m", SORT_HITS_B),
    "__C4_SORTHITS_C__": lambda: H.block("C++", SORT_HITS_C),
    "__C4_SV__": lambda: H.duo("const std::string& — constructs a string", SV_STRING,
                               "string_view — no construction", SV_VIEW),
    "__C4_SPAN1__": lambda: H.block("C++ — array decay", SPAN_F1),
    "__C4_SPAN2__": lambda: H.block("C++", SPAN_F2),
    "__C4_SPAN3__": lambda: H.block("C++20", SPAN_F3),
    "__C4_CONTAINS__": lambda: H.block("C++ — the evolution of existence checks", CONTAINS),
    "__C4_SMALLBIG__": lambda: H.block("C++", SMALL_BIG),
    "__C4_SIZEOF__": lambda: H.block("C++", SIZEOF_OUT),
    "__C4_MILLION__": lambda: H.block("C++", MILLION),
    "__C4_SUMSCORES__": lambda: H.block("C++", SUM_SCORES),
    "__C4_SUMCALLS__": lambda: H.block("C++", SUM_CALLS),
    "__C4_USER__": lambda: H.block("C++", USER),
    "__C4_NUMLEVEL__": lambda: H.block("C++", NUM_LEVEL),
    "__C4_NUMPLAYING__": lambda: H.block("C++", NUM_PLAYING),
    "__C4_OUT128__": lambda: H.block("Output — 1 million users", OUT_128),
    "__C4_AUTHSPLIT__": lambda: H.block("C++ — 128 → 40 bytes", AUTH_SPLIT),
    "__C4_OUT40__": lambda: H.block("Output — after the split", OUT_40),
    "__C4_PARLEVEL__": lambda: H.block("C++ — parallel array version", PAR_LEVEL),
    "__C4_PARPLAYING__": lambda: H.block("C++ — bit array version", PAR_PLAYING),
    "__C4_PARSETUP__": lambda: H.block("C++", PAR_SETUP),
    **{f"__C4_FIG{i}__": (lambda i=i: FIG4[i]) for i in range(1, 19)},
}


def build_ch4_body() -> str:
    """Assemble the chapter-4 HTML with all listings/figures embedded."""
    body = CH4_BODY
    for ph, fn in REPLACEMENTS.items():
        body = body.replace(ph, fn())
    return body
