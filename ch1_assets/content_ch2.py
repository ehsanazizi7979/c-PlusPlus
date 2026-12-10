"""Chapter 2 content for chapter1-summary.html.

All code listings are transcribed from Chapter 2, "Essential C++ Techniques"
(book pages 17-66) of C++ High Performance, Second Edition (Andrist & Sehr,
Packt 2020), from the PDF stored in this repository.
"""
import build_html as H  # noqa: E402  (helpers: block, duo, data_uri)

# ---------------------------------------------------------------- figures ---
FIG2_1 = H.data_uri("fig2_1_copy.png")   # Figure 2.1 (book p. 25)
FIG2_2 = H.data_uri("fig2_2_swap.png")   # Figure 2.2 (book p. 25)
FIG2_3 = H.data_uri("fig2_3_move.png")   # Figure 2.3 (book p. 26)

# --------------------------------------------------------------- listings ---
FOO_TRAD = r"""struct Foo {
  int val() const {
    return m_;
  }
  const int& cref() const {
    return m_;
  }
  int& mref() {
    return m_;
  }
  int m_{};
};"""

FOO_AUTO = r"""struct Foo {
  auto val() const {
    return m_;
  }
  auto& cref() const {
    return m_;
  }
  auto& mref() {
    return m_;
  }
  int m_{};
};"""

SYNTAX_TABLE = r"""Return type     Syntactic variants (a, b, and c correspond to the same result):

Value
auto val() const                // a) auto, deduced type
auto val() const -> int         // b) auto, trailing type
int val() const                 // c) explicit type

Const reference
auto& cref() const              // a) auto, deduced type
auto cref() const -> const int& // b) auto, trailing type
const int& cref() const         // c) explicit type

Mutable reference
auto& mref()                    // a) auto, deduced type
auto mref() -> int&             // b) auto, trailing type
int& mref()                     // c) explicit type"""

DECLTYPE = r"""int val_wrapper() { return val(); }    // Returns int
int& mref_wrapper() { return mref(); } // Returns int&

// With auto, both deduce int:
auto val_wrapper() { return val(); }   // Returns int
auto mref_wrapper() { return mref(); } // Also returns int

// decltype(auto) forwards the exact type:
decltype(auto) val_wrapper() { return val(); }   // Returns int
decltype(auto) mref_wrapper() { return mref(); } // Returns int&"""

AUTO_VARS = r"""auto i = 0;
auto x = Foo{};
auto y = create_object();
auto z = std::mutex{};     // OK since C++17"""

CONSTREF = r"""void some_func(const std::string& a, const std::string& b) {
  const auto& str = a + b;  // a + b returns a temporary
  // ...
} // str goes out of scope, temporary will be destroyed"""

AUTOREF = r"""auto foo = Foo{};
auto& cref = foo.cref(); // cref is a const reference
auto& mref = foo.mref(); // mref is a mutable reference"""

PTR_LOOPHOLE = r"""class Foo {
public:
  Foo(int* ptr) : ptr_{ptr} {}
  auto set_ptr_val(int v) const {
    *ptr_ = v; // Compiles despite function being declared const!
  }
private:
  int* ptr_{};
};

int main() {
  auto i = 0;
  const auto foo = Foo{&i};
  foo.set_ptr_val(42);
}"""

PROPAGATE = r"""#include <experimental/propagate_const>
class Foo {
public:
  Foo(int* ptr) : ptr_{ptr} {}
  auto set_ptr(int* p) const {
    ptr_ = p;  // Will not compile, as expected
  }
  auto set_val(int v) const {
    val_ = v;  // Will not compile, as expected
  }
  auto set_ptr_val(int v) const {
    *ptr_ = v; // Will not compile, const is propagated
  }
private:
  std::experimental::propagate_const<int*> ptr_ = nullptr;
  int val_{};
};"""

WIDGET_COPY = r"""auto a = Widget{};
auto b = a;        // Copy-construction"""

WIDGET_SWAP = r"""auto a = Widget{};
auto b = Widget{};
std::swap(a, b);"""

WIDGET_MOVE = r"""auto a = Widget{};
auto b = std::move(a); // Tell the compiler to move the resource into b"""

BUFFER_CTOR = r"""class Buffer {
public:
  // Constructor
  Buffer(const std::initializer_list<float>& values)
      : size_{values.size()} {
    ptr_ = new float[values.size()];
    std::copy(values.begin(), values.end(), ptr_);
  }
  auto begin() const { return ptr_; }
  auto end() const { return ptr_ + size_; }
  /* The 5 special functions are defined below */
private:
  size_t size_{0};
  float* ptr_{nullptr};
};"""

BUFFER_RULE5_1 = r"""// 1. Copy constructor
Buffer::Buffer(const Buffer& other) : size_{other.size_} {
  ptr_ = new float[size_];
  std::copy(other.ptr_, other.ptr_ + size_, ptr_);
}
// 2. Copy assignment
auto& Buffer::operator=(const Buffer& other) {
  delete [] ptr_;
  ptr_ = new float[other.size_];
  size_ = other.size_;
  std::copy(other.ptr_, other.ptr_ + size_, ptr_);
  return *this;
}
// 3. Destructor
Buffer::~Buffer() {
  delete [] ptr_; // OK, it is valid to delete a nullptr
  ptr_ = nullptr;
}"""

BUFFER_RULE5_2 = r"""// 4. Move constructor
Buffer::Buffer(Buffer&& other) noexcept
    : size_{other.size_}, ptr_{other.ptr_} {
  other.ptr_ = nullptr;
  other.size_ = 0;
}
// 5. Move assignment
auto& Buffer::operator=(Buffer&& other) noexcept {
  ptr_ = other.ptr_;
  size_ = other.size_;
  other.ptr_ = nullptr;
  other.size_ = 0;
  return *this;
}"""

RULE3_USE = r"""auto func() {
  // Construct
  auto b0 = Buffer({0.0f, 0.5f, 1.0f, 1.5f});
  // 1. Copy-construct
  auto b1 = b0;
  // 2. Copy-assignment as b0 is already initialized
  b0 = b1;
} // 3. End of scope, the destructors are automatically invoked"""

BUTTON_SET_TITLE = r"""class Button {
public:
  Button() {}
  auto set_title(const std::string& s) {
    title_ = s;
  }
  auto set_title(std::string&& s) {
    title_ = std::move(s);
  }
  std::string title_;
};

auto get_ok() {
  return std::string("OK");
}
auto button = Button{};"""

BUTTON_CASES = r"""// Case 1: copy-assigned, str is a named variable
auto str = std::string{"OK"};
button.set_title(str);              // copy-assigned

// Case 2: move-assigned, str is passed through std::move()
auto str = std::string{"OK"};
button.set_title(std::move(str));   // move-assigned

// Case 3: move-assigned, the string comes straight out of a function
button.set_title(get_ok());        // move-assigned

// Case 4: copy-assigned, str is tied to s (same as Case 1)
auto str = get_ok();
button.set_title(str);             // copy-assigned

// Case 5: copy-assigned, str is const and therefore cannot be mutated
const auto str = get_ok();
button.set_title(std::move(str));  // copy-assigned"""

BUTTON_DEFAULT = r"""class Button {
public:
  Button() {} // Same as before

  // Copy-constructor/copy-assignment
  Button(const Button&) = default;
  auto operator=(const Button&) -> Button& = default;

  // Move-constructor/move-assignment
  Button(Button&&) noexcept = default;
  auto operator=(Button&&) noexcept -> Button& = default;

  // Destructor
  ~Button() = default;
  // ...
};"""

BUTTON_IMPLICIT = r"""class Button {
public:
  Button() {} // Same as before

  // Nothing here, the compiler generates everything automatically!
  // ...
};"""

BUTTON_DTOR = r"""class Button {
public:
  Button() {}
  ~Button() {
    std::cout << "destructed\n";
  }
  // ...
};"""

POINT_EMPTY = r"""struct Point {
  int x_, y_;
  ~Point() {}     // Empty destructor, don't use!
};
auto copy(Point* src, Point* dst) {
  std::copy(src, src+64, dst);
}"""

ASM_LOOP = r"""xor eax, eax
.L2:
 mov rdx, QWORD PTR [rdi+rax]
 mov QWORD PTR [rsi+rax], rdx
 add rax, 8
 cmp rax, 512
 jne .L2
 rep ret"""

POINT_DEFAULT = r"""struct Point {
  int x_, y_;
  ~Point() = default; // OK: Use default or no constructor at all
};
auto copy(Point* src, Point* dst) {
  std::copy(src, src+64, dst);
}"""

ASM_MEMMOVE = r""" mov rax, rdi
 mov edx, 512
 mov rdi, rsi
 mov rsi, rax
 jmp memmove"""

MENU = r"""class Menu {
public:
  Menu(const std::initializer_list<std::string>& items)
      : items_{items} {}
  auto select(int i) {
    index_ = i;
  }
  auto selected_item() const {
     return index_ != -1 ? items_[index_] : "";
  }
  // ...
private:
  int index_{-1}; // Currently selected item
  std::vector<std::string> items_;
};"""

MENU_UB = r"""auto a = Menu{"New", "Open", "Close", "Save"};
a.select(2);
auto b = std::move(a);
auto selected = a.selected_item(); // crash"""

MENU_SWAP = r"""Menu(Menu&& other) noexcept {
  std::swap(items_, other.items_);
  std::swap(index_, other.index_);
}
auto& operator=(Menu&& other) noexcept {
  std::swap(items_, other.items_);
  std::swap(index_, other.index_);
  return *this;
}"""

