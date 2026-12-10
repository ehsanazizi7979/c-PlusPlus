"""Chapter 8 content for chapter1-summary.html.

All code listings are transcribed from Chapter 8, "Compile-Time
Programming" (book pages 237-274) of C++ High Performance, Second
Edition (Andrist & Sehr, Packt 2020), from the PDF stored here.
"""
import build_html as H  # noqa: E402  (helpers: block, duo, data_uri)

# ---------------------------------------------------------------- figures ---
FIG8 = {
    1: H.data_uri("fig8_1_meta.png"),
    2: H.data_uri("fig8_2_phases.png"),
    3: H.data_uri("fig8_3_poly.png"),
    4: H.data_uri("fig8_4_dist.png"),
    5: H.data_uri("fig8_5_concepts.png"),
}

# --------------------------------------------------------------- listings ---
POW_N = r"""// pow_n accepts any number type
template <typename T>
auto pow_n(const T& v, int n) {
  auto product = T{1};
  for (int i = 0; i < n; ++i) {
    product *= v;
  }
  return product;
}

auto x = pow_n<float>(2.0f, 3); // x is a float
auto y = pow_n<int>(3, 3);      // y is an int
// ...and with template argument deduction (preferable):
auto x = pow_n(2.0f, 3);  // x is a float
auto y = pow_n(3, 3);     // y is an int"""

RECTANGLE = r"""// Rectangle can be of any type
template <typename T>
class Rectangle {
public:
  Rectangle(T x, T y, T w, T h) : x_{x}, y_{y}, w_{w}, h_{h} {}
  auto area() const { return w_ * h_; }
  auto width() const { return w_; }
  auto height() const { return h_; }
private:
  T x_{}, y_{}, w_{}, h_{};
};

auto r1 = Rectangle<float>{2.0f, 2.0f, 4.0f, 4.0f};
auto r2 = Rectangle{-2, -2, 4, 4};   // Rectangle<int> (CTAD)

template <typename T>
auto is_square(const Rectangle<T>& r) {
  return r.width() == r.height();
}"""

CONST_POW = r"""template <int N, typename T>
auto const_pow_n(const T& v) {
  auto product = T{1};
  for (int i = 0; i < N; ++i) {
    product *= v;
  }
  return product;
}

auto x2 = const_pow_n<2>(4.0f);   // Square
auto x3 = const_pow_n<3>(4.0f);   // Cube
// N is a template parameter: a new function per unique value.
// v is a regular parameter: no new function per value."""

SPECIALIZATION = r"""template<>
auto const_pow_n<2, int>(const int& v) {
  return v * v;
}
// Function templates must fix ALL template parameters. Partial
// specialization is only possible for class templates (functions
// can be overloaded; classes cannot)."""

EXPANSION = r"""auto a = pow_n(42, 3);          // 1. Generate new function
auto b = pow_n(42.f, 2);        // 2. Generate new function
auto c = pow_n(17.f, 5);        // 3.
auto d = const_pow_n<2>(42.f);  // 4. Generate new function
auto e = const_pow_n<2>(99.f);  // 5.
auto f = const_pow_n<3>(42.f);  // 6. Generate new function

// Equivalent to manually writing four functions:
auto pow_n__float(float v, int n) {/*...*/}   // Used by: 1
auto pow_n__int(int v, int n) {/*...*/}       // Used by: 2 and 3
auto const_pow_n__2_float (float v) {/*...*/} // Used by: 4 and 5
auto const_pow_n__3_float(float v) {/*...*/} // Used by: 6"""

ABBREV = r"""// Traditional:
template <typename T>
auto pow_n(const T& v, int n) {
  // ...
}

// C++20 abbreviated function template:
auto pow_n(const auto& v, int n) { // Declares a function template
  auto product = T{1}; // Error: What is T?
  // ...
}"""

DECLTYPE = r"""// Fix with decltype:
auto pow_n(const auto& v, int n) {
  auto product = decltype(v){1};   // Instead of T{1}
  for (int i = 0; i < n; ++i) { product *= v; }
  return product;
}
// ...but decltype(v) is a const reference! Assigning fails:
//   decltype(v) product{1};  // Error: const!

// The full fix — remove cv and ref:
typename std::remove_cvref<decltype(v)>::type product{1};

// Or give the generic lambda an explicit template parameter:
auto pow_n = []<class T>(const T& v, int n) {
  auto product = T{1};
  for (int i = 0; i < n; ++i) { product *= v; }
  return product;
};"""

TRAITS_CHECK = r"""auto same_type = std::is_same_v<uint8_t, unsigned char>;
auto is_float_or_double = std::is_floating_point_v<decltype(3.f)>;

class Planet {};
class Mars : public Planet {};
class Sun {};
static_assert(std::is_base_of_v<Planet, Mars>);
static_assert(!std::is_base_of_v<Planet, Sun>);"""

TRAITS_TRANSFORM = r"""// Type trait transformations (metafunctions) end with _t:
using value_type = std::remove_pointer_t<int*>;  // -> int
using ptr_type = std::add_pointer_t<float>;      // -> float*
// std::remove_cvref (C++20) strips const/volatile and references;
// before C++20, std::decay was the usual tool for this."""

SIGN_FUNC = r"""template<typename T>
auto sign_func(T v) -> int {
  if (std::is_unsigned_v<T>) {
    return 1;
  }
  return v < 0 ? -1 : 1;
}"""

CONSTEXPR_V = r"""constexpr auto v = 43 + 12; // Constant expression
// constexpr functions: no local statics, no thread_local, and may
// only call other constexpr functions."""

CONSTEXPR_SUM = r"""constexpr auto sum(int x, int y, int z) { return x + y + z; }

constexpr auto value = sum(3, 4, 5);
// The compiler generates: const auto value = 12;

auto value = sum(3, 4, 5); // not constexpr — "might" still be
                           // evaluated at compile time
// Guaranteed compile-time only when the call itself appears in a
// constant expression and all arguments are constant expressions."""

CONSTEXPR_RUNTIME = r"""// Runtime context — evaluated like a regular function:
int x, y, z;
std::cin >> x >> y >> z;      // Get user input
auto value = sum(x, y, z);"""

CONSTEVAL = r"""// C++20 immediate function — compile time ONLY:
consteval auto sum(int x, int y, int z) { return x + y + z; }

constexpr auto s = sum(1, 2, 3); // OK
auto x = 10;
auto s = sum(x, 2, 3);           // Error, expression is not const

int x, y, z;
std::cin >> x >> y >> z;
constexpr auto s = sum(x, y, z); // Error"""

SPEAK_BAD = r"""struct Bear { auto roar() const { std::cout << "roar\n"; } };
struct Duck { auto quack() const { std::cout << "quack\n"; } };
template <typename Animal>
auto speak(const Animal& a) {
  if (std::is_same_v<Animal, Bear>) { a.roar(); }
  else if (std::is_same_v<Animal, Duck>) { a.quack(); }
}
// Generated for Bear — quack() line still fails to compile:
//   if (true) { a.roar(); }
//   else if (false) { a.quack(); } // This line will not compile"""

SPEAK_GOOD = r"""template <typename Animal>
auto speak(const Animal& a) {
  if constexpr (std::is_same_v<Animal, Bear>) { a.roar(); }
  else if constexpr (std::is_same_v<Animal, Duck>) { a.quack(); }
}
// Bear  -> auto speak(const Bear& a)    { a.roar(); }
// Duck  -> auto speak(const Duck& a)    { a.quack(); }
// int   -> auto speak(const int& a)     {}   (empty function)

// Make the third case an error instead:
template <typename Animal>
auto speak(const Animal& a) {
  if constexpr (std::is_same_v<Animal, Bear>) { a.roar(); }
  else if constexpr (std::is_same_v<Animal, Duck>) { a.quack(); }
  else { static_assert(false); } // Trig compilation error
}"""

POLY_VIRTUAL = r"""struct AnimalBase {
  virtual ~AnimalBase() {}
  virtual auto speak() const -> void {}
};
struct Bear : public AnimalBase {
  auto roar() const { std::cout << "roar\n"; }
  auto speak() const -> void override { roar(); }
};
struct Duck : public AnimalBase {
  auto quack() const { std::cout << "quack\n"; }
  auto speak() const -> void override { quack(); }
};
auto speak(const AnimalBase& a) {
  a.speak();
}
// Type inferred at runtime -> performance loss vs compile time"""

GENERIC_MOD_BAD = r"""template <typename T>
auto generic_mod(const T& v, const T& n) -> T {
  assert(n != 0);
  if (std::is_floating_point_v<T>) { return std::fmod(v, n); }
  else { return v % n; }
}
// Generated for float — the else branch fails to compile even
// though it can never execute:
//   if (true) { return std::fmod(v, n); }
//   else { return v % n; } // Will not compile"""

GENERIC_MOD_GOOD = r"""template <typename T>
auto generic_mod(const T& v, const T& n) -> T {
  assert(n != 0);
  if constexpr (std::is_floating_point_v<T>) {
    return std::fmod(v, n);
  } else {                 // If T is a floating point,
    return v % n;          // this code is eradicated
  }
}
// Generated for float:
//   assert(n != 0);
//   return std::fmod(v, n);"""

ASSERT_POW = r"""template <typename T>
auto pow_n(const T& v, int n) {
  assert(n >= 0); // Only works for positive numbers
  auto product = T{1};
  for (int i = 0; i < n; ++i) {
    product *= v;
  }
  return product;
}
// Called with negative n -> the program breaks at runtime"""

STATIC_POW = r"""template <int N, typename T>
auto const_pow_n(const T& v) {
  static_assert(N >= 0, "N must be positive");
  auto product = T{1};
  for (int i = 0; i < N; ++i) {
    product *= v;
  }
  return product;
}
auto x = const_pow_n<5>(2);  // Compiles, N is positive
auto y = const_pow_n<-1>(2); // Does not compile, N is negative
// "It's better to break the build than have a program break at
//  runtime." — with compile-time values the compiler knows both
//  the type and the value."""

POINT2D = r"""template <typename T>
class Point2D {
public:
  Point2D(T x, T y) : x_{x}, y_{y} {}
  auto x() { return x_; }
  auto y() { return y_; }
  // ...
private:
  T x_{};
  T y_{};
};

auto dist(auto p1, auto p2) {
  auto a = p1.x() - p2.x();
  auto b = p1.y() - p2.y();
  return std::sqrt(a*a + b*b);
}"""

DIST_TEST = r"""int main() {
  auto p1 = Point2D{2, 2};
  auto p2 = Point2D{6, 5};
  auto d = dist(p1, p2);
  std::cout << d;   // outputs 5
}"""

DIST_BAD = r"""// Unconstrained interface: auto dist(auto p1, auto p2)
// reveals NOTHING about its requirements. With integers:
auto d = dist(3, 4);
// -> auto dist(int p1, int p2) {
//      auto a = p1.x() - p2.x();  // int has no x() and y()
//    }
// Clang: error: member reference base type 'int' is not a
// structure or union — an error inside dist()'s implementation,
// which the caller shouldn't need to know about."""

DIST_WORSE = r"""int main() {
  auto from = Point2D{"2.0", "2.0"}; // Ouch!
  auto to = Point2D{"6.0", "5.0"};   // Point2D<const char*>
  auto d = dist(from, to);
  std::cout << d;
}
// Compiles AND runs — with nonsense output. These are the errors
// we want caught at instantiation instead (Figure 8.5)."""

CONCEPT_DEF = r"""template <typename T>
concept FloatingPoint = std::is_floating_point_v<T>;

// Combine constraints with || and &&:
template <typename T>
concept Number = FloatingPoint<T> || std::is_integral_v<T>;
// Concepts can be built from other concepts. The standard's
// <concepts> header already defines std::floating_point etc."""

CONCEPT_REQUIRES = r"""// A requires-clause inside a concept:
template<typename T>
concept range = requires(T& t) {
  ranges::begin(t);
  ranges::end(t);
};
// "A range is something we can pass to ranges::begin/end" """

CONSTRAIN_WAYS = r"""// 1. requires-clause after the template header:
template <typename T>
requires std::integral<T>
auto mod(T v, T n) { return v % n; }

// 2. concept as the type placeholder:
template <std::integral T>
auto mod(T v, T n) { return v % n; }

// 3. abbreviated form — concept before auto:
auto mod(std::integral auto v, std::integral auto n) {
  return v % n;
}

// 4. constrain the return type too:
std::integral auto mod(std::integral auto v,
                       std::integral auto n) {
  return v % n;
}
// (works for class templates too: template <std::integral T> struct Foo)"""

GENERIC_MOD_OVERLOAD = r"""template <std::integral T>
auto generic_mod(T v, T n) -> T {             // Integral version
  return v % n;
}
template <std::floating_point T>
auto generic_mod(T v, T n) -> T {             // Floating point version
  return std::fmod(v, n);
}
// Overloading like regular functions — instead of one if-constexpr"""

ARITH_CONCEPT = r"""template <typename T>
concept Arithmetic = std::is_arithmetic_v<T>;

template <typename T>
concept Point = requires(T p) {
  requires std::is_same_v<decltype(p.x()), decltype(p.y())>;
  requires Arithmetic<decltype(p.x())>;
};"""

DIST_FINAL = r"""std::floating_point auto dist(Point auto p1, Point auto p2) {
  auto a = p1.x() - p2.x();
  auto b = p1.y() - p2.y();
  return std::sqrt(a*a + b*b);
}
// Errors now appear during instantiation, not final compilation"""

POINT2D_CONSTRAINED = r"""template <Arithmetic T> // T is now constrained!
class Point2D {
public:
  Point2D(T x, T y) : x_{x}, y_{y} {}
  auto x() { return x_; }
  auto y() { return y_; }
  // ...
private:
  T x_{};
  T y_{};
};
// Point2D{"2.0", "2.0"} now fails at instantiation."""

CONCEPT_VAR = r"""const auto& v = get_by_id(42);      // What can I do with v?
const Person auto& v = get_by_id(42); // The concept tells us
v.get_name();
// Concepts work wherever auto does: locals, returns, arguments.
// Standard concepts to know: std::equality_comparable,
// std::totally_ordered, std::movable, std::copyable,
// std::regular, std::semiregular."""

SAFE_CAST_INFO = r"""template <typename T> constexpr auto make_false() { return false; }
template <typename Dst, typename Src>
auto safe_cast(const Src& v) -> Dst{
  using namespace std;
  constexpr auto is_same_type = is_same_v<Src, Dst>;
  constexpr auto is_pointer_to_pointer =
    is_pointer_v<Src> && is_pointer_v<Dst>;
  constexpr auto is_float_to_float =
    is_floating_point_v<Src> && is_floating_point_v<Dst>;
  constexpr auto is_number_to_number =
    is_arithmetic_v<Src> && is_arithmetic_v<Dst>;
  constexpr auto is_intptr_to_ptr =
    (is_same_v<uintptr_t,Src> || is_same_v<intptr_t,Src>)
    && is_pointer_v<Dst>;
  constexpr auto is_ptr_to_intptr =
    is_pointer_v<Src> &&
    (is_same_v<uintptr_t,Dst> || is_same_v<intptr_t,Dst>);
  // ... the if-constexpr chain follows (next listing)"""