REF_QUALIFIER = r"""struct Foo {
  auto func() && {}
};
auto a = Foo{};
a.func();            // Doesn't compile, 'a' is not an rvalue
std::move(a).func(); // Compiles
Foo{}.func();        // Compiles"""

RVO_BAD = r"""auto func() {
  auto x = X{};
  // ...
  return std::move(x);  // Don't, RVO is prevented
}"""

RVO_OK = r"""auto func() {
  auto x = X{};
  // ...
  return x;  // OK
}"""

LOWER_OVERLOADS = r"""// Argument s is a const reference
auto str_to_lower(const std::string& s) -> std::string {
  auto clone = s;
  for (auto& c: clone) c = std::tolower(c);
  return clone;
}
// Argument s is an rvalue reference
auto str_to_lower(std::string&& s) -> std::string {
  for (auto& c: s) c = std::tolower(c);
  return s;
}"""

LOWER_BYVALUE = r"""auto str_to_lower(std::string s) -> std::string {
  for (auto& c: s) c = std::tolower(c);
  return s;
}"""

LOWER_USE = r"""auto str = std::string{"ABC"};
str = str_to_lower(str);              // copy in, move back

auto str = std::string{"ABC"};
str = str_to_lower(std::move(str));   // move in, move back — no copy"""

SETDATA_BYVAL = r"""class Widget {
  std::vector<int> data_{};
  // ...
public:
  void set_data(std::vector<int> x) {
    data_ = std::move(x);
  }
};

auto v = std::vector<int>{1, 2, 3, 4};
widget.set_data(v);                  // Pass an lvalue → copy-constructs x"""

SETDATA_OPTIMAL = r"""// Optimized for lvalues:
void set_data(const std::vector<int>& x) {
    data_ = x;  // Reuse internal buffer in data_ if possible
}

// Optimized for rvalues:
void set_data(std::vector<int>&& x) noexcept {
    data_ = std::move(x);
}"""

CTOR_PARAMS = r"""class Widget {
  std::vector<int> data_;
public:
  Widget(std::vector<int> x)       // By value
      : data_{std::move(x)} {}     // Move-construct
  // ...
};"""

LOAD_RECORD = r"""auto load_record(std::uint32_t id) {
  assert(id != 0);           // Precondition
  auto record = read(id);    // Read from disk, may throw
  assert(record.is_valid()); // Postcondition
  return record;
}"""

ASSERT_DEF = r"""#ifdef NDEBUG
#define assert(condition) ((void)0)
#else
#define assert(condition) /* implementation defined */
#endif"""

WIDGET_INVARIANT = r"""class Number { /* ... */ };
class Widget {
public:
  Widget(const Number& x, const Number& y) : x_{x}, y_{y} {
    assert(is_valid());           // Check class invariant
  }
private:
  Number x_{};
  Number y_{};
  bool is_valid() const {         // Class invariant
   return x_ != y_;               // x_ and y_ must not be equal
  }
};"""

WIDGET_UPDATE = r"""void Widget::update(const Number& x, const Number& y) {
  assert(x != y && is_valid());   // Precondition
  x_ = x;
  y_ = y;
  assert(is_valid());             // Postcondition
}"""

FUNC_SWAP = r"""void func(std::string& str) {
  auto tmp = std::string{str};  // Copy
  tmp += f1();                  // Mutate copy, may throw
  tmp += f2();                  // Mutate copy, may throw
  std::swap(tmp, str);          // Swap, never throws
}"""

UPDATE_SWAP = r"""void Widget::update(const Number& x, const Number& y) {
    assert(x != y && is_valid());     // Precondition
    auto x_tmp = x;
    auto y_tmp = y;
    std::swap(x_tmp, x_);
    std::swap(y_tmp, y_);
    assert(is_valid());               // Postcondition
  }"""

SCOPED_LOCK = r"""auto func(std::mutex& m, bool x, bool y) {
  auto guard = std::scoped_lock{m}; // Lock mutex
  if (x) {
    // The guard automatically releases the mutex at early exit
    return;
  }
  if (y) {
    // The guard automatically releases if an exception is thrown
    throw std::exception{};
  }
  // The guard automatically releases the mutex at function exit
}"""

NOEXCEPT_ADD = r"""auto add(int a, int b) noexcept {
  return a + b;
}"""

LAMBDA_BASIC = r"""// Prerequisite
auto v = std::vector{1, 3, 2, 5, 4};

// Look for number three
auto three = 3;
auto num_threes = std::count(v.begin(), v.end(), three);
// num_threes is 1

// Look for numbers which is larger than three
auto is_above_3 = [](int v) { return v > 3; };
auto num_above_3 = std::count_if(v.begin(), v.end(), is_above_3);
// num_above_3 is 2

// The lambda does not need to be tied to a variable:
auto num_above_3b = std::count_if(v.begin(), v.end(), [](int i) {
  return i > 3;
});"""

CAPTURE_CLAUSE = r"""auto count_value_above(const std::vector<int>& v, int x) {
  auto is_above = [x](int i) { return i > x; };
  return std::count_if(v.begin(), v.end(), is_above);
}

// Declare x as a reference:
auto is_above = [&x](int i) { return i > x; };"""

CAPTURE_VALUE = r"""auto func() {
  auto vals = {1,2,3,4,5,6};
  auto x = 3;
  auto is_above = [x](int v) {
    return v > x;
  };
  x = 4;
  auto count_b = std::count_if(
    vals.begin(),
    vals.end(),
    is_above
  );
  // count_b equals 3
}"""

CAPTURE_REF = r"""auto func() {
  auto vals = {1,2,3,4,5,6};
  auto x = 3;
  auto is_above = [&x](int v) {
    return v > x;
  };
  x = 4;
  auto count_b = std::count_if(
    vals.begin(),
    vals.end(),
    is_above
  );
  // count_b equals 2
}"""

ISABOVE_LAMBDA_V = r"""auto x = 3;
auto is_above = [x](int y) {
  return y > x;
};
auto test = is_above(5);"""

ISABOVE_CLASS_V = r"""auto x = 3;
class IsAbove {
public:
  IsAbove(int x) : x{x} {}
  auto operator()(int y) const {
    return y > x;
  }
private:
  int x{}; // Value
};
auto is_above = IsAbove{x};
auto test = is_above(5);"""

ISABOVE_LAMBDA_R = r"""auto x = 3;
auto is_above = [&x](int y) {
  return y > x;
};
auto test = is_above(5);"""

ISABOVE_CLASS_R = r"""auto x = 3;
class IsAbove {
public:
  IsAbove(int& x) : x{x} {}
  auto operator()(int y) const {
    return y > x;
  }
private:
  int& x; // Reference
};
auto is_above = IsAbove{x};
auto test = is_above(5);"""

INIT_CAPTURE = r"""auto some_func = [numbers = std::list<int>{4,2}]() {
  for (auto i : numbers)
    std::cout << i;
};
some_func();  // Output: 42"""

INIT_CAPTURE_CLASS = r"""class SomeFunc {
public:
  SomeFunc() : numbers{4, 2} {}
  void operator()() const {
    for (auto i : numbers)
      std::cout << i;
  }
private:
  std::list<int> numbers;
};
auto some_func = SomeFunc{};
some_func(); // Output: 42"""

INIT_CAPTURE_REF_MOVE = r"""// Reference an existing variable:
auto x = 1;
auto some_func = [&y = x]() {
  // y is a reference to x
};

// Move a move-only type into the lambda:
auto x = std::make_unique<int>();
auto some_func = [x = std::move(x)]() {
  // Use x here..
};"""

COUNTER = r"""auto counter_func = [counter = 1]() mutable {
  std::cout << counter++;
};
counter_func(); // Output: 1
counter_func(); // Output: 2
counter_func(); // Output: 3"""

MUTATION_VALUE = r"""auto some_func() {
  auto v = 7;
  auto lambda = [v]() mutable {
    std::cout << v << " ";
    ++v;
  };
  assert(v == 7);
  lambda();
  lambda();
  assert(v == 7);
  std::cout << v;
}
// Output: 7 8 7"""

MUTATION_REF = r"""auto some_func() {
  auto v = 7;
  auto lambda = [&v]() {
    std::cout << v << " ";
    ++v;
  };
  assert(v == 7);
  lambda();
  lambda();
  assert(v == 9);
  std::cout << v;
}
// Output: 7 8 9"""

FOO_CAPTURE_ALL = r"""class Foo {
public:
  auto member_function() {
    auto a = 0;
    auto b = 1.0f;
    // Capture all variables by copy
    auto lambda_0 = [=]() { std::cout << a << b; };
    // Capture all variables by reference
    auto lambda_1 = [&]() { std::cout << a << b; };
    // Capture object by reference
    auto lambda_2 = [this]() { std::cout << m_; };
    // Capture object by copy
    auto lambda_3 = [*this]() { std::cout << m_; };
  }
private:
  int m_{};
};"""

CAPTURE_TABLE = r"""int a, b, c;
auto func = [=] { /*...*/ };    // Capture a, b, c by value.
auto func = [&] { /*...*/ };    // Capture a, b, c by reference.
auto func = [=, &c] { /*...*/ };// Capture a, b by value, c by reference.
auto func = [&, c] { /*...*/ };// Capture a, b by reference, c by value."""

C_CALLBACK = r"""extern void download_webpage(const char* url,
                             void (*callback)(int, const char*));

auto lambda = +[](int result, const char* str) {
  // Process result and str
};
download_webpage("http://www.packt.com", lambda);"""