SAFE_CAST_CHAIN = r"""  if constexpr(is_same_type) {
    return v;
  }
  else if constexpr(is_intptr_to_ptr || is_ptr_to_intptr){
    return reinterpret_cast<Dst>(v);
  }
  else if constexpr(is_pointer_to_pointer) {
    assert(dynamic_cast<Dst>(v) != nullptr);
    return static_cast<Dst>(v);
  }
  else if constexpr (is_float_to_float) {
    auto casted = static_cast<Dst>(v);
    auto casted_back = static_cast<Src>(v);
    assert(!isnan(casted_back) && !isinf(casted_back));
    return casted;
  }
  else if constexpr (is_number_to_number) {
    auto casted = static_cast<Dst>(v);
    auto casted_back = static_cast<Src>(casted);
    assert(casted == casted_back);
    return casted;
  }
  else {
    static_assert(make_false<Src>(),"CastError");
    return Dst{}; // This can never happen,
    // the static_assert should have failed
  }
}
// make_false<T>() delays static_assert(false) until instantiation;
// a plain static_assert(false) would break the template outright."""

SAFE_CAST_GENERATED = r"""// With a regular if, safe_cast<int>(42.0f) would fail:
//   assert(dynamic_cast<int>(v) != nullptr); // Does not compile
// With if constexpr, only the live branch survives:
auto safe_cast(const float& v) -> int {
  constexpr auto is_same_type = false;
  constexpr auto is_pointer_to_pointer = false;
  constexpr auto is_float_to_float = false;
  constexpr auto is_number_to_number = true;
  constexpr auto is_intptr_to_ptr = false;
  constexpr auto is_ptr_to_intptr = false;
  if constexpr(is_same_type) { /* Eradicated */ }
  else if constexpr(is_intptr_to_ptr||is_ptr_to_intptr){/* ... */}
  else if constexpr(is_pointer_to_pointer) {/* Eradicated */}
  else if constexpr(is_float_to_float) {/* Eradicated */}
  else if constexpr(is_number_to_number) {
    auto casted = static_cast<int>(v);
    auto casted_back = static_cast<float>(casted);
    assert(casted == casted_back);
    return casted;
  }
  else { /* Eradicated */ }
}"""

BITMAP_ORIG = r"""// External function which loads a bitmap from the filesystem
auto load_bitmap_from_filesystem(const char* path) -> Bitmap {/* ... */}

// Bitmap cache
auto get_bitmap_resource(const std::string& path) -> const Bitmap& {
  // Static storage of all loaded bitmaps
  static auto loaded = std::unordered_map<std::string, Bitmap>{};
  // If the bitmap is already in loaded_bitmaps, return it
  if (loaded.count(path) > 0) {
    return loaded.at(path);
  }
  // The bitmap isn't already loaded, load and return it
  auto bitmap = load_bitmap_from_filesystem(path.c_str());
  loaded.emplace(path, std::move(bitmap));
  return loaded.at(path);
}
// Every call re-computes the hash of the string at RUNTIME."""

HASH_FN = r"""constexpr auto hash_function(const char* str) -> size_t {
  auto sum = size_t{0};
  for (auto ptr = str; *ptr != '\0'; ++ptr)
    sum += *ptr;
  return sum;
}

auto hash = hash_function("abc");
// The compiler generates: auto hash = size_t{294};
// (a=97, b=98, c=99)"""

PREHASHED = r"""class PrehashedString {
public:
  template <size_t N>
  constexpr PrehashedString(const char(&str)[N])
      : hash_{hash_function(&str[0])},
        size_{N - 1}, // The subtraction is to avoid null at end
        strptr_{&str[0]} {}
  auto operator==(const PrehashedString& s) const {
    return
      size_ == s.size_ &&
      std::equal(c_str(), c_str() + size_, s.c_str());
  }
  auto operator!=(const PrehashedString& s) const {
    return !(*this == s); }
  constexpr auto size()const{ return size_; }
  constexpr auto get_hash()const{ return hash_; }
  constexpr auto c_str()const->const char*{ return strptr_; }
private:
  size_t hash_{};
  size_t size_{};
  const char* strptr_{nullptr};
};
namespace std {
template <>
struct hash<PrehashedString> {
  constexpr auto operator()(const PrehashedString& s) const {
    return s.get_hash();
  }
};
} // namespace std"""

PREHASH_RULES = r"""// The template constructor accepts ONLY string literals
// (the class does not own the const char*):
// This compiles
auto prehashed_string = PrehashedString{"my_string"};
// This does not compile — the object would be broken if the
// str is modified
auto str = std::string{"my_string"};
auto prehashed_string = PrehashedString{str.c_str()};
// This does not compile — the object would be broken if the
// strptr is deleted
auto* strptr = new char[5];
auto prehashed_string = PrehashedString{strptr};"""

TEST_PREHASH = r"""auto test_prehashed_string() {
  const auto& hash_fn = std::hash<PrehashedString>{};
  const auto& str = PrehashedString("abc");
  return hash_fn(str);
}
// Clang's assembler for this function — exactly one statement:
//   mov eax, 294
//   ret
// The whole function ran at compile time!"""

BITMAP_PREHASH = r"""auto get_bitmap_resource(const PrehashedString& path) -> const Bitmap& {
  static auto loaded_bitmaps =
    std::unordered_map<PrehashedString, Bitmap>{};
  if (loaded_bitmaps.count(path) > 0) {
    return loaded_bitmaps.at(path);
  }
  auto bitmap = load_bitmap_from_filesystem(path.c_str());
  loaded_bitmaps.emplace(path, std::move(bitmap));
  return loaded_bitmaps.at(path);
}
auto test_get_bitmap_resource() { return get_bitmap_resource("abc"); }
// ~500 lines of assembler, but our magic sum is in there:
//   .quad   294                     # 0x126
// Change "abc" to "aaa" -> only that line changes:
//   .quad   291                     # 0x123
// => the hash was precalculated at compile time."""

# ------------------------------------------------------- demo presets (JS) ---
PRESETS8 = {
    "templates": {
        "label": "Templates & specializations (pp. 239–243)",
        "expect": "run",
        "note": "Book pp. 239–243: pow_n with deduction, Rectangle with "
                "CTAD, const_pow_n<N> generating one function per unique "
                "N (2→square, 3→cube), and the full specialization "
                "const_pow_n<2, int> = v*v kicking in only for ints.",
        "code": r"""#include <iostream>

// Book, pp.239-243 - creating templates
template <typename T>
auto pow_n(const T& v, int n) {
  auto product = T{1};
  for (int i = 0; i < n; ++i) {
    product *= v;
  }
  return product;
}

template <typename T>
class Rectangle {
public:
  Rectangle(T x, T y, T w, T h) : x_{x}, y_{y}, w_{w}, h_{h} {}
  auto area() const { return w_ * h_; }
  auto width() const { return w_; }
  auto height() const { return h_; }
private:
  T x_{}, y_{}, w_{}, h_{};
};

template <typename T>
auto is_square(const Rectangle<T>& r) {
  return r.width() == r.height();
}

template <int N, typename T>
auto const_pow_n(const T& v) {
  auto product = T{1};
  for (int i = 0; i < N; ++i) {
    product *= v;
  }
  return product;
}

// Full specialization: only for N == 2 AND int (p.242)
template<>
auto const_pow_n<2, int>(const int& v) {
  return v * v;
}

int main() {
  // Template argument deduction (p.240)
  auto x = pow_n(2.0f, 3);  // x is a float
  auto y = pow_n(3, 3);     // y is an int
  std::cout << "pow_n(2.0f,3) = " << x
            << ", pow_n(3,3) = " << y << "\n";

  // Class template + CTAD (p.241)
  auto r1 = Rectangle<float>{2.0f, 2.0f, 4.0f, 4.0f};
  auto r2 = Rectangle{-2, -2, 4, 4};   // Rectangle<int>
  std::cout << "r1 area = " << r1.area()
            << ", r2 is_square = " << is_square(r2) << "\n";

  // One function per unique N (p.241)
  std::cout << "const_pow_n<2>(4.0f) = " << const_pow_n<2>(4.0f)
            << ", const_pow_n<3>(4.0f) = " << const_pow_n<3>(4.0f)
            << "\n";

  // Specialization: int path uses v*v (p.242)
  std::cout << "const_pow_n<2, int>(7) = " << const_pow_n<2, int>(7)
            << " (specialization)\n";
}""",
    },
    "traits": {
        "label": "Type traits & sign_func (pp. 245–247)",
        "expect": "run",
        "note": "Book pp. 245–247: compile-time type checks with _v "
                "traits, metafunctions with _t, and sign_func — the "
                "is_unsigned_v branch folds away per type, exactly as "
                "Table 8.1 shows (unsigned always 1, signed compared "
                "against 0).",
        "code": r"""#include <type_traits>
#include <cstdint>
#include <iostream>

// Book, pp.245-247 - type traits
auto same_type = std::is_same_v<uint8_t, unsigned char>;
auto is_float_or_double = std::is_floating_point_v<decltype(3.f)>;

class Planet {};
class Mars : public Planet {};
class Sun {};
static_assert(std::is_base_of_v<Planet, Mars>);
static_assert(!std::is_base_of_v<Planet, Sun>);

// Transformations (_t):
using value_type = std::remove_pointer_t<int*>;  // -> int
using ptr_type = std::add_pointer_t<float>;      // -> float*
static_assert(std::is_same_v<value_type, int>);
static_assert(std::is_same_v<ptr_type, float*>);

// Table 8.1: different generated function per type
template<typename T>
auto sign_func(T v) -> int {
  if (std::is_unsigned_v<T>) {
    return 1;
  }
  return v < 0 ? -1 : 1;
}

int main() {
  std::cout << std::boolalpha
            << "is_same_v<uint8_t, unsigned char>: " << same_type
            << "\nis_floating_point_v<float>: " << is_float_or_double
            << "\n";

  auto unsigned_v = uint32_t{42};
  auto signed_v = int32_t{-42};
  std::cout << "sign(uint32_t{42}) = " << sign_func(unsigned_v)
            << "   (if-branch folded to true)\n";
  std::cout << "sign(int32_t{-42}) = " << sign_func(signed_v)
            << "   (if-branch folded to false)\n";
}""",
    },
    "constxp": {
        "label": "constexpr, consteval, if constexpr (pp. 247–253)",
        "expect": "run",
        "note": "Book pp. 247–253: sum() folds to 12 in a constant "
                "expression, consteval refuses runtime arguments, "
                "if constexpr generates speak(Bear/Duck/int) as three "
                "different functions, and generic_mod eradicates the "
                "invalid % branch for floats (all verified with "
                "static_assert at compile time).",
        "code": r"""#include <cmath>
#include <type_traits>
#include <iostream>
#include <cassert>

// Book, pp.247-253 - programming with constant expressions
constexpr auto sum(int x, int y, int z) { return x + y + z; }
static_assert(sum(3, 4, 5) == 12);   // evaluated at compile time

// Immediate function: compile time ONLY (p.249)
consteval auto csum(int x, int y, int z) { return x + y + z; }
static_assert(csum(1, 2, 3) == 6);
// auto v = csum(x, 2, 3);  // would NOT compile: x is not const

// if constexpr: compile-time polymorphism (pp.249-251)
struct Bear { auto roar() const { std::cout << "roar\n"; } };
struct Duck { auto quack() const { std::cout << "quack\n"; } };
template <typename Animal>
auto speak(const Animal& a) {
  if constexpr (std::is_same_v<Animal, Bear>) { a.roar(); }
  else if constexpr (std::is_same_v<Animal, Duck>) { a.quack(); }
  // else: empty function for any other type
}

// generic_mod: the % branch is eradicated for floats (p.252)
template <typename T>
auto generic_mod(const T& v, const T& n) -> T {
  assert(n != 0);
  if constexpr (std::is_floating_point_v<T>) {
    return std::fmod(v, n);
  } else {
    return v % n;   // would not compile for T == float
  }
}

int main() {
  constexpr auto value = sum(3, 4, 5);
  std::cout << "constexpr sum(3,4,5) = " << value << "\n";

  auto runtime_sum = sum(10, 20, 30);  // runtime context OK too
  std::cout << "runtime sum = " << runtime_sum << "\n";

  auto bear = Bear{};
  auto duck = Duck{};
  speak(bear);        // generated: a.roar()
  speak(duck);        // generated: a.quack()
  speak(42);          // generated: empty function

  std::cout << "generic_mod(7, 3) = " << generic_mod(7, 3) << "\n";
  std::cout << "generic_mod(7.5, 2.0) = "
            << generic_mod(7.5, 2.0) << "\n";
}""",
    },
    "staterr": {
        "label": "static_assert breaks the build (p. 254)",
        "expect": "error",
        "note": "Book p. 254: with static_assert(N >= 0) in "
                "const_pow_n, calling const_pow_n<-1> refuses to "
                "compile — 'better to break the build than have a "
                "program break at runtime'. The compiler error below "
                "is the expected result of this preset.",
        "code": r"""#include <iostream>

// Book, p.254 - static_assert triggers errors at COMPILE time
template <int N, typename T>
auto const_pow_n(const T& v) {
  static_assert(N >= 0, "N must be positive");
  auto product = T{1};
  for (int i = 0; i < N; ++i) {
    product *= v;
  }
  return product;
}

int main() {
  auto x = const_pow_n<5>(2);  // Compiles, N is positive
  std::cout << x << "\n";
  auto y = const_pow_n<-1>(2); // Does not compile, N is negative
  std::cout << y << "\n";
}""",
    },
    "concepts": {
        "label": "Constraints & concepts (pp. 255–263)",
        "expect": "run",
        "note": "Book pp. 255–263: Arithmetic + Point concepts, "
                "Point2D<Arithmetic T> rejecting const char*, "
                "dist(Point auto, Point auto) returning "
                "std::floating_point auto (outputs 5), and "
                "generic_mod split into two overloads — the concepts "
                "version of the if-constexpr example.",
        "code": r"""#include <concepts>
#include <type_traits>
#include <cmath>
#include <iostream>

// Book, pp.259-263 - defining and using concepts
template <typename T>
concept Arithmetic = std::is_arithmetic_v<T>;

template <typename T>
concept Point = requires(T p) {
  requires std::is_same_v<decltype(p.x()), decltype(p.y())>;
  requires Arithmetic<decltype(p.x())>;
};

template <Arithmetic T> // T is now constrained!
class Point2D {
public:
  Point2D(T x, T y) : x_{x}, y_{y} {}
  auto x() { return x_; }
  auto y() { return y_; }
private:
  T x_{};
  T y_{};
};

// Constrained interface + constrained return type (p.262)
std::floating_point auto dist(Point auto p1, Point auto p2) {
  auto a = p1.x() - p2.x();
  auto b = p1.y() - p2.y();
  return std::sqrt(a*a + b*b);
}

// Overloading with concepts instead of if constexpr (p.261)
template <std::integral T>
auto generic_mod(T v, T n) -> T {
  return v % n;
}
template <std::floating_point T>
auto generic_mod(T v, T n) -> T {
  return std::fmod(v, n);
}

int main() {
  auto p1 = Point2D{2, 2};
  auto p2 = Point2D{6, 5};
  std::cout << "dist = " << dist(p1, p2) << "\n";   // 5

  std::cout << "generic_mod(7, 3) = " << generic_mod(7, 3) << "\n";
  std::cout << "generic_mod(7.5, 2.0) = "
            << generic_mod(7.5, 2.0) << "\n";

  // Point2D{"2.0", "2.0"} would now fail at instantiation —
  // try uncommenting it:
  // auto bad = Point2D{"2.0", "2.0"};
}""",
    },
    "safecast": {
        "label": "Example 1: generic safe_cast (pp. 265–268)",
        "expect": "run",
        "note": "Book pp. 265–268: the full safe_cast with constexpr "
                "booleans and if constexpr — same-type passthrough, "
                "number casts verified by casting back, float loss "
                "accepted (unless inf/nan), pointer casts checked "
                "with dynamic_cast, pointer↔integer restricted to "
                "uintptr_t/intptr_t, everything else a compile error "
                "via make_false<T>().",
        "code": r"""#include <type_traits>
#include <cstdint>
#include <cassert>
#include <cmath>
#include <iostream>

// Book, pp.265-268 - a generic safe cast function
template <typename T> constexpr auto make_false() { return false; }

template <typename Dst, typename Src>
auto safe_cast(const Src& v) -> Dst {
  using namespace std;
  constexpr auto is_same_type = is_same_v<Src, Dst>;
  constexpr auto is_pointer_to_pointer =
    is_pointer_v<Src> && is_pointer_v<Dst>;
  constexpr auto is_float_to_float =
    is_floating_point_v<Src> && is_floating_point_v<Dst>;
  constexpr auto is_number_to_number =
    is_arithmetic_v<Src> && is_arithmetic_v<Dst>;
  constexpr auto is_intptr_to_ptr =
    (is_same_v<uintptr_t,Src> || is_same_v<intptr_t,Src>)
    && is_pointer_v<Dst>;
  constexpr auto is_ptr_to_intptr =
    is_pointer_v<Src> &&
    (is_same_v<uintptr_t,Dst> || is_same_v<intptr_t,Dst>);

  if constexpr(is_same_type) {
    return v;
  }
  else if constexpr(is_intptr_to_ptr || is_ptr_to_intptr){
    return reinterpret_cast<Dst>(v);
  }
  else if constexpr(is_pointer_to_pointer) {
    assert(dynamic_cast<Dst>(v) != nullptr);
    return static_cast<Dst>(v);
  }
  else if constexpr (is_float_to_float) {
    auto casted = static_cast<Dst>(v);
    // (the book prints static_cast<Src>(v) here; casting the
    //  RESULT back is the intended check)
    auto casted_back = static_cast<Src>(casted);
    assert(!isnan(casted_back) && !isinf(casted_back));
    return casted;
  }
  else if constexpr (is_number_to_number) {
    auto casted = static_cast<Dst>(v);
    auto casted_back = static_cast<Src>(casted);
    assert(casted == casted_back);
    return casted;
  }
  else {
    static_assert(make_false<Src>(),"CastError");
    return Dst{};
  }
}

// A polymorphic hierarchy for the pointer test
struct Animal { virtual ~Animal() = default; };
struct Dog : Animal { };

int main() {
  // Same type: passthrough
  auto a = safe_cast<int>(42);
  std::cout << "same type: " << a << "\n";

  // Arithmetic: cast back and verify (p.267)
  auto b = safe_cast<int>(42.0f);
  auto c = safe_cast<double>(3);
  std::cout << "42.0f -> " << b << ", 3 -> double " << c << "\n";

  // Float to float: precision loss allowed, inf/nan is not
  auto d = safe_cast<float>(3.14);
  std::cout << "3.14 -> float " << d << "\n";

  // Pointer to integer: only uintptr_t/intptr_t are allowed
  Dog dog;
  Animal* base = &dog;
  auto addr = safe_cast<uintptr_t>(base);
  auto back = safe_cast<Animal*>(addr);
  std::cout << "ptr -> uintptr_t -> ptr roundtrip ok: "
            << (back == base) << "\n";

  // Pointer to pointer: verified with dynamic_cast
  auto* dog_again = safe_cast<Dog*>(base);
  std::cout << "dynamic_cast verified downcast: "
            << (dog_again == &dog) << "\n";

  // Anything else (e.g. safe_cast<std::string>(42)) would be a
  // compile error through static_assert(make_false<Src>()).
}""",
    },
    "prehash": {
        "label": "Example 2: compile-time hash (pp. 268–273)",
        "expect": "run",
        "note": "Book pp. 268–273: constexpr hash_function folds "
                "'abc' → 294 (97+98+99) into the binary — the book "
                "verified `mov eax, 294 / ret` in Clang's assembler "
                "and `.quad 294 # 0x126` inside the bitmap cache. "
                "Here: static_assert proves it at compile time, and "
                "PrehashedString (literals only!) serves an "
                "unordered_map with the precomputed hash.",
        "code": r"""#include <functional>
#include <string>
#include <unordered_map>
#include <iostream>
#include <cassert>

// Book, pp.270-273 - hashing strings at compile time
constexpr auto hash_function(const char* str) -> size_t {
  auto sum = size_t{0};
  for (auto ptr = str; *ptr != '\0'; ++ptr)
    sum += *ptr;
  return sum;
}

// Proven at COMPILE time (97 + 98 + 99 = 294):
static_assert(hash_function("abc") == 294);
static_assert(hash_function("aaa") == 291);   // 97 * 3

class PrehashedString {
public:
  template <size_t N>
  constexpr PrehashedString(const char(&str)[N])
      : hash_{hash_function(&str[0])},
        size_{N - 1}, // avoid the null at the end
        strptr_{&str[0]} {}
  auto operator==(const PrehashedString& s) const {
    return
      size_ == s.size_ &&
      std::equal(c_str(), c_str() + size_, s.c_str());
  }
  auto operator!=(const PrehashedString& s) const {
    return !(*this == s); }
  constexpr auto size() const { return size_; }
  constexpr auto get_hash() const { return hash_; }
  constexpr auto c_str() const -> const char* { return strptr_; }
private:
  size_t hash_{};
  size_t size_{};
  const char* strptr_{nullptr};
};
namespace std {
template <>
struct hash<PrehashedString> {
  constexpr auto operator()(const PrehashedString& s) const {
    return s.get_hash();
  }
};
} // namespace std

int main() {
  // The whole call executes at compile time (pp.272):
  const auto& str = PrehashedString("abc");
  std::cout << "hash(\"abc\") = " << std::hash<PrehashedString>{}(str)
            << "  (book: mov eax, 294 / ret)\n";
  std::cout << "hash(\"aaa\") = "
            << std::hash<PrehashedString>{}(PrehashedString{"aaa"})
            << "  (book: .quad 291 in the bitmap cache)\n";

  // The bitmap cache, now keyed by PrehashedString (p.273)
  auto loaded = std::unordered_map<PrehashedString, int>{};
  loaded.emplace(PrehashedString{"my_bitmap.png"}, 1);
  auto it = loaded.find(PrehashedString{"my_bitmap.png"});
  std::cout << "cache lookup hit: " << (it != loaded.end())
            << ", entries: " << loaded.size() << "\n";

  // Comparison still works on top of the precomputed hash
  assert(PrehashedString{"abc"} == PrehashedString{"abc"});
  assert(PrehashedString{"abc"} != PrehashedString{"abd"});
  std::cout << "equality via content, hash via precomputation\n";
}""",
    },
}