LAMBDA_TYPES = r"""auto x = [] {};   // A lambda without captures
auto y = x;       // Assignable
decltype(y) z;    // Default-constructible
static_assert(std::is_same_v<decltype(x), decltype(y)>); // passes
static_assert(std::is_same_v<decltype(x), decltype(z)>); // passes"""

STD_FUNCTION_ASSIGN = r"""// Create an unassigned std::function object
auto func = std::function<void(int)>{};
// Assign a lambda without capture to the std::function object
func = [](int v) { std::cout << v; };
func(12); // Prints 12
// Assign a lambda with capture to the same std::function object
auto forty_two = 42;
func = [forty_two](int v) { std::cout << (v + forty_two); };
func(12); // Prints 54"""

BUTTON_CLASS = r"""class Button {
public:
  Button(std::function<void(void)> click) : handler_{click} {}
  auto on_click() const { handler_(); }
private:
  std::function<void(void)> handler_{};
};"""

CREATE_BUTTONS = r"""auto create_buttons () {
  auto beep = Button([counter = 0]() mutable {
    std::cout << "Beep:" << counter << "! ";
    ++counter;
  });
  auto bop = Button([] { std::cout << "Bop. "; });
  auto silent = Button([] {});
  return std::vector<Button>{beep, bop, silent};
}

const auto& buttons = create_buttons();
for (const auto& b: buttons) {
  b.on_click();
}
buttons.front().on_click(); // counter has been incremented
// Output: "Beep:0! Bop. Beep:1!"
"""

BENCH_LAMBDA = r"""auto use_lambda() {
  using T = decltype(lambda);
  auto fs = std::vector<T>(10'000'000, lambda);
  auto res = 1;
  // Start clock
  for (const auto& f: fs)
    res = f(res);
  // Stop clock here
  return res;
}"""

BENCH_SFUNC = r"""auto use_std_function() {
  using T = std::function<int(int)>;
  auto fs = std::vector<T>(10'000'000, T{lambda});
  auto res = 1;
  // Start clock
  for (const auto& f: fs)
    res = f(res);
  // Stop clock here
  return res;
}"""

GENERIC_LAMBDA = r"""auto v = 3; // int
auto lambda = [v](auto v0, auto v1) {
  return v + v0*v1;
};"""

GENERIC_CLASS = r"""class Lambda {
public:
  Lambda(int v) : v_{v} {}
  template <typename T0, typename T1>
  auto operator()(T0 v0, T1 v1) const {
    return v_ + v0*v1;
  }
private:
  int v_{};
};
auto v = 3;
auto lambda = Lambda{v};"""

TYPENAME_LAMBDA = r"""// Using auto
auto x = [](auto v) { return v + 1; };
// Using typename (C++20)
auto y = []<typename Val>(Val v) { return v + 1; };"""

# ------------------------------------------------------- demo presets (JS) ---
PRESETS2 = {
    "decltype": {
        "label": "decltype(auto) (p. 19)",
        "expect": "run",
        "note": "Book p. 19: plain auto strips the reference (returns an int copy), "
                "while decltype(auto) forwards the exact type int& — so d_wrapper() "
                "can modify the global through the reference it returns.",
        "code": r"""#include <iostream>

// Book, p.19 - forwarding the return type using decltype(auto)
int g = 42;

int& mref() { return g; }

auto          a_wrapper() { return mref(); }  // deduces int (a copy)
decltype(auto) d_wrapper() { return mref(); } // deduces int& (forwards!)

int main() {
  std::cout << "auto wrapper:          " << a_wrapper() << "\n"; // 42
  d_wrapper() = 7;            // modifies g through int&
  std::cout << "g after d_wrapper()=7: " << g << "\n";
  std::cout << "auto wrapper again:    " << a_wrapper() << "\n"; // 7
}""",
    },
    "rule5": {
        "label": "Rule of five (pp. 26–29)",
        "expect": "run",
        "note": "Book pp. 26–29: the Buffer class implements all five special "
                "functions. Watch the copy deep-copy and the move steal the "
                "resource, leaving the moved-from object valid (nullptr, size 0). "
                "Adapted with a size() accessor and a delete[] in move-assign "
                "(the book's listing assumes an empty target).",
        "code": r"""#include <initializer_list>
#include <algorithm>
#include <iostream>

// Book, pp.26-29 - the rule of five applied to Buffer
class Buffer {
public:
  Buffer(const std::initializer_list<float>& values)
      : size_{values.size()} {
    ptr_ = new float[values.size()];
    std::copy(values.begin(), values.end(), ptr_);
    std::cout << "ctor: " << size_ << " floats\n";
  }
  Buffer(const Buffer& other) : size_{other.size_} {
    ptr_ = new float[size_];
    std::copy(other.ptr_, other.ptr_ + size_, ptr_);
    std::cout << "copy-ctor: deep copy of " << size_ << " floats\n";
  }
  auto& operator=(const Buffer& other) {
    delete [] ptr_;
    ptr_ = new float[other.size_];
    size_ = other.size_;
    std::copy(other.ptr_, other.ptr_ + size_, ptr_);
    std::cout << "copy-assign\n";
    return *this;
  }
  Buffer(Buffer&& other) noexcept
      : size_{other.size_}, ptr_{other.ptr_} {
    other.ptr_ = nullptr;
    other.size_ = 0;
    std::cout << "move-ctor: resource stolen\n";
  }
  auto& operator=(Buffer&& other) noexcept {
    delete [] ptr_;                 // (free our own buffer first)
    ptr_ = other.ptr_;
    size_ = other.size_;
    other.ptr_ = nullptr;
    other.size_ = 0;
    std::cout << "move-assign: resource stolen\n";
    return *this;
  }
  ~Buffer() {
    delete [] ptr_;
    std::cout << "dtor: freed "
              << (ptr_ ? "buffer" : "already-empty") << "\n";
  }
  auto size() const { return size_; }
private:
  size_t size_{0};
  float* ptr_{nullptr};
};

int main() {
  auto a = Buffer({0.0f, 0.5f, 1.0f, 1.5f});
  auto b = a;              // 1. copy-construct
  auto c = std::move(a);   // move-construct: a is now empty
  std::cout << "a.size = " << a.size()
            << ", c.size = " << c.size() << "\n";
}""",
    },
    "menu": {
        "label": "Menu pitfall & swap-move (pp. 34–36)",
        "expect": "run",
        "note": "Book pp. 34–36: a default move would leave index_=2 in the "
                "moved-from Menu while items_ becomes empty → crash on "
                "selected_item(). Swapping all members in the move keeps the "
                "class invariant. Here the fixed version runs safely.",
        "code": r"""#include <vector>
#include <string>
#include <initializer_list>
#include <utility>
#include <iostream>

// Book, pp.34-36 - pitfall: moving mixed resources + swap-based fix
class Menu {
public:
  Menu(const std::initializer_list<std::string>& items)
      : items_{items} {}
  auto select(int i) { index_ = i; }
  auto selected_item() const {
    return index_ != -1 ? items_[index_] : "";
  }
  // Swap EVERYTHING when moving - keeps the class invariant
  Menu(Menu&& other) noexcept {
    std::swap(items_, other.items_);
    std::swap(index_, other.index_);
  }
  auto& operator=(Menu&& other) noexcept {
    std::swap(items_, other.items_);
    std::swap(index_, other.index_);
    return *this;
  }
private:
  int index_{-1};
  std::vector<std::string> items_;
};

int main() {
  auto a = Menu{"New", "Open", "Close", "Save"};
  a.select(2);
  auto b = std::move(a);
  std::cout << "b.selected_item() = " << b.selected_item() << "\n";
  std::cout << "a still valid:     '"
            << a.selected_item() << "' (empty after move)\n";
}""",
    },
    "assert": {
        "label": "Contract assert (p. 45)",
        "expect": "assert",
        "note": "Book p. 45: the precondition assert(id != 0) documents an "
                "assumption of the caller. Calling load_record(0) violates the "
                "contract — the assert fires and terminates the program. That is "
                "the intended behavior: programming errors are caught while "
                "testing, not handled with exceptions.",
        "code": r"""#include <cassert>
#include <cstdint>
#include <iostream>

// Book, p.45 - preconditions and postconditions with asserts
struct Record {
  std::uint32_t id{};
  bool valid{false};
  auto is_valid() const { return valid; }
};

auto read(std::uint32_t id) { return Record{id, true}; } // "disk read"

auto load_record(std::uint32_t id) {
  assert(id != 0);            // Precondition
  auto record = read(id);     // Read from disk, may throw
  assert(record.is_valid());  // Postcondition
  return record;
}

int main() {
  auto r = load_record(7);
  std::cout << "loaded record " << r.id << "\n";
  std::cout << "now violating the precondition with load_record(0)...\n";
  auto bad = load_record(0);  // BUG at the call site: assert fires
  (void)bad;
}""",
    },
    "capture": {
        "label": "Capture by value vs reference (p. 57)",
        "expect": "run",
        "note": "Book p. 57: identical-looking lambdas, different outputs. "
                "[v]() mutable mutates the lambda's own copy (7 8 7), while "
                "[&v] mutates the enclosing variable (7 8 9) — exactly the "
                "outputs printed in the chapter.",
        "code": r"""#include <cassert>
#include <iostream>

// Book, p.57 - mutable lambdas vs capture by reference
auto by_value() {
  auto v = 7;
  auto lambda = [v]() mutable {
    std::cout << v << " ";
    ++v;
  };
  assert(v == 7);
  lambda();
  lambda();
  assert(v == 7);
  std::cout << v;
}

auto by_reference() {
  auto v = 7;
  auto lambda = [&v]() {
    std::cout << v << " ";
    ++v;
  };
  assert(v == 7);
  lambda();
  lambda();
  assert(v == 9);
  std::cout << v;
}

int main() {
  std::cout << "capture by value:     "; by_value();
  std::cout << "\ncapture by reference:  "; by_reference();
  std::cout << "\n";
}""",
    },
    "buttons": {
        "label": "Button + std::function (p. 62)",
        "expect": "run",
        "note": "Book p. 62: stateful lambdas have unique types, but a single "
                "std::function<void(void)> type can wrap them all, so buttons "
                "can live in one container. Output matches the chapter: "
                "\"Beep:0! Bop. Beep:1!\".",
        "code": r"""#include <functional>
#include <vector>
#include <iostream>

// Book, p.62 - a simple Button class with std::function
class Button {
public:
  Button(std::function<void(void)> click) : handler_{click} {}
  auto on_click() const { handler_(); }
private:
  std::function<void(void)> handler_{};
};

auto create_buttons () {
  auto beep = Button([counter = 0]() mutable {
    std::cout << "Beep:" << counter << "! ";
    ++counter;
  });
  auto bop = Button([] { std::cout << "Bop. "; });
  auto silent = Button([] {});
  return std::vector<Button>{beep, bop, silent};
}

int main() {
  const auto& buttons = create_buttons();
  for (const auto& b: buttons) {
    b.on_click();
  }
  buttons.front().on_click(); // counter has been incremented
  std::cout << "\n";          // "Beep:0! Bop. Beep:1!"
}""",
    },
    "benchmark": {
        "label": "std::function vs lambda speed (p. 64)",
        "expect": "run",
        "note": "Book p. 64: 10 million calls of a tiny lambda — the direct "
                "lambda version runs in a few ms, the std::function version an "
                "order of magnitude slower (inlining prevented + indirect "
                "calls; the chapter measured ~2 ms vs ~36 ms on its machine). "
                "Uses unsigned arithmetic to avoid signed-overflow UB in the demo.",
        "code": r"""#include <functional>
#include <vector>
#include <chrono>
#include <iostream>

// Book, p.64 - benchmark: lambda vs std::function (10M calls)
auto lambda = [](unsigned v) { return v * 3; };

auto use_lambda() {
  using T = decltype(lambda);
  auto fs = std::vector<T>(10'000'000, lambda);
  auto res = 1u;
  // Start clock
  for (const auto& f: fs)
    res = f(res);
  // Stop clock here
  return res;
}

auto use_std_function() {
  using T = std::function<unsigned(unsigned)>;
  auto fs = std::vector<T>(10'000'000, T{lambda});
  auto res = 1u;
  // Start clock
  for (const auto& f: fs)
    res = f(res);
  // Stop clock here
  return res;
}

int main() {
  auto time = [](auto&& fn) {
    auto t0 = std::chrono::steady_clock::now();
    fn();
    auto t1 = std::chrono::steady_clock::now();
    return std::chrono::duration<double, std::milli>(t1 - t0).count();
  };
  auto ms1 = time(use_lambda);
  auto ms2 = time(use_std_function);
  std::cout << "use_lambda:       " << ms1 << " ms\n";
  std::cout << "use_std_function: " << ms2 << " ms\n";
  std::cout << "slowdown:         ~" << int(ms2 / ms1 + 0.5) << "x\n";
}""",
    },
}