# --------------------------------------------------------------- TOC chips ---
TOC8 = "\n      ".join([
    '<a href="#ch8-overview">8 · Overview</a>',
    '<a href="#ch8-meta">8 · Metaprogramming</a>',
    '<a href="#ch8-templates">8 · Templates</a>',
    '<a href="#ch8-traits">8 · Type traits</a>',
    '<a href="#ch8-constexpr">8 · constexpr</a>',
    '<a href="#ch8-ifconstexpr">8 · if constexpr</a>',
    '<a href="#ch8-checks">8 · Compile-time checks</a>',
    '<a href="#ch8-problems">8 · The problems</a>',
    '<a href="#ch8-concepts">8 · Concepts</a>',
    '<a href="#ch8-safecast">8 · safe_cast</a>',
    '<a href="#ch8-hash">8 · Compile-time hash</a>',
    '<a href="#ch8-takeaways">8 · Takeaways</a>',
    '<a href="#ch8-demo">8 · Live demo</a>',
])

# ------------------------------------------------------------ chapter body ---
CH8_BODY = r"""
<section id="ch8-overview">
  <h2>75 · Chapter 8 — Compile-Time Programming (pp. 237–274)</h2>
  <p>
    C++ evaluates expressions at compile time, so values are already
    calculated when the program runs. Metaprogramming has been possible
    since C++98, but <code>constexpr</code>, <code>if constexpr</code>
    and C++20 concepts made it look like <strong>regular code</strong>.
    Topics:
  </p>
  <ul>
    <li>Metaprogramming with templates + C++20 <strong>abbreviated function templates</strong>;</li>
    <li>Inspecting and manipulating types with <strong>type traits</strong>;</li>
    <li><strong>Constant expressions</strong> evaluated by the compiler;</li>
    <li>C++20 <strong>concepts</strong> to constrain template parameters;</li>
    <li><strong>Real-world examples</strong> of metaprogramming.</li>
  </ul>
</section>

<section id="ch8-meta">
  <h2>76 · Introduction to template metaprogramming</h2>
  <p>
    Regular C++ code is transformed into machine code.
    <strong>Metaprogramming writes code that transforms itself into
    regular C++ code</strong> — avoiding duplication across types, or
    precomputing values before the program executes. Nothing stops you
    from generating C++ with other languages (preprocessor macros, a
    Python script, …):
  </p>
  <figure class="fig">
    <img src="__C8_FIG1__" alt="Metaprogram generating C++ code which compiles to machine code">
    <figcaption>Figure 8.1: A metaprogram generates regular C++ code that will later be compiled into machine code (chapter, p. 238)</figcaption>
  </figure>
  <p>
    But with C++ we write the metaprogram <strong>inside the language
    itself</strong> — templates and constant expressions the compiler
    executes for us:
  </p>
  <figure class="fig">
    <img src="__C8_FIG2__" alt="Two phases: metaprogram produces regular C++ which compiles to machine code">
    <figcaption>Figure 8.2: Compile-time programming in C++. The metaprogram that will generate regular C++ code is written in C++ itself (chapter, p. 239)</figcaption>
  </figure>
  <p>Advantages of in-language metaprograms:</p>
  <ul>
    <li>We don't have to parse C++ — the compiler does that for us;</li>
    <li>Excellent support for <strong>analyzing and manipulating C++ types</strong>;</li>
    <li>Metaprogram and regular code are <strong>mixed in the same source</strong> (sometimes hard to tell what runs when — but generally the right thing).</li>
  </ul>
  <p>
    Two conceptual phases: <strong>constant evaluation</strong> (templates
    and constant expressions produce regular functions/classes/values)
    and then normal compilation to machine code. Instantiation = the
    compiler using a template to generate a class or function. Remember
    the main use case: <strong>great libraries</strong> — hide complex
    constructs behind good interfaces so user code stays readable.
  </p>
</section>

<section id="ch8-templates">
  <h2>77 · Creating templates</h2>
  <p>
    A function template generates one function per unique set of
    template arguments — no more per-type copies written by hand:
  </p>
  __C8_POWN__
  <p>
    Explicit arguments can (preferably) be omitted —
    <strong>template argument deduction</strong>:
  </p>
  <p>Class templates work the same way, including <strong>CTAD</strong>
     (class template argument deduction):</p>
  __C8_RECTANGLE__

  <h3>Using integers as template parameters</h3>
  <p>
    Templates accept value parameters too — every unique
    <code>N</code> generates a <em>new function</em>, while ordinary
    parameters like <code>v</code> don't:
  </p>
  __C8_CONSTPOW__

  <h3>Providing specializations</h3>
  <p>
    Custom implementations for certain template arguments — full
    specialization for functions (all parameters must be fixed):
  </p>
  __C8_SPECIALIZATION__

  <h3>How the compiler handles a template function</h3>
  __C8_EXPANSION__
  <p>
    The template code generates non-templated C++ code; if it doesn't
    compile, the error is caught <strong>at compile time</strong>.
    <em>"Imagine how the expected regular C++ code is intended to
    be."</em>
  </p>

  <h3>Abbreviated function templates</h3>
  <p>
    C++20 adopts the generic-lambda style — <code>auto</code> parameters
    <em>are</em> a function template:
  </p>
  __C8_ABBREV__

  <h3>Receiving the type of a variable with decltype</h3>
  <p>
    <code>decltype</code> retrieves a type when no name is available —
    but watch out: <code>decltype(v)</code> for a
    <code>const T&amp;</code> parameter is a const reference. The
    common generic-code pattern removes cv/ref first:
  </p>
  __C8_DECLTYPE__
</section>

<section id="ch8-traits">
  <h2>78 · Type traits</h2>
  <p>
    Inside templates the concrete types aren't known until
    instantiation — <strong>type traits</strong>
    (<code>&lt;type_traits&gt;</code>, all evaluated at compile time)
    extract the information needed to generate correct, efficient code.
    Two categories:
  </p>
  <ul>
    <li><strong>Boolean/integer queries</strong> — end with <code>_v</code>
        (C++17; older code writes
        <code>std::is_floating_point&lt;float&gt;::value</code>);</li>
    <li><strong>Type transformations (metafunctions)</strong> — end with
        <code>_t</code>, return a new type.</li>
  </ul>
  __C8_TRAITSCHECK__
  __C8_TRAITSTRANSFORM__
  <p>
    In use: <code>sign_func()</code> returns 1 immediately for unsigned
    types — the compiler folds the branch per instantiation:
  </p>
  __C8_SIGNFUNC__
  <table class="btable">
    <caption>Table 8.1: Based on the type we pass to sign_func() (left column), different functions are generated by the compiler (right column) (chapter, p. 247)</caption>
    <tr>
      <th>Used with an unsigned integer...</th>
      <th>...generated function:</th>
    </tr>
    <tr>
      <td><div class="code"><pre><code>auto unsigned_v = uint32_t{42};
auto sign = sign_func(unsigned_v);</code></pre></div></td>
      <td><div class="code"><pre><code>int sign_func(uint32_t v) {
  if (true) {
    return 1;
  }
  return v &lt; 0 ? -1 : 1;
}</code></pre></div></td>
    </tr>
    <tr>
      <th>Used with a signed integer...</th>
      <th>...generated function:</th>
    </tr>
    <tr>
      <td><div class="code"><pre><code>auto signed_v = int32_t{-42};
auto sign = sign_func(signed_v);</code></pre></div></td>
      <td><div class="code"><pre><code>int sign_func(int32_t v) {
  if (false) {
    return 1;
  }
  return v &lt; 0 ? -1 : 1;
}</code></pre></div></td>
    </tr>
  </table>
</section>

<section id="ch8-constexpr">
  <h2>79 · Programming with constant expressions</h2>
  <p>
    <code>constexpr</code> tells the compiler the expression
    <strong>should be evaluated at compile time</strong>. As a function
    specifier it means: evaluate at compile time <em>if the conditions
    allow it</em>, otherwise run like a regular function. Restrictions:
    no local statics, no thread_local, only calling other constexpr
    functions.
  </p>
  __C8_CONSTEXPRV__
  __C8_CONSTEXPRSUM__
  <p>
    Summary: invoked from a constant expression with constant arguments
    → <strong>guaranteed</strong> compile-time; otherwise the compiler
    <em>might</em> still fold it:
  </p>
  __C8_CONSTEXPRRUNTIME__

  <h3>Declaring immediate functions using consteval</h3>
  <p>
    <code>consteval</code> (C++20) <strong>limits a function to
    compile-time use only</strong> — an <em>immediate function</em>:
  </p>
  __C8_CONSTEVAL__
</section>

<section id="ch8-ifconstexpr">
  <h2>80 · if constexpr and polymorphism</h2>
  <p>
    <code>if constexpr</code> lets a template evaluate different scopes
    at compile time — <strong>compile-time polymorphism</strong>. The
    naive <code>speak()</code> with a regular <code>if</code> fails even
    for Bear, because the discarded branch is still compiled:
  </p>
  __C8_SPEAKBAD__
  <p><code>if constexpr</code> discards the scope entirely — one
     generated function per type:</p>
  __C8_SPEAKGOOD__
  <h3>Comparison with runtime polymorphism</h3>
  <p>The inheritance/virtual version of the same thing:</p>
  __C8_POLYVIRTUAL__
  <figure class="fig">
    <img src="__C8_FIG3__" alt="Runtime polymorphism via virtuals vs compile-time polymorphism via overloading and if constexpr">
    <figcaption>Figure 8.3: Runtime polymorphism is supported by virtual functions whereas compile time polymorphism is supported by function/operator overloading and if constexpr (chapter, p. 252)</figcaption>
  </figure>
  <p>
    Objects must be reached through pointers/references and the type is
    inferred at <em>runtime</em> — a performance loss versus the
    compile-time version where everything is known when the application
    executes.
  </p>

  <h3>Example: the generic modulus function</h3>
  <p>
    <code>%</code> works for integers, <code>std::fmod()</code> for
    floats. With a regular <code>if</code>, the float instantiation
    still compiles the invalid <code>v % n</code> branch:
  </p>
  __C8_GENERICMODBAD__
  <p>With <code>if constexpr</code> the invalid code is eradicated:</p>
  __C8_GENERICMODGOOD__
</section>

<section id="ch8-checks">
  <h2>81 · Checking programming errors at compile time</h2>
  <p>
    <code>assert()</code> validates invariants at <strong>runtime</strong>
    (Chapter 2) — but strive to detect errors as early as possible:
    with constant expressions, <code>static_assert()</code> catches them
    <strong>when compiling</strong>. <em>"It's better to break the build
    than have a program break at runtime."</em>
  </p>
  __C8_ASSERTPOW__
  <p>The same guard on the template version, checked by the compiler:</p>
  __C8_STATICPOW__
  <div class="callout">
    <b>With regular variables</b> the compiler knows only the type, not
    the value. <b>With compile-time values</b> it knows both — which is
    what lets it compute other compile-time values and reject bad ones
    before the program ever runs.
  </div>
</section>

<section id="ch8-problems">
  <h2>82 · Constraints and concepts: the problems</h2>
  <p>Four issues with unconstrained metaprogramming:</p>
  <ol>
    <li><strong>Interfaces are too generic</strong> — <code>auto dist(auto, auto)</code> reveals nothing about requirements;</li>
    <li><strong>Type errors are caught late</strong> — deep inside instantiation, with messages about the template's implementation;</li>
    <li><strong>Unconstrained parameters make metaprogramming hard</strong> — no meaningful types to reason with;</li>
    <li><strong><code>if constexpr</code> polymorphism doesn't scale</strong> — hard to read and write at larger scale.</li>
  </ol>
  <p>The running example — an unconstrained Point2D and dist():</p>
  __C8_POINT2D__
  <figure class="fig">
    <img src="__C8_FIG4__" alt="Two points p1 p2 with the Euclidean distance between them">
    <figcaption>Figure 8.4: Finding the Euclidean distance between p1 and p2 (chapter, p. 256)</figcaption>
  </figure>
  __C8_DISTTEST__
  <p>Works and outputs 5 — but nothing in the interface says so. Pass
     integers and the error surfaces inside dist()'s body:</p>
  __C8_DISTBAD__
  <p>
    Even worse: <code>Point2D&lt;const char*&gt;</code>
    <strong>compiles and runs</strong> with nonsense output — exactly
    what constraints catch at instantiation instead:
  </p>
  __C8_DISTWORSE__
  <figure class="fig">
    <img src="__C8_FIG5__" alt="Error caught early at instantiation with concepts vs late at final compilation without">
    <figcaption>Figure 8.5: Type errors can be caught at instantiation phase using constraints and concepts (chapter, p. 258)</figcaption>
  </figure>
</section>

<section id="ch8-concepts">
  <h2>83 · Constraints and concepts: the syntax</h2>
  <h3>Defining new concepts</h3>
  __C8_CONCEPTDEF__
  <p>
    The standard's <code>&lt;concepts&gt;</code> header already defines
    <code>std::floating_point</code> etc. — prefer those. The
    <code>requires</code> keyword adds statements to a concept (this is
    the Ranges library's <code>range</code> concept from Chapter 6):
  </p>
  __C8_CONCEPTREQUIRES__

  <h3>Constraining types with concepts</h3>
  <p>Four spellings of the same constraint:</p>
  __C8_CONSTRAINWAYS__

  <h3>Function overloading</h3>
  <p>
    Concepts let templates overload <strong>like ordinary
    functions</strong> — the clean replacement for the
    <code>generic_mod</code> if-constexpr:
  </p>
  __C8_GENERICMODOVERLOAD__

  <h3>A constrained version of the Point2D template</h3>
  __C8_ARITHCONCEPT__
  <p>The interface finally documents itself:</p>
  __C8_DISTFINAL__
  <p>
    Constrain the class too — <code>Point2D{"2.0", "2.0"}</code> now
    fails at instantiation:
  </p>
  __C8_POINT2DCONSTRAINED__

  <h3>Adding constraints to your code</h3>
  <p>
    A concept is like a type — both specify supported operations — but a
    concept says nothing about <em>storage</em> (<code>sizeof</code>
    works on types, not concepts). In front of <code>auto</code>, a
    concept expresses intent without spelling the type:
  </p>
  __C8_CONCEPTVAR__
  <p>
    <b>Concepts in the standard library:</b> <code>&lt;concepts&gt;</code>
    adds comparison concepts (<code>std::equality_comparable</code>,
    <code>std::totally_ordered</code>) and object concepts
    (<code>std::movable</code>, <code>std::copyable</code>,
    <code>std::regular</code>, <code>std::semiregular</code>). Keep them
    in mind before defining your own — the right level of generality is
    not trivial; build new concepts on existing ones.
  </p>
</section>

<section id="ch8-safecast">
  <h2>84 · Example 1: a generic safe_cast</h2>
  <p>
    Casting can lose values (narrowing, negative → unsigned, pointer →
    wrong integer, double → overflowed float, unrelated pointers).
    <code>safe_cast()</code> verifies casts in debug mode and casts as
    fast as possible in release — different checks per type pair, and
    <strong>anything unverified fails to compile</strong>. First, gather
    the facts as <code>constexpr</code> booleans (constexpr, not const —
    <code>if constexpr</code> needs them):
  </p>
  __C8_SAFECASTINFO__
  <p>Then branch with <code>if constexpr</code>, verifying each cast:</p>
  __C8_SAFECASTCHAIN__
  <p>
    The <code>make_false&lt;T&gt;()</code> trick delays
    <code>static_assert(false)</code> until instantiation — a plain
    <code>static_assert(false)</code> would break the template
    outright. Why <code>if constexpr</code> is mandatory — the
    number-to-number instantiation of a regular <code>if</code> version:
  </p>
  __C8_SAFECASTGENERATED__
</section>

<section id="ch8-hash">
  <h2>85 · Example 2: hash strings at compile time</h2>
  <p>
    A bitmap cache keyed by strings re-hashes the path
    <strong>on every lookup</strong>:
  </p>
  __C8_BITMAPORIG__
  <p>
    Move the hash to compile time — a <code>constexpr</code> function
    over a raw literal:
  </p>
  __C8_HASHFN__
  <p>
    (The book notes this is a micro-optimization — a tiny operation —
    but the technique applies wherever a computation can move out of
    the runtime. Also: summing ASCII is a <em>bad</em> hash — use
    <code>boost::hash_combine</code> from Chapter 4 in real code.)
    The string class that uses it:
  </p>
  __C8_PREHASHED__
  <p>
    The templated constructor accepts <strong>only string
    literals</strong> — the class doesn't own the pointer:
  </p>
  __C8_PREHASHRULES__
  <p>
    Evaluating it: Clang's assembler for the test function is exactly
    two instructions —
  </p>
  __C8_TESTPREHASH__
  <p>
    Inside the full bitmap cache (~500 lines of assembly) the magic
    sum appears as a constant — and changing "abc" to "aaa" changes
    <em>only that line</em>, proving the hash was precalculated:
  </p>
  __C8_BITMAPPREHASH__
  <div class="callout">
    <b>Two takeaways from the examples:</b> compile-time safety checks
    find bugs <em>without running the program</em> (no coverage tests
    needed), and moving expensive operations to compile time makes the
    final program faster.
  </div>
</section>

<section id="ch8-takeaways">
  <h2>86 · Chapter 8 — key takeaways</h2>
  <ol>
    <li><strong>Metaprogramming in C++</strong> = templates + constant
        expressions executed by the compiler itself — two phases:
        constant evaluation, then machine code; generate one function
        per unique template argument set (explicit or deduced);</li>
    <li><strong>Specialize</strong> fully for functions (all parameters
        fixed), partially for classes only — functions overload instead;</li>
    <li><strong>C++20 abbreviated templates</strong>
        (<code>auto</code> parameters) + <code>decltype</code> +
        <code>remove_cvref</code> — or give lambdas explicit
        <code>&lt;class T&gt;</code> parameters;</li>
    <li><strong>Type traits:</strong> <code>_v</code> queries
        (<code>is_same_v</code>, <code>is_base_of_v</code>,
        <code>is_unsigned_v</code>…) and <code>_t</code>
        transformations (<code>remove_pointer_t</code>,
        <code>remove_cvref</code>) — all compile-time;</li>
    <li><strong>constexpr</strong> = compile time <em>if possible</em>;
        <strong>consteval</strong> = compile time <em>only</em>;
        <strong>if constexpr</strong> = discard branches per type —
        compile-time polymorphism without vtables (Fig 8.3);</li>
    <li><strong>static_assert breaks the build</strong> instead of the
        program — with compile-time values the compiler knows type
        <em>and</em> value;</li>
    <li><strong>Concepts fix the four template problems</strong> —
        self-documenting interfaces, errors at instantiation (not deep
        in bodies), reason-able constraints, scalable overloads instead
        of if-constexpr chains; four spellings, prefer standard concepts
        as building blocks;</li>
    <li><strong>safe_cast:</strong> constexpr booleans + if constexpr +
        cast-back verification + <code>make_false&lt;T&gt;()</code> —
        checked in debug, fast in release, unverifiable pairs refuse to
        compile;</li>
    <li><strong>Compile-time hashing:</strong> <code>constexpr</code>
        hash_function("abc") = 294 folded into the binary
        (<code>mov eax, 294 / ret</code>), PrehashedString restricted
        to literals via its templated constructor — proved by editing
        one <code>.quad</code> line in the assembler.</li>
  </ol>
</section>

<section id="ch8-demo">
  <h2>87 · Live demo — run Chapter 8's code</h2>
  <p>
    Seven presets on <code>g++ -std=c++20 -O1</code>. One
    (<em>static_assert</em>) <strong>fails to compile on purpose</strong>
    — the build breaking <em>is</em> the expected result.
  </p>
  <div class="demo-box" data-demo="ch8">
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
    "__C8_POWN__": lambda: H.block("C++", POW_N),
    "__C8_RECTANGLE__": lambda: H.block("C++", RECTANGLE),
    "__C8_CONSTPOW__": lambda: H.block("C++", CONST_POW),
    "__C8_SPECIALIZATION__": lambda: H.block("C++ — full specialization", SPECIALIZATION),
    "__C8_EXPANSION__": lambda: H.block("C++ — six calls, four functions", EXPANSION),
    "__C8_ABBREV__": lambda: H.block("C++20 — abbreviated vs traditional", ABBREV),
    "__C8_DECLTYPE__": lambda: H.block("C++", DECLTYPE),
    "__C8_TRAITSCHECK__": lambda: H.block("C++", TRAITS_CHECK),
    "__C8_TRAITSTRANSFORM__": lambda: H.block("C++", TRAITS_TRANSFORM),
    "__C8_SIGNFUNC__": lambda: H.block("C++", SIGN_FUNC),
    "__C8_CONSTEXPRV__": lambda: H.block("C++", CONSTEXPR_V),
    "__C8_CONSTEXPRSUM__": lambda: H.block("C++", CONSTEXPR_SUM),
    "__C8_CONSTEXPRRUNTIME__": lambda: H.block("C++ — runtime context", CONSTEXPR_RUNTIME),
    "__C8_CONSTEVAL__": lambda: H.block("C++20 — immediate function", CONSTEVAL),
    "__C8_SPEAKBAD__": lambda: H.block("C++ — with a regular if", SPEAK_BAD),
    "__C8_SPEAKGOOD__": lambda: H.block("C++20 — with if constexpr", SPEAK_GOOD),
    "__C8_POLYVIRTUAL__": lambda: H.block("C++ — runtime polymorphism", POLY_VIRTUAL),
    "__C8_GENERICMODBAD__": lambda: H.block("C++ — fails for float", GENERIC_MOD_BAD),
    "__C8_GENERICMODGOOD__": lambda: H.block("C++ — if constexpr fixes it", GENERIC_MOD_GOOD),
    "__C8_ASSERTPOW__": lambda: H.block("C++ — runtime assert", ASSERT_POW),
    "__C8_STATICPOW__": lambda: H.block("C++ — compile-time static_assert", STATIC_POW),
    "__C8_POINT2D__": lambda: H.block("C++ — unconstrained", POINT2D),
    "__C8_DISTTEST__": lambda: H.block("C++", DIST_TEST),
    "__C8_DISTBAD__": lambda: H.block("C++ — the late error", DIST_BAD),
    "__C8_DISTWORSE__": lambda: H.block("C++ — compiles, but nonsense", DIST_WORSE),
    "__C8_CONCEPTDEF__": lambda: H.block("C++20 — defining concepts", CONCEPT_DEF),
    "__C8_CONCEPTREQUIRES__": lambda: H.block("C++20 — requires", CONCEPT_REQUIRES),
    "__C8_CONSTRAINWAYS__": lambda: H.block("C++20 — four spellings", CONSTRAIN_WAYS),
    "__C8_GENERICMODOVERLOAD__": lambda: H.block("C++20 — overloading with concepts", GENERIC_MOD_OVERLOAD),
    "__C8_ARITHCONCEPT__": lambda: H.block("C++20", ARITH_CONCEPT),
    "__C8_DISTFINAL__": lambda: H.block("C++20 — the final dist()", DIST_FINAL),
    "__C8_POINT2DCONSTRAINED__": lambda: H.block("C++20", POINT2D_CONSTRAINED),
    "__C8_CONCEPTVAR__": lambda: H.block("C++20 — concepts with auto", CONCEPT_VAR),
    "__C8_SAFECASTINFO__": lambda: H.block("C++20 — gathering the facts", SAFE_CAST_INFO),
    "__C8_SAFECASTCHAIN__": lambda: H.block("C++20 — the if-constexpr chain", SAFE_CAST_CHAIN),
    "__C8_SAFECASTGENERATED__": lambda: H.block("C++ — what survives for safe_cast<int>", SAFE_CAST_GENERATED),
    "__C8_BITMAPORIG__": lambda: H.block("C++ — the runtime-hash version", BITMAP_ORIG),
    "__C8_HASHFN__": lambda: H.block("C++ — constexpr hash", HASH_FN),
    "__C8_PREHASHED__": lambda: H.block("C++ — PrehashedString", PREHASHED),
    "__C8_PREHASHRULES__": lambda: H.block("C++ — literals only", PREHASH_RULES),
    "__C8_TESTPREHASH__": lambda: H.block("C++ + assembler", TEST_PREHASH),
    "__C8_BITMAPPREHASH__": lambda: H.block("C++ — the cache + assembler proof", BITMAP_PREHASH),
    **{f"__C8_FIG{i}__": (lambda i=i: FIG8[i]) for i in range(1, 6)},
}


def build_ch8_body() -> str:
    """Assemble the chapter-8 HTML with all listings/figures embedded."""
    body = CH8_BODY
    for ph, fn in REPLACEMENTS.items():
        body = body.replace(ph, fn())
    return body