# --------------------------------------------------------------- TOC chips ---
TOC2 = "\n      ".join([
    '<a href="#ch2-overview">2 · Overview</a>',
    '<a href="#ch2-auto">2 · auto &amp; decltype</a>',
    '<a href="#ch2-const-prop">2 · const propagation</a>',
    '<a href="#ch2-move">2 · Move semantics</a>',
    '<a href="#ch2-rule5">2 · Rule of five</a>',
    '<a href="#ch2-rvalues">2 · rvalues</a>',
    '<a href="#ch2-rule0">2 · Rule of zero</a>',
    '<a href="#ch2-pitfall">2 · Pitfalls &amp; pass-by-value</a>',
    '<a href="#ch2-contracts">2 · Contracts &amp; asserts</a>',
    '<a href="#ch2-exceptions">2 · Exceptions</a>',
    '<a href="#ch2-lambdas">2 · Lambdas</a>',
    '<a href="#ch2-stdfunction">2 · std::function</a>',
    '<a href="#ch2-takeaways">2 · Takeaways</a>',
    '<a href="#ch2-demo">2 · Live demo</a>',
])

# ------------------------------------------------------------ chapter body ---
CH2_BODY = r"""
<section id="ch2-overview">
  <h2>8 · Chapter 2 — Essential C++ Techniques (pp. 17–66)</h2>
  <p>
    The second chapter takes an in-depth look at fundamental C++ techniques that
    will be used <strong>throughout the book</strong>: move semantics, error
    handling and lambda expressions. Some of these concepts still confuse even
    experienced C++ programmers, so the chapter covers both
    <strong>use cases</strong> and <strong>how they work under the hood</strong>.
  </p>
  <p>In this chapter, the book covers:</p>
  <ul>
    <li><strong>Automatic type deduction</strong> and how to use the <code>auto</code> keyword when declaring functions and variables;</li>
    <li><strong>Move semantics</strong> and the <strong>rule of five</strong> and <strong>rule of zero</strong>;</li>
    <li><strong>Error handling and contracts</strong> — not modern C++, but both exceptions and contracts are highly debated areas within C++ today;</li>
    <li>Creating <strong>function objects using lambda expressions</strong>, one of the most important features from C++11.</li>
  </ul>
</section>

<section id="ch2-auto">
  <h2>9 · Automatic type deduction with <code>auto</code></h2>
  <p>
    Since the introduction of <code>auto</code> in C++11 there has been a lot of
    confusion about the different flavors — <code>const auto&amp;</code>,
    <code>auto&amp;</code>, <code>auto&amp;&amp;</code> and
    <code>decltype(auto)</code>. The chapter works through each of them.
  </p>

  <h3>Using auto in function signatures</h3>
  <p>
    Although some C++ programmers discourage it, using <code>auto</code> in
    signatures can increase readability when browsing header files:
  </p>
  __C2_FOO_DUO__
  <p>
    The syntax works with and without a trailing return type; the trailing form
    is necessary in some contexts — for example in virtual functions, or when a
    declaration lives in a header but the definition lives in a .cpp file:
  </p>
  __C2_SYNTAX_TABLE__

  <h3>Forwarding the return type using decltype(auto)</h3>
  <p>
    <code>decltype(auto)</code> is a rare but useful flavor whose most common
    job is <strong>forwarding the exact type from a function</strong>. Plain
    <code>auto</code> would deduce <code>int</code> for both wrappers below —
    silently dropping the reference:
  </p>
  __C2_DECLTYPE__
  <div class="callout">
    <b>Why it matters:</b> this is the scenario you meet in
    <strong>generic code</strong>, where the wrapped function's return type is a
    template parameter — you can't write <code>auto&amp;</code> if you don't
    know the type yourself.
  </div>

  <h3>Using auto for variables</h3>
  <p>
    The authors' stance: you should <em>(almost) always use auto</em> — it makes
    code safer and less cluttered. The recommended style is
    <strong>left-to-right initialization</strong>:
  </p>
  __C2_AUTO_VARS__
  <p>
    With <strong>guaranteed copy elision</strong> (C++17),
    <code>auto x = Foo{}</code> is identical to <code>Foo x{}</code> — no
    temporary is moved or copied, so the style costs nothing and even works for
    non-movable types such as <code>std::mutex</code>. A big advantage:
    <code>auto x;</code> doesn't compile, so a variable can
    <strong>never be left uninitialized</strong> — eliminating a common source
    of undefined behavior. What <code>auto</code> can't decide for you is
    <em>intent</em>: whether you want a reference or a copy, mutation or read-only.
  </p>
  <div class="callout warn">
    <b>Side note from the book:</b> overusing <code>auto</code> can make code
    harder to read (you can't see supported operations at a glance). C++20
    <em>concepts</em> address this by focusing on behavior — see Chapter 8,
    <em>Compile-Time Programming</em>.
  </div>

  <h3>Const, mutable and forwarding references</h3>
  <p>
    <strong><code>const auto&amp;</code></strong> can bind to anything, never
    allows mutation, and <strong>extends the lifetime of a temporary</strong> —
    it should be the <em>default choice for objects that are potentially
    expensive to copy</em>:
  </p>
  __C2_CONSTREF__
  <p>
    <strong><code>auto&amp;</code></strong> (a mutable reference) cannot bind to
    a temporary — use it only when you intend to change the object. You can get
    a const reference accidentally via <code>auto&amp;</code>, so the book
    recommends always writing <code>const auto&amp;</code> explicitly and
    reserving <code>auto&amp;</code> for genuinely mutable references:
  </p>
  __C2_AUTOREF__
  <p>
    <strong><code>auto&amp;&amp;</code></strong> is a <em>forwarding reference</em>
    (a.k.a. universal reference): it binds to anything (extending temporary
    lifetimes like <code>const auto&amp;</code>) but, unlike it, also allows
    mutation. Use it for variables you only <em>forward</em> to other code.
  </p>
  <div class="callout warn">
    <b>Important:</b> <code>auto&amp;&amp;</code> and <code>T&amp;&amp;</code>
    are only <em>forwarding</em> references inside a function template where
    <code>T</code> is that template's parameter. With an explicit type
    (<code>std::string&amp;&amp;</code>) you get an ordinary
    <strong>rvalue reference</strong> instead.
  </div>

  <h3>Practices for ease of use</h3>
  <p>The chapter's recommended rules, which make a code base easier to read, debug and reason about:</p>
  <span class="pill">const auto — fundamentals &amp; small types (int, float, pair, complex)</span>
  <span class="pill">const auto&amp; — big, expensive-to-copy types</span>
  <span class="pill">auto / auto&amp; — only for explicit copies / real mutation</span>
  <span class="pill">auto&amp;&amp; — forwarding code only</span>
</section>

<section id="ch2-const-prop">
  <h2>10 · Const propagation for pointers</h2>
  <p>
    <code>const</code> lets the compiler check const-correctness — but there is
    a classic loophole: a <code>const</code> member function may still mutate
    what a <em>member pointer points at</em>, because the pointer itself is not
    modified:
  </p>
  __C2_PTR_LOOPHOLE__
  <p>
    The readable fix is
    <code>std::experimental::propagate_const</code> (in the standard library
    extensions, available in recent Clang and GCC): wrapping the pointer in it
    makes all three mutations <strong>fail to compile, as expected</strong>:
  </p>
  __C2_PROPAGATE__
  <div class="callout">
    <b>Key idea:</b> the importance of proper <code>const</code> use in large
    code bases cannot be overstated — and <code>propagate_const</code> makes
    const-correctness even more effective. (It applies to pointers and
    pointer-like classes such as <code>shared_ptr</code>/<code>unique_ptr</code>,
    but not <code>std::function</code>.)
  </div>
</section>

<section id="ch2-move">
  <h2>11 · Move semantics explained</h2>
  <p>
    Move semantics (C++11) is, in the authors' experience, hard to grasp even
    for experienced programmers. <strong>Why does C++ need it?</strong> Because
    C++ is a value-based language (Chapter 1). Without moves, value semantics
    would lose many of its advantages and programmers would have to pick a
    losing trade-off:
  </p>
  <ul>
    <li>Redundant <strong>deep-cloning</strong> operations with high performance costs;</li>
    <li><strong>Pointers everywhere</strong> like Java — losing the robustness of value semantics;</li>
    <li>Error-prone <strong>swapping</strong> operations at the cost of readability.</li>
  </ul>

  <h3>Copy-construction, swap, and move</h3>
  <p>
    <strong>Copy-construction</strong> of a resource-owning object allocates a
    new resource and copies the source's data so the two objects are completely
    separated:
  </p>
  __C2_WCOPY__
  <figure class="fig">
    <img src="__C2_FIG1__" alt="Two objects each with their own allocated resource after a copy">
    <figcaption>Figure 2.1: Copying an object with resources (chapter, p. 25)</figcaption>
  </figure>
  <p>
    Allocation and copying are slow — and often the source object isn't needed
    anymore. Before C++11, <strong>swapping</strong> was the common trick to
    transfer data without allocating and copying:
  </p>
  __C2_WSWAP__
  <figure class="fig">
    <img src="__C2_FIG2__" alt="Two objects exchanging their resources">
    <figcaption>Figure 2.2: Swapping resources between two objects (chapter, p. 25)</figcaption>
  </figure>
  <p>
    With <strong>move</strong>, the destination steals the resource straight
    from the source and the source is reset — similar to swapping, except the
    moved-from object doesn't have to receive anything back:
  </p>
  __C2_WMOVE__
  <figure class="fig">
    <img src="__C2_FIG3__" alt="Resource pointer transferred to the destination, source emptied">
    <figcaption>Figure 2.3: Moving resources from one object to another (chapter, p. 26)</figcaption>
  </figure>
  <div class="callout">
    <b>Two conditions:</b> the resetting of the source is <em>your</em> job —
    implement it in the move constructor so the object stays in a valid state.
    And moving only makes sense if the object <strong>owns a resource</strong>
    (usually heap memory); if all data lives inside the object, copying it
    <em>is</em> the most efficient move.
  </div>
</section>

<section id="ch2-rule5">
  <h2>12 · Resource acquisition and the rule of five</h2>
  <p>
    A class should <strong>completely handle its resources</strong>: whenever it
    is copied, moved, copy-assigned, move-assigned or destructed, its resources
    must be handled accordingly. These five functions are the
    <strong>rule of five</strong>. The book's example class,
    <code>Buffer</code>, owns an array of floats behind a raw pointer:
  </p>
  __C2_BUFFER_CTOR__
  <p>
    (Memory is the most common resource, but a resource can also be a mutex, a
    graphics-card texture handle, a thread handle, and so on.) The first three
    functions — the old <strong>rule of three</strong>:
  </p>
  __C2_BUFFER_RULE5_1__
  <p>Typical invocation sites of the rule-of-three functions:</p>
  __C2_RULE3_USE__
  <p>
    But two problems remain: <strong>resources that cannot be copied</strong>
    (a <code>std::thread</code>, a network connection…) and
    <strong>unnecessary copies</strong> (returning a <code>Buffer</code> from a
    function would copy the whole array). The solution is move semantics: the
    move versions accept <code>Buffer&amp;&amp;</code> — an <em>rvalue</em> —
    instead of <code>const Buffer&amp;</code>:
  </p>
  __C2_BUFFER_RULE5_2__
  <div class="callout warn">
    <b>Don't forget <code>noexcept</code>!</b> Move constructors and move
    assignments that can't throw should be marked <code>noexcept</code> —
    otherwise standard-library containers and algorithms may refuse to use them
    and fall back to copying under certain conditions. Because they don't
    allocate, they're the perfect candidates.
  </div>
  <p>
    Once these exist, the compiler automatically uses the no-throw move when it
    detects what looks like a copy of a value that isn't used anymore — the
    interface stays as clear as copying, but under the hood a simple move
    happens. No esoteric pointers or out-parameters needed.
  </p>
</section>

<section id="ch2-rvalues">
  <h2>13 · Named variables and rvalues</h2>
  <p>
    <strong>When is the compiler allowed to move?</strong> When the object is an
    <strong>rvalue</strong> — an object not tied to a named variable, because
    it's either <em>coming straight out of a function</em> or we
    <em>made it an rvalue with <code>std::move()</code></em>:
  </p>
  <div class="code"><div class="code-bar">C++</div><pre><code>// The object returned by make_buffer is not tied to a variable
x = make_buffer();  // move-assigned
// The variable "x" is passed into std::move()
y = std::move(x);   // move-assigned</code></pre></div>
  <p>
    (The book uses <em>lvalue</em> and <em>named variable</em>
    interchangeably.) The chapter then walks through five concrete cases with
    a <code>Button</code> class that has both a copy- and a move-overload of
    <code>set_title()</code>:
  </p>
  __C2_BUTTON_SET__
  __C2_BUTTON_CASES__
  <div class="callout">
    <b>The rule of thumb from the book:</b> if the object has a variable name,
    it is <strong>copied</strong>; otherwise it is <strong>moved</strong>. And
    if you use <code>std::move()</code> on a named object, that object must
    not be declared <code>const</code> (Case 5 copies anyway).
  </div>
</section>

<section id="ch2-rule0">
  <h2>14 · Default move semantics and the rule of zero</h2>
  <p>
    The compiler can generate the move functions just like the copy ones — force
    them with <code>= default</code> (or don't declare anything at all):
  </p>
  __C2_BUTTON_DEFAULT__
  <p>
    If no custom copy/move-constructor or destructor is declared, the move
    functions are <em>implicitly</em> declared — so the plain
    <code>Button</code> already handles everything:
  </p>
  __C2_BUTTON_IMPLICIT__
  <p>
    It's easy to forget that <strong>declaring just one of the five functions
    prevents the compiler from generating the others</strong>. This version has
    a custom destructor — as a result no move operators are generated and the
    class will always be copied:
  </p>
  __C2_BUTTON_DTOR__

  <h3>Rule of zero in a real code base</h3>
  <p>
    In practice you should have to write very few special member functions
    yourself. Writing classes that need <em>none</em> of them is the
    <strong>rule of zero</strong>: if a class in your application code needs
    them written explicitly, that code probably belongs in the
    <strong>library part</strong> of your code base (later chapters will use
    <code>std::optional</code> for optional members).
  </p>

  <h4>A note on empty destructors</h4>
  <p>
    An empty destructor can <em>prevent optimizations</em>. Copying an array of
    a trivial class with an empty destructor yields the same non-optimized
    assembly as a handcrafted loop:
  </p>
  __C2_POINT_EMPTY__
  __C2_ASM_LOOP__
  <p>
    Remove (or <code>= default</code>) the destructor, and the compiler
    optimizes <code>std::copy()</code> into <code>memmove()</code>:
  </p>
  __C2_POINT_DEFAULT__
  __C2_ASM_MEMMOVE__
  <p>
    (Assembler generated with GCC 7.1 in Compiler Explorer,
    <code>https://godbolt.org/</code>.) <strong>Summary: prefer default or no
    destructor over an empty one</strong> to squeeze out that extra performance.
  </p>
</section>

<section id="ch2-pitfall">
  <h2>15 · Pitfalls, ref-qualifiers and pass-by-value</h2>

  <h3>A common pitfall — moving non-resources</h3>
  <p>
    Default move-assignments <em>move</em> compound types but <em>copy</em>
    fundamental types (<code>int</code>, <code>float</code>,
    <code>bool</code>). A class mixing both ends up with a move that is really
    a half-move — and can break its own invariant:
  </p>
  __C2_MENU__
  <p>This usage causes undefined behavior — a crash:</p>
  __C2_MENU_UB__
  <p>
    Why? <code>items_</code> is moved (now empty) while <code>index_</code> is
    copied (still 2), so <code>selected_item()</code> indexes an empty vector.
    The fix: implement the move by <strong>swapping all members</strong> —
    safe, and still <code>noexcept</code>:
  </p>
  __C2_MENU_SWAP__
  <div class="callout">
    <b>Look-ahead:</b> in Chapter 8 (<em>Compile-Time Programming</em>) you'll
    see how C++ reflection can automate generating swap-based move
    constructors/assignments.
  </div>

  <h3>Applying the &amp;&amp; modifier to member functions</h3>
  <p>
    Just like <code>const</code>, <code>&amp;&amp;</code> on a member function
    restricts overload resolution to <strong>rvalue objects</strong>:
  </p>
  __C2_REFQUAL__

  <h3>Don't move when copies are elided anyway</h3>
  <p>
    Returning a new object with <code>return std::move(x);</code> <em>prevents
    return value optimization (RVO)</em> — the compiler would have elided the
    copy completely, which beats moving:
  </p>
  __C2_RVO__

  <h3>Pass by value when applicable</h3>
  <p>
    To use moves where possible and copies otherwise, you don't need two
    overloads of a function like <code>str_to_lower()</code> — one
    pass-by-value function covers both cases:
  </p>
  __C2_LOWER_OVERLOADS__
  __C2_LOWER_BYVALUE__
  <p>
    With an lvalue the argument is copy-constructed into the parameter and
    move-assigned back; with an rvalue it's moved both ways —
    <strong>no copy at all</strong>:
  </p>
  __C2_LOWER_USE__
  <h4>When pass-by-value is a pessimization</h4>
  <p>
    For a setter that <em>keeps</em> a copy of its argument, pass-by-value can
    force an extra heap allocation: with an lvalue argument, the parameter is
    copy-constructed (allocating a fresh vector buffer) and then moved into
    <code>data_</code>:
  </p>
  __C2_SETDATA_BYVAL__
  <p>
    A <code>const&amp;</code> version instead lets the assignment
    <strong>reuse <code>data_</code>'s internal buffer</strong> when it's big
    enough. If you need to optimize both cases, provide two overloads:
  </p>
  __C2_SETDATA_OPTIMAL__
  <h4>Moving constructor parameters</h4>
  <p>
    When <em>initializing members in a constructor</em>, pass-by-value-then-move
    is always safe — a brand-new object has no pre-allocated buffers to reuse:
  </p>
  __C2_CTOR_PARAMS__
</section>

<section id="ch2-contracts">
  <h2>16 · Designing interfaces with error handling</h2>
  <p>
    Error handling is an often-overlooked part of every interface. The first
    fundamental step — regardless of language — is to distinguish
    <strong>programming errors (bugs)</strong> from <strong>runtime errors</strong>,
    which split further into <em>recoverable</em> and <em>unrecoverable</em>
    runtime errors (a stack overflow is unrecoverable: the program typically
    terminates immediately, so there is nothing to signal). An edge case: running
    out of memory is usually unrecoverable, yet the standard library
    <em>tries</em> to throw <code>std::bad_alloc</code>.
  </p>
  <p>
    Deciding which category an error belongs to is done with
    <strong>Design by Contract</strong> — C++ has no language support for
    contracts yet, but the terminology is essential for discussing and
    documenting interfaces:
  </p>
  <ul>
    <li><strong>Precondition</strong> — the caller's responsibilities. E.g. the
        precondition of <code>pop_back()</code> on a <code>std::vector</code>
        is that the vector is not empty;</li>
    <li><strong>Postcondition</strong> — the function's responsibilities on
        returning. E.g. <code>std::list::sort()</code> leaves the elements
        sorted ascending;</li>
    <li><strong>Invariant</strong> — a condition that always holds. A class
        invariant defines the <em>valid states of an object</em>; e.g. for
        <code>std::vector</code>: <code>size() &lt;= capacity()</code>.</li>
  </ul>

  <h3>Class invariants</h3>
  <p>
    An object may be temporarily invalid <em>while</em> a member function runs —
    the invariant must hold whenever control passes to code that can
    <strong>observe</strong> the object: on return, on throw, when invoking a
    callback, or when passing a reference to <code>this</code> somewhere. The
    invariant is an implicit part of every member function's pre- and
    postcondition (constructors and destructors excepted — check points marked
    in the book's skeleton):
  </p>
  <div class="code"><div class="code-bar">C++</div><pre><code>struct Widget {
  Widget() {
    // Initialize object…
    // Check class invariant
  }
  ~Widget() {
    // Check class invariant
    // Destroy object…
   }
   auto some_func() {
     // Check precondition (including class invariant)
     // Do the actual work…
     // Check postcondition (including class invariant)
   }
};</code></pre></div>
  <p>
    What about <strong>moved-from objects</strong>? Their empty/reset state is
    valid — part of the invariant — but it <em>weakens</em> the invariant and
    restricts which member functions may be called (you can't call
    <code>push_back()</code> on a moved-from vector, but you can
    <code>clear()</code>). The book's recommendation:
    <strong>reset moved-from objects to their default-constructed state</strong>
    (except in rare cases where resetting costs too much) — then calling member
    functions on them is fine and the class is safer.
  </p>
  <div class="callout">
    <b>Design insight:</b> writing meaningful invariants forces you to write
    classes with <strong>high cohesion and few possible states</strong>. If you
    struggle to define the invariant, your class has too many responsibilities —
    defining invariants usually means you end up with well-designed classes.
    (Same effect as the pain of writing unit tests for your own API.)
  </div>

  <h3>Maintaining contracts</h3>
  <p>Options for communicating and checking contracts:</p>
  <ul>
    <li>A library such as <strong>Boost.Contract</strong>;</li>
    <li><strong>Document</strong> them — but they're unchecked at runtime and docs rot;</li>
    <li><strong><code>static_assert()</code> and <code>assert()</code></strong> from <code>&lt;cassert&gt;</code> — portable, standard C++;</li>
    <li>Custom macros with better control over failed-contract behavior.</li>
  </ul>
  <p>
    This book uses <strong>asserts</strong> — primitive but effective, with an
    enormous impact on code quality. <code>static_assert()</code> is checked at
    <em>compile time</em>; <code>assert()</code> is a <em>runtime</em> check,
    typically active in debug/test builds and completely compiled out in release:
  </p>
  __C2_ASSERT_DEF__
  <p>
    Defining <code>NDEBUG</code> removes all asserts and their checking code —
    the release program then spends no time on error states caused by bugs.
  </p>
</section>

<section id="ch2-exceptions">
  <h2>17 · Errors: bugs, runtime errors and exceptions</h2>

  <h3>Programming error or runtime error?</h3>
  <p>
    A failed precondition is always a <strong>programming error</strong>:
    <code>pop_back()</code> on an empty vector means there is at least one bug
    in the source code. A disk-read failure while loading a record, however, is
    a <strong>runtime error</strong> — no bug, but the postcondition cannot be
    fulfilled:
  </p>
  __C2_LOAD_RECORD__
  <p>
    <strong>Programming errors:</strong> don't write code that signals and
    handles your own bugs — use asserts to make the developer aware. Only use
    exceptions or error codes for <em>recoverable runtime errors</em>. Asserts
    narrow the problem space: they document your assumptions, so you only have
    to handle the cases where they hold — and a failed assert is always a
    serious bug with three possibilities (assert wrong / code wrong / both —
    the book argues getting the asserts right is usually easier than getting
    the surrounding code right). Runtime asserts need testing to be exercised;
    new code with many asserts usually breaks when first tested — that means
    the asserts are <em>catching errors that would have reached production</em>.
  </p>
  <p>
    <strong>Performance impact:</strong> many asserts may slow down your
    <em>test</em> builds (easy to find in a profiler — Chapter 3), but asserts
    are never meant for the final optimized program: the release build ignores
    programming errors entirely and only checks runtime errors that need
    recovery. Summary from the book: <em>a programming error should preferably
    log something meaningful and terminate</em> — dramatically reducing the
    places where exceptions must be handled.
  </p>

  <h3>Recoverable runtime errors</h3>
  <p>
    If a function cannot uphold its postcondition, the error must travel from
    where it occurred to where the valid state can be recovered. Two sides of
    the coin:
  </p>
  <ul>
    <li><strong>Signaling:</strong> C++ exceptions, error codes,
        <code>std::optional</code>/<code>std::pair</code>,
        <code>boost::outcome</code> or <code>std::experimental::expected</code>;</li>
    <li><strong>Preserving the valid state</strong> without leaking resources —
        made possible in C++ by <em>deterministic destructors and automatic
        storage duration</em>.</li>
  </ul>

  <h3>Exceptions</h3>
  <p>
    Exceptions are C++'s standard mechanism — the language was designed for
    them (constructors that fail can <em>only</em> signal via exceptions). A
    function guaranteed not to throw can be marked <code>noexcept</code>; the
    compiler does <strong>not</strong> verify this — it's up to the author. If
    something does throw out of a <code>noexcept</code> function,
    <code>std::terminate()</code> is called instead of unwinding:
  </p>
  __C2_NOEXCEPT__

  <h3>Preserving the valid state — copy-and-swap</h3>
  <p>
    <strong>Strong exception safety</strong> is like a transaction: commit all
    changes or roll back completely. Naively appending two possibly-throwing
    results leaves the string half-updated if the second throws. The
    <strong>copy-and-swap</strong> idiom performs all throwing operations on
    temporary copies, then commits with a non-throwing <code>swap()</code>:
  </p>
  __C2_FUNC_SWAP__
  <p>
    The same pattern protects class invariants in member functions —
    <code>Widget</code> requires <code>x_ != y_</code> (checked in the
    constructor and after every update):
  </p>
  __C2_WIDGET_INVARIANT__
  __C2_WIDGET_UPDATE__
  <p>
    If assigning <code>x_</code> succeeds but <code>y_</code> throws, the
    invariant is broken. Fix: local copies first, non-throwing swaps to commit:
  </p>
  __C2_UPDATE_SWAP__

  <h3>Resource acquisition</h3>
  <p>
    Because destruction is predictable, resources are released exactly when and
    in the order we expect — <code>std::scoped_lock</code> unlocks the mutex on
    <em>every</em> exit path (early return, exception, normal fall-through):
  </p>
  __C2_SCOPED_LOCK__
  <p>
    Ownership, lifetime and resource acquisition are fundamental — Chapter 7
    (<em>Memory Management</em>) covers them deeply.
  </p>

  <h3>Performance of exceptions</h3>
  <p>Two legitimate reasons people abandon exceptions:</p>
  <ul>
    <li><strong>Binary size increases</strong> even when nothing throws —
        it doesn't follow the zero-overhead principle (you pay for what you
        don't use);</li>
    <li><strong>Throwing/catching is relatively expensive and non-deterministic</strong>
        — unsuitable for <em>hard real-time</em> contexts (consider a
        <code>std::pair</code> of value + error code there instead).</li>
  </ul>
  <p>
    On the other hand, exceptions are <strong>outstanding on the success
    path</strong> — unlike error codes, which force <code>if-else</code> checks
    even when nothing goes wrong. Exceptions should happen rarely; you can also
    arrange to do throwing computations before/after performance-critical code.
    And a fair comparison must be against a mechanism with the same
    functionality — <strong>don't abandon exceptions for performance reasons
    before you've measured</strong> (next chapter shows how).
  </p>
</section>

<section id="ch2-lambdas">
  <h2>18 · Function objects and lambda expressions</h2>
  <p>
    Lambdas (C++11, enhanced every version since) are one of the most useful
    features of modern C++: a <strong>convenient way of constructing a function
    object</strong>. Without them you'd write a class with
    <code>operator()</code> overloaded — everything is possible without lambdas,
    just far less convenient.
  </p>

  <h3>The basic syntax</h3>
  <p>
    Lambdas let you pass functions to other functions as easily as variables:
  </p>
  __C2_LAMBDA_BASIC__
  <p>
    The lambdas so far are <em>stateless</em> — they capture nothing. To use
    external variables, put them in the <strong>capture clause</strong>
    (<code>[]</code>):
  </p>
  __C2_CAPTURE__

  <h3>Capture by reference versus capture by value</h3>
  <p>Spot the difference — same lambda body, different capture:</p>
  __C2_CAPTURE_DUO__
  <p>
    By value, the copy inside the lambda is unaffected by the later mutation
    (<code>count_b</code> = 3); by reference, the lambda sees the mutation
    (<code>count_b</code> = 2). Capturing by reference is convenient but you
    must be <em>very cautious about lifetimes</em> — the lambda might run after
    the referenced objects are gone. <strong>It's therefore safer to capture by
    value.</strong>
  </p>

  <h3>Similarities between a lambda and a class</h3>
  <p>
    A function object is an instance of a class with <code>operator()</code>.
    A lambda corresponds to a class where: <em>only one member function</em>
    exists, and <em>the capture clause is the member variables plus constructor</em>:
  </p>
  __C2_ISABOVE_V__
  __C2_ISABOVE_R__

  <h3>Initializing variables in capture</h3>
  <p>
    Captures initialize the corresponding member variables — so you can create
    new variables visible only inside the lambda (there's a hidden
    <code>auto</code> in front of the name):
  </p>
  __C2_INITCAP__
  __C2_INITCAP_CLASS__
  <p>
    Use <code>&amp;name = expr</code> for a reference capture, and
    <code>name = std::move(x)</code> to move objects in — necessary for
    move-only types such as <code>std::unique_ptr</code>:
  </p>
  __C2_INITCAP_REFM__

  <h3>Mutating lambda member variables</h3>
  <p>
    The call operator is <code>const</code> by default, so mutating captured
    copies requires <code>mutable</code>:
  </p>
  __C2_COUNTER__
  <p>
    Capturing by reference needs no <code>mutable</code> — the lambda doesn't
    mutate anything <em>in itself</em>; the mutation applies to the referenced
    value, so <code>operator()</code> stays const:
  </p>
  __C2_MUTATION_DUO__

  <h3>Capture all</h3>
  <p>
    <code>[=]</code> captures everything used by value, <code>[&amp;]</code> by
    reference; inside member functions, <code>[this]</code> captures the object
    by reference and <code>[*this]</code> by copy. Only variables
    <em>actually used</em> inside the lambda are captured:
  </p>
  __C2_FOO_CAPTURE_ALL__
  __C2_CAPTURE_TABLE__
  <div class="callout">
    <b>Recommendation:</b> although <code>[=]</code>/<code>[&amp;]</code> are
    convenient, <strong>capture variables one by one</strong> — it clarifies
    exactly which variables the lambda uses and improves readability.
  </div>

  <h3>Assigning C function pointers to lambdas</h3>
  <p>
    Captureless lambdas convert implicitly to function pointers — handy for C
    APIs with callbacks. Put a <code>+</code> in front to force the conversion;
    the lambda must have <strong>no captures at all</strong>:
  </p>
  __C2_C_CALLBACK__

  <h3>Lambda types</h3>
  <p>
    Since C++20, captureless lambdas are default-constructible and assignable:
  </p>
  __C2_LAMBDA_TYPES__
  <p>
    Lambdas <em>with</em> captures each have their own <strong>unique
    type</strong> — even two clones can't be assigned to each other. That's the
    problem <code>std::function</code> solves next.
  </p>
</section>

<section id="ch2-stdfunction">
  <h2>19 · Lambdas and std::function</h2>
  <p>
    <code>std::function&lt;R(Args...)&gt;</code> type-erases any callable with
    a matching signature — stateful lambdas included — and can be reassigned at
    runtime. What's captured doesn't affect the signature, so all of these fit
    the same variable:
  </p>
  __C2_SFUNC_ASSIGN__
  <h3>Implementing a simple Button class with std::function</h3>
  __C2_BUTTON_CLASS__
  <p>
    Buttons with wildly different stateful-lambda handlers can now live in one
    container:
  </p>
  __C2_CREATE_BUTTONS__
  <div class="callout warn">
    <b>Const-correctness side note from the book:</b> <code>on_click()</code>
    is <code>const</code>, yet the beep handler increments its counter — just
    like a const member function may mutate what a member <em>pointer</em>
    points at (see const propagation earlier in this chapter).
  </div>

  <h3>Performance considerations of std::function</h3>
  <ol>
    <li><strong>Prevented inline optimizations</strong> — the compiler can
        normally inline lambda calls and eliminate call overhead; the flexible
        design of <code>std::function</code> makes that nearly impossible;</li>
    <li><strong>Dynamically allocated captures</strong> — captured variables are
        usually heap-allocated (some implementations use a small-object
        threshold), costing an allocation and potentially more cache misses
        (Chapter 4);</li>
    <li><strong>Additional run-time computation</strong> — each call goes
        through a bit more code.</li>
  </ol>
  <p>The chapter's benchmark — 10 million calls of a tiny lambda:</p>
  __C2_BENCH__
  <p>
    Result on the author's machine (Clang, -O3): <strong>~2 ms for the direct
    lambda versus ~36 ms for <code>std::function</code></strong> — nearly 20×.
    Use <code>std::function</code> when you need type erasure, not in
    tight loops.
  </p>
</section>

<section id="ch2-generic">
  <h2>20 · Generic lambdas</h2>
  <p>
    A <strong>generic lambda</strong> accepts <code>auto</code> parameters, so
    it can be invoked with any type — its <code>operator()</code> is really a
    member function template. Only the <em>parameters</em> are templates; the
    captured value keeps its declared type:
  </p>
  __C2_GENERIC__
  <p>
    The compiler instantiates the body only when the lambda is invoked —
    <code>lambda(1, 2)</code> and <code>lambda(1.0f, 2.0f)</code> generate
    int- and float-specialized calls, handled just like regular lambdas. New in
    C++20: you can name the parameter types with <code>typename</code>
    (letting you refer to the type inside the body):
  </p>
  __C2_TYPENAME__
</section>

<section id="ch2-takeaways">
  <h2>21 · Chapter 2 — key takeaways</h2>
  <ol>
    <li><strong><code>auto</code> discipline:</strong> <code>const auto</code>
        for fundamentals/small types, <code>const auto&amp;</code> for expensive
        ones, <code>auto&amp;</code> only for real mutation,
        <code>auto&amp;&amp;</code> only for forwarding;
        <code>decltype(auto)</code> forwards the <em>exact</em> return type;</li>
    <li><strong>Move exists because C++ is value-based</strong> — it avoids deep
        clones, pointer soup and swap gymnastics; a move must leave the source
        in a <em>valid</em> (ideally default) state;</li>
    <li><strong>Rule of five</strong> (resource-owning classes: copy/move ctor,
        copy/move assign, dtor — mark moves <code>noexcept</code>) versus
        <strong>rule of zero</strong> (application classes should need none —
        push them into library code); never write empty destructors — they block
        <code>memmove</code> optimizations;</li>
    <li><strong>Named → copy, unnamed/std::move → move</strong>; don't
        <code>std::move</code> on returns (kills RVO); pass-by-value is great
        for constructors and sinks, a pessimization for setters that could reuse
        buffers — use two overloads there;</li>
    <li><strong>Design by Contract:</strong> preconditions (caller),
        postconditions (callee), invariants (always). Bugs →
        <code>assert</code> and terminate; recoverable runtime errors →
        exceptions/error codes; keep release builds free of bug checks;</li>
    <li><strong>Strong exception safety = copy-and-swap</strong>: throw on
        temporaries, commit with non-throwing swaps; RAII
        (<code>scoped_lock</code>) preserves state on every exit path;</li>
    <li><strong>Exceptions are fast on the success path</strong> but add binary
        size and non-deterministic throw cost — avoid them in hard real-time
        code, and measure before abandoning them;</li>
    <li><strong>Lambdas are anonymous function-object classes</strong>:
        captures are members; <code>mutable</code> allows mutating copies;
        prefer explicit per-variable captures; <code>std::function</code> erases
        types at a performance cost (~20× in the chapter's benchmark) — reserve
        it for when you truly need type erasure.</li>
  </ol>
</section>

<section id="ch2-demo">
  <h2>22 · Live demo — run Chapter 2's code</h2>
  <p>
    Same sandbox, same compiler as the chapter 1 playground above: press
    <strong>Run</strong> and the code is compiled with
    <code>g++ -std=c++20 -O1</code> and executed — real output below. Every
    preset is a runnable adaptation of a listing from this chapter.
  </p>
  <div class="demo-box" data-demo="ch2">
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
    "__C2_FOO_DUO__": lambda: H.duo("Traditional explicit types", FOO_TRAD,
                                    "New syntax with auto", FOO_AUTO),
    "__C2_SYNTAX_TABLE__": lambda: H.block("Syntactic variants", SYNTAX_TABLE),
    "__C2_DECLTYPE__": lambda: H.block("C++", DECLTYPE),
    "__C2_AUTO_VARS__": lambda: H.block("C++", AUTO_VARS),
    "__C2_CONSTREF__": lambda: H.block("C++", CONSTREF),
    "__C2_AUTOREF__": lambda: H.block("C++", AUTOREF),
    "__C2_PTR_LOOPHOLE__": lambda: H.block("C++ — compiles, but mutates through a const member function!", PTR_LOOPHOLE),
    "__C2_PROPAGATE__": lambda: H.block("C++", PROPAGATE),
    "__C2_WCOPY__": lambda: H.block("C++", WIDGET_COPY),
    "__C2_WSWAP__": lambda: H.block("C++", WIDGET_SWAP),
    "__C2_WMOVE__": lambda: H.block("C++", WIDGET_MOVE),
    "__C2_BUFFER_CTOR__": lambda: H.block("C++", BUFFER_CTOR),
    "__C2_BUFFER_RULE5_1__": lambda: H.block("C++ — rule of three", BUFFER_RULE5_1),
    "__C2_BUFFER_RULE5_2__": lambda: H.block("C++ — the two move functions", BUFFER_RULE5_2),
    "__C2_RULE3_USE__": lambda: H.block("C++", RULE3_USE),
    "__C2_BUTTON_SET__": lambda: H.block("C++", BUTTON_SET_TITLE),
    "__C2_BUTTON_CASES__": lambda: H.block("C++ — copy vs move, five cases", BUTTON_CASES),
    "__C2_BUTTON_DEFAULT__": lambda: H.block("C++", BUTTON_DEFAULT),
    "__C2_BUTTON_IMPLICIT__": lambda: H.block("C++", BUTTON_IMPLICIT),
    "__C2_BUTTON_DTOR__": lambda: H.block("C++ — custom dtor disables implicit moves", BUTTON_DTOR),
    "__C2_POINT_EMPTY__": lambda: H.block("C++", POINT_EMPTY),
    "__C2_ASM_LOOP__": lambda: H.block("x86 assembly — hand-written loop", ASM_LOOP),
    "__C2_POINT_DEFAULT__": lambda: H.block("C++", POINT_DEFAULT),
    "__C2_ASM_MEMMOVE__": lambda: H.block("x86 assembly — memmove optimization", ASM_MEMMOVE),
    "__C2_MENU__": lambda: H.block("C++", MENU),
    "__C2_MENU_UB__": lambda: H.block("C++ — undefined behavior", MENU_UB),
    "__C2_MENU_SWAP__": lambda: H.block("C++ — the fix", MENU_SWAP),
    "__C2_REFQUAL__": lambda: H.block("C++", REF_QUALIFIER),
    "__C2_RVO__": lambda: H.duo("Don't — prevents RVO", RVO_BAD, "Do — enables RVO/NRVO", RVO_OK),
    "__C2_LOWER_OVERLOADS__": lambda: H.block("C++ — two overloads", LOWER_OVERLOADS),
    "__C2_LOWER_BYVALUE__": lambda: H.block("C++ — one function, by value", LOWER_BYVALUE),
    "__C2_LOWER_USE__": lambda: H.block("C++", LOWER_USE),
    "__C2_SETDATA_BYVAL__": lambda: H.block("C++", SETDATA_BYVAL),
    "__C2_SETDATA_OPTIMAL__": lambda: H.block("C++", SETDATA_OPTIMAL),
    "__C2_CTOR_PARAMS__": lambda: H.block("C++", CTOR_PARAMS),
    "__C2_LOAD_RECORD__": lambda: H.block("C++", LOAD_RECORD),
    "__C2_ASSERT_DEF__": lambda: H.block("C preprocessor", ASSERT_DEF),
    "__C2_WIDGET_INVARIANT__": lambda: H.block("C++", WIDGET_INVARIANT),
    "__C2_WIDGET_UPDATE__": lambda: H.block("C++ — pre/postcondition checks", WIDGET_UPDATE),
    "__C2_FUNC_SWAP__": lambda: H.block("C++ — copy-and-swap", FUNC_SWAP),
    "__C2_UPDATE_SWAP__": lambda: H.block("C++ — copy-and-swap preserves the invariant", UPDATE_SWAP),
    "__C2_SCOPED_LOCK__": lambda: H.block("C++", SCOPED_LOCK),
    "__C2_NOEXCEPT__": lambda: H.block("C++", NOEXCEPT_ADD),
    "__C2_LAMBDA_BASIC__": lambda: H.block("C++", LAMBDA_BASIC),
    "__C2_CAPTURE__": lambda: H.block("C++", CAPTURE_CLAUSE),
    "__C2_CAPTURE_DUO__": lambda: H.duo("Capture by value", CAPTURE_VALUE,
                                        "Capture by reference", CAPTURE_REF),
    "__C2_ISABOVE_V__": lambda: H.duo("A lambda with capture by value…", ISABOVE_LAMBDA_V,
                                      "…corresponds to this class:", ISABOVE_CLASS_V),
    "__C2_ISABOVE_R__": lambda: H.duo("A lambda with capture by reference…", ISABOVE_LAMBDA_R,
                                      "…corresponds to this class:", ISABOVE_CLASS_R),
    "__C2_INITCAP__": lambda: H.block("C++", INIT_CAPTURE),
    "__C2_INITCAP_CLASS__": lambda: H.duo("Lambda", INIT_CAPTURE, "Equivalent class", INIT_CAPTURE_CLASS),
    "__C2_INITCAP_REFM__": lambda: H.block("C++", INIT_CAPTURE_REF_MOVE),
    "__C2_COUNTER__": lambda: H.block("C++", COUNTER),
    "__C2_MUTATION_DUO__": lambda: H.duo("Capture by value (mutable)", MUTATION_VALUE,
                                         "Capture by reference", MUTATION_REF),
    "__C2_FOO_CAPTURE_ALL__": lambda: H.block("C++", FOO_CAPTURE_ALL),
    "__C2_CAPTURE_TABLE__": lambda: H.block("Capture block → resulting capture types", CAPTURE_TABLE),
    "__C2_C_CALLBACK__": lambda: H.block("C++", C_CALLBACK),
    "__C2_LAMBDA_TYPES__": lambda: H.block("C++20", LAMBDA_TYPES),
    "__C2_SFUNC_ASSIGN__": lambda: H.block("C++", STD_FUNCTION_ASSIGN),
    "__C2_BUTTON_CLASS__": lambda: H.block("C++", BUTTON_CLASS),
    "__C2_CREATE_BUTTONS__": lambda: H.block("C++", CREATE_BUTTONS),
    "__C2_BENCH__": lambda: H.duo("Direct lambda", BENCH_LAMBDA, "std::function", BENCH_SFUNC),
    "__C2_GENERIC__": lambda: H.duo("Generic lambda", GENERIC_LAMBDA, "Equivalent class", GENERIC_CLASS),
    "__C2_TYPENAME__": lambda: H.block("C++20", TYPENAME_LAMBDA),
    "__C2_FIG1__": lambda: FIG2_1,
    "__C2_FIG2__": lambda: FIG2_2,
    "__C2_FIG3__": lambda: FIG2_3,
}


def build_ch2_body() -> str:
    """Assemble the chapter-2 HTML with all listings/figures embedded."""
    body = CH2_BODY
    for ph, fn in REPLACEMENTS.items():
        body = body.replace(ph, fn())
    return body
