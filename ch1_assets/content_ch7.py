"""Chapter 7 content for chapter1-summary.html.

All code listings are transcribed from Chapter 7, "Memory Management"
(book pages 191-236) of C++ High Performance, Second Edition
(Andrist & Sehr, Packt 2020), from the PDF stored in this repository.
"""
import build_html as H  # noqa: E402  (helpers: block, duo, data_uri)

# ---------------------------------------------------------------- figures ---
FIG7 = {
    1: H.data_uri("fig7_1_pages.png"),
    2: H.data_uri("fig7_2_addr.png"),
    3: H.data_uri("fig7_3_stack.png"),
    4: H.data_uri("fig7_4_alloc.png"),
    5: H.data_uri("fig7_5_dealloc.png"),
    6: H.data_uri("fig7_6_align.png"),
    7: H.data_uri("fig7_7_pad.png"),
    8: H.data_uri("fig7_8_doc.png"),
    9: H.data_uri("fig7_9_sso.png"),
    10: H.data_uri("fig7_10_pma.png"),
}

# --------------------------------------------------------------- listings ---
STACK_GROW = r"""void func1() {
  auto i = 0;
  std::cout << "func1(): " << std::addressof(i) << '\n';
}

void func2() {
  auto i = 0;
  std::cout << "func2(): " << std::addressof(i) << '\n';
  func1();
}

int main() {
  auto i = 0;
  std::cout << "main():  " << std::addressof(i) << '\n';
  func2();
  func1();
}"""

STACK_GROW_OUT = r"""A possible output when running the program could look like this:
main():  0x7ea075ac
func2(): 0x7ea07594
func1(): 0x7ea0757c
func1(): 0x7ea07594
// The stack grows by 24 bytes each time on the author's platform:
// 4 bytes for i, the rest is return address + alignment padding."""

STACK_SIZE = r"""void func(std::byte* stack_bottom_addr) {
  std::byte data[1024];
  std::cout << stack_bottom_addr - data << '\n';
  func(stack_bottom_addr);
}

int main() {
  std::byte b;
  func(&b);
}
// Crashes after printing thousands of lines (~8 MB on the author's
// system; `ulimit -s` confirms 8192 KB. Windows default: 1 MB.)"""

NEW_DELETE = r"""auto* user = new User{"John"};  // allocate and construct
user->print_name();            // use object
delete user;                   // destruct and deallocate
// new = allocate memory + call constructor
// delete = call destructor + deallocate memory"""

PLACEMENT = r"""auto* memory = std::malloc(sizeof(User));
auto* user = ::new (memory) User("john");
// ... use user ...
user->~User();                 // This is the only time you should
std::free(memory);             // call a destructor explicitly
// (::new ensures global-namespace resolution, avoiding any
//  overloaded operator new)"""

UNINITIALIZED = r"""// C++17 utilities instead of placement new / explicit destructor:
auto* memory = std::malloc(sizeof(User));
auto* user_ptr = reinterpret_cast<User*>(memory);
std::uninitialized_fill_n(user_ptr, 1, User{"john"});
std::destroy_at(user_ptr);
std::free(memory);

// C++20 std::construct_at() replaces uninitialized_fill_n():
std::construct_at(user_ptr, User{"john"});        // C++20"""

OP_NEW = r"""auto operator new(size_t size) -> void* {
  void* p = std::malloc(size);
  std::cout << "allocated " << size << " byte(s)\n";
  return p;
}

auto operator delete(void* p) noexcept -> void {
  std::cout << "deleted memory\n";
  return std::free(p);
}

// Verify:
// auto* p = new char{'a'};  // Outputs "allocated 1 byte(s)"
// delete p;                 // Outputs "deleted memory" """

OP_NEW_ARRAY = r"""auto operator new[](size_t size) -> void* {
  void* p = std::malloc(size);
  std::cout << "allocated " << size << " byte(s) with new[]\n";
  return p;
}

auto operator delete[](void* p) noexcept -> void {
  std::cout << "deleted memory with delete[]\n";
  return std::free(p);
}
// Allocating and deallocating come in pairs: malloc <-> free,
// operator new[] <-> operator delete[]"""

CLASS_OP_NEW = r"""class Document {
// ...
public:
  auto operator new(size_t size) -> void* {
    return ::operator new(size);
  }
  auto operator delete(void* p) -> void {
    ::operator delete(p);
  }
};

auto* p = new Document{}; // Uses class-specific operator new
delete p;
auto* p = ::new Document{}; // Uses global operator new
::delete p;"""

ALIGNOF = r"""// Possible output is 4
std::cout << alignof(int) << '\n';"""

IS_ALIGNED = r"""bool is_aligned(void* ptr, std::size_t alignment) {
  assert(ptr != nullptr);
  assert(std::has_single_bit(alignment)); // Power of 2
  auto s = std::numeric_limits<std::size_t>::max();
  auto aligned_ptr = ptr;
  std::align(alignment, 1, aligned_ptr, s);
  return ptr == aligned_ptr;
}"""

NEW_ALIGNED = r"""auto* p = new int{};
assert(is_aligned(p, 4ul)); // True

auto* p = new char{};
auto max_alignment = alignof(std::max_align_t);
assert(is_aligned(p, max_alignment)); // True
// new and malloc() are always suitably aligned for any scalar type"""

TWO_CHARS = r"""auto* p1 = new char{'a'};
auto* p2 = new char{'b'};
// The gap between p1 and p2 depends on alignof(std::max_align_t):
// 16 bytes on the author's system (15 bytes between the chars)"""

ALIGNAS = r"""alignas(64) int x{};
alignas(64) int y{};
// x and y will be placed on different cache lines

struct alignas(64) CacheLine {
    std::byte data[64];
};
// occupies exactly one cache line"""

PAGE_ALIGN = r"""constexpr auto ps = std::size_t{4096};          // Page size
struct alignas(ps) Page {
    std::byte data_[ps];
};
auto* page = new Page{};                        // Memory page
assert(is_aligned(page, ps));                   // True
// Use page ...
delete page;
// Alignment-aware operator new/delete (std::align_val_t) is used
// since C++17. Page size is not part of the C++ abstract machine
// (boost::mapped_region::get_page_size() or getpagesize())."""

DOC_V1 = r"""class Document {
  bool is_cached_{};
  double rank_{};
  int id_{};
};
std::cout << sizeof(Document) << '\n'; // Possible output is 24"""

DOC_V1_PAD = r"""class Document {
  bool is_cached_{};
  std::byte padding1[7]; // Invisible padding inserted by compiler
  double rank_{};
  int id_{};
  std::byte padding2[4]; // Invisible padding inserted by compiler
};
// 7 bytes after bool (double needs 8-byte alignment), 4 bytes
// after int so the class size is a multiple of 8."""

DOC_V2 = r"""// Version 2 of Document class — biggest alignment first:
class Document {
  double rank_{}; // Rearranged data members
  int id_{};
  bool is_cached_{};
};
// After padding (3 bytes at the end): 16 bytes instead of 24
std::cout << sizeof(Document) << '\n'; // Possible output is 16"""

SCOPE_OWNERSHIP = r"""{
  auto user = User{};
} // user automatically destroys when it goes out of scope

static auto user = User{};
// Static/global variables are owned by the program

class Game {
  User user; // A Game object owns the User object
  // ...
};

auto* user = new User{}; // Who owns user now?"""

RAII_MANUAL = r"""auto send_request(const std::string& request) {
  auto connection = open_connection("http://www.example.com/");
  send_request(connection, request);
  close(connection);
}
// Must remember to close — with error handling and multiple
// exit paths, the connection will eventually leak"""

RAII_CLASS = r"""class RAIIConnection {
public:
  explicit RAIIConnection(const std::string& url)
      : connection_{open_connection(url)} {}
  ~RAIIConnection() {
    try {
      close(connection_);
    }
    catch (const std::exception&) {
      // Handle error, but never throw from a destructor
    }
  }
  auto& get() { return connection_; }

private:
  Connection connection_;
};

auto send_request(const std::string& request) {
  auto connection = RAIIConnection("http://www.example.com/");
  send_request(connection.get(), request);
  // No need to close — handled by the destructor, even on throw
}"""

UNIQUE_PTR = r"""auto owner = std::make_unique<User>("John");
auto new_owner = std::move(owner); // Transfer ownership
// Cannot be copied (would break uniqueness). Almost zero overhead:
// only a non-trivial destructor, so it can't live in a register
// when passed to a function (unlike a raw pointer)."""

SHARED_EXPERIMENT = r"""// Overload operator new/delete to track allocations, then compare:
int main() {
  auto i = std::make_shared<double>(42.0);   // 1 allocation
  return 0;
}
// Output: allocated 32 bytes / deleted memory

int main() {
  auto i = std::shared_ptr<double>{new double{42.0}};  // 2 allocations
  return 0;
}
// Output: allocated 4 bytes / allocated 32 bytes /
//         deleted memory / deleted memory
// make_shared: one allocation, more cache-friendly (spatial locality)"""

WEAK_PTR = r"""auto i = std::make_shared<int>(10);
auto weak_i = std::weak_ptr<int>{i};

// Maybe i.reset() happens here so that the int is deleted...
if (auto shared_i = weak_i.lock()) {
  // We managed to convert our weak pointer to a shared pointer
  std::cout << *shared_i << '\n';
}
else {
  std::cout << "weak_i has expired, shared_ptr was nullptr\n";
}
// Breaks reference cycles; safe — unlike a dangling raw pointer"""

SSO_EXPERIMENT = r"""auto allocated = size_t{0};
// Overload operator new and delete to track allocations
void* operator new(size_t size) {
  void* p = std::malloc(size);
  allocated += size;
  return p;
}
void operator delete(void* p) noexcept {
  return std::free(p);
}

int main() {
  allocated = 0;
  auto s = std::string{""}; // Elaborate with different string sizes
  std::cout << "stack space = " << sizeof(s)
    << ", heap space = " << allocated
    << ", capacity = " << s.capacity() << '\n';
}"""

SSO_OUT = r"""// Empty string (libc++, 64-bit; author's measurements):
stack space = 24, heap space = 0, capacity = 22

// 22 chars: still no allocation (same output).
auto s = std::string{"1234567890123456789012"};

// 23 chars: forced onto the heap —
auto s = std::string{"12345678901234567890123"};
stack space = 24, heap space = 32, capacity = 31
// (libc++ always stores a null terminator -> capacity 31)"""

SSO_STRUCTS = r"""struct Long {
  size_t capacity_{};
  size_t size_{};
  char* data_{};
}; // 3 x 8 bytes = 24

struct Short {
  unsigned char size_{};
  char data_[23]{};
}; // short mode: no capacity needed (compile-time constant)

union u_ {
  Short short_layout_;
  Long long_layout_;
};
// Flag: libc++ uses the least significant bit of capacity_ (long)
// or size_ (short) to distinguish the two modes."""

ARENA_HDR = r"""template <size_t N>
class Arena {
  static constexpr size_t alignment = alignof(std::max_align_t);
public:
  Arena() noexcept : ptr_(buffer_) {}
  Arena(const Arena&) = delete;
  Arena& operator=(const Arena&) = delete;

  auto reset() noexcept { ptr_ = buffer_; }
  static constexpr auto size() noexcept { return N; }
  auto used() const noexcept {
    return static_cast<size_t>(ptr_ - buffer_);
  }
  auto allocate(size_t n) -> std::byte*;
  auto deallocate(std::byte* p, size_t n) noexcept -> void;
// (after the private section of the book's listing)
private:
  static auto align_up(size_t n) noexcept -> size_t {
    return (n + (alignment-1)) & ~(alignment-1);
  }
  auto pointer_in_buffer(const std::byte* p) const noexcept -> bool {
    return std::uintptr_t(p) >= std::uintptr_t(buffer_) &&
           std::uintptr_t(p) < std::uintptr_t(buffer_) + N;
  }
  alignas(alignment) std::byte buffer_[N];
  std::byte* ptr_{};
};
// Based on Howard Hinnant's short_alloc. align_up() rounds up to
// the alignment; pointer_in_buffer() casts to uintptr_t first
// (relational comparison of unrelated pointers is undefined)."""

ARENA_ALLOC = r"""template<size_t N>
auto Arena<N>::allocate(size_t n) -> std::byte* {
  const auto aligned_n = align_up(n);
  const auto available_bytes =
    static_cast<decltype(aligned_n)>(buffer_ + N - ptr_);
  if (available_bytes >= aligned_n) {
    auto* r = ptr_;
    ptr_ += aligned_n;
    return r;
  }
  return static_cast<std::byte*>(::operator new(n));
}

template<size_t N>
auto Arena<N>::deallocate(std::byte* p, size_t n) noexcept -> void {
  if (pointer_in_buffer(p)) {
    n = align_up(n);
    if (p + n == ptr_) {
      ptr_ = p;   // Only reclaim the last allocation (stack-like)
    }
  }
  else {
    ::operator delete(p);
  }
}"""

ARENA_USER = r"""auto user_arena = Arena<1024>{};

class User {
public:
  auto operator new(size_t size) -> void* {
    return user_arena.allocate(size);
  }
  auto operator delete(void* p) -> void {
    user_arena.deallocate(static_cast<std::byte*>(p), sizeof(User));
  }
  auto operator new[](size_t size) -> void* {
    return user_arena.allocate(size);
  }
  auto operator delete[](void* p, size_t size) -> void {
    user_arena.deallocate(static_cast<std::byte*>(p), size);
  }
private:
  int id_{};
};

int main() {
  // No dynamic memory is allocated when we create the users
  auto user1 = new User{};
  delete user1;

  auto users = new User[10];
  delete [] users;

  auto user2 = std::make_unique<User>();
  return 0;
}"""

MINIMAL_ALLOC = r"""template<typename T>
struct Alloc {
  using value_type = T;
  Alloc();
  template<typename U> Alloc(const Alloc<U>&);
  T* allocate(size_t n);
  auto deallocate(T*, size_t) const noexcept -> void;
};
template<typename T>
auto operator==(const Alloc<T>&, const Alloc<T>&) -> bool;
template<typename T>
auto operator!=(const Alloc<T>&, const Alloc<T>&) -> bool;
// That's all C++11 requires — std::allocator_traits fills in
// reasonable defaults for whatever you omit."""

MALLOCATOR = r"""template <class T>
struct Mallocator {
  using value_type = T;
  Mallocator() = default;
  template <class U>
  Mallocator(const Mallocator<U>&) noexcept {}
  template <class U>
  auto operator==(const Mallocator<U>&) const noexcept {
    return true;
  }
  template <class U>
  auto operator!=(const Mallocator<U>&) const noexcept {
    return false;
  }
  auto allocate(size_t n) const -> T* {
    if (n == 0) {
      return nullptr;
    }
    if (n > std::numeric_limits<size_t>::max() / sizeof(T)) {
      throw std::bad_array_new_length{};
    }
    void* const pv = malloc(n * sizeof(T));
    if (pv == nullptr) {
      throw std::bad_alloc{};
    }
    return static_cast<T*>(pv);
  }
  auto deallocate(T* p, size_t) const noexcept -> void {
    free(p);
  }
};
// Stephan T. Lavavej's Mallocator: stateless, always compares
// equal to other instances of the same type"""

SHORTALLOC = r"""template <class T, size_t N>
struct ShortAlloc {
  using value_type = T;
  using arena_type = Arena<N>;

  ShortAlloc(const ShortAlloc&) = default;
  ShortAlloc& operator=(const ShortAlloc&) = default;

  ShortAlloc(arena_type& arena) noexcept : arena_{&arena} { }

  template <class U>
  ShortAlloc(const ShortAlloc<U, N>& other) noexcept
      : arena_{other.arena_} {}

  template <class U> struct rebind {
    using other = ShortAlloc<U, N>;
  };
  auto allocate(size_t n) -> T* {
    return reinterpret_cast<T*>(arena_->allocate(n*sizeof(T)));
  }
  auto deallocate(T* p, size_t n) noexcept -> void {
    arena_->deallocate(reinterpret_cast<std::byte*>(p), n*sizeof(T));
  }
  template <class U, size_t M>
  auto operator==(const ShortAlloc<U, M>& other) const noexcept {
    return N == M && arena_ == other.arena_;
  }
  template <class U, size_t M>
  auto operator!=(const ShortAlloc<U, M>& other) const noexcept {
    return !(*this == other);
  }
  template <class U, size_t M> friend struct ShortAlloc;
private:
  arena_type* arena_;
};
// Stateful: the only state is a pointer to the stack-allocated
// arena. Equality: same arena + same buffer size."""

SMALL_SET = r"""int main() {
  using SmallSet =
    std::set<int, std::less<int>, ShortAlloc<int, 512>>;

  auto stack_arena = SmallSet::allocator_type::arena_type{};
  auto unique_numbers = SmallSet{stack_arena};

  // Read numbers from stdin
  auto n = int{};
  while (std::cin >> n)
    unique_numbers.insert(n);

  // Print unique numbers
  for (const auto& number : unique_numbers)
    std::cout << number << '\n';
}
// Depending on how many numbers are read, the program uses stack
// memory or dynamic memory via the ShortAlloc allocator."""

PMR_TYPE_MISMATCH = r"""void process(std::vector<int>& buffer) {
  // ...
}
using MyAlloc = ShortAlloc<int, 512>;  // Our custom allocator
auto some_func() {
  auto arena = MyAlloc::arena_type();
  auto vec = std::vector<int, MyAlloc>(64, arena);
  process(vec);   // ERROR: different type!
  // ...
}
// GCC: invalid initialization of reference of type
// 'const std::vector<int>&' from expression of type
// 'std::vector<int, ShortAlloc<int, 512> >'
// The allocator is part of the type:
std::cout << sizeof(std::vector<int>) << '\n';           // 24
std::cout << sizeof(std::vector<int, MyAlloc>) << '\n';  // 32"""

PMR_VECTORS = r"""auto v1 = std::vector<int>{};             // Uses std::allocator
auto v2 = std::pmr::vector<int>{/*...*/}; // Uses polymorphic_allocator
// All std::pmr containers share polymorphic_allocator, which
// dispatches to a memory_resource (the extra indirection that
// keeps the container's type allocator-independent)."""

PMR_SET = r"""int main() {
  auto buffer = std::array<std::byte, 512>{};

  auto resource = std::pmr::monotonic_buffer_resource{
    buffer.data(), buffer.size(), std::pmr::new_delete_resource()};
  auto unique_numbers = std::pmr::set<int>{&resource};
  auto n = int{};
  while (std::cin >> n) {
    unique_numbers.insert(n);
  }
  for (const auto& number : unique_numbers) {
    std::cout << number << '\n';
  }
}
// Stack buffer first; new_delete_resource() upstream when full"""

PRINTING_RESOURCE = r"""class PrintingResource : public std::pmr::memory_resource {
public:
  PrintingResource() : res_{std::pmr::get_default_resource()} {}
private:
  void* do_allocate(std::size_t bytes, std::size_t alignment)override {
    std::cout << "allocate: " << bytes << '\n';
    return res_->allocate(bytes, alignment);
  }
  void do_deallocate(void* p, std::size_t bytes,
                     std::size_t alignment) override {
    std::cout << "deallocate: " << bytes << '\n';
    return res_->deallocate(p, bytes, alignment);
  }
  bool do_is_equal(const std::pmr::memory_resource& other)
    const noexcept override {
    return (this == &other);
  }
  std::pmr::memory_resource* res_;  // Default resource
};
// The default resource is captured in the constructor: someone
// could set_default_resource() between an allocate and deallocate"""

PMR_DANGLING = r"""auto create_vec() -> std::pmr::vector<int> {
  auto resource = PrintingResource{};
  auto vec = std::pmr::vector<int>{&resource}; // Raw pointer
  return vec;                                  // Ops! resource
}                                              // destroyed here
auto vec = create_vec();
vec.emplace_back(1);                           // Undefined behavior
// pmr containers hold raw non-owning pointers — mind lifetimes!"""

# ------------------------------------------------------- demo presets (JS) ---
PRESETS7 = {
    "stack": {
        "label": "Stack growth (pp. 195–196)",
        "expect": "run",
        "note": "Book pp. 195–196: printing the address of a local int "
                "shows the stack growing downward — main → func2 → func1 "
                "decreasing, then back up when functions return (the "
                "second func1() address matches func2's frame again). "
                "Frame size here ~32 bytes on x86-64 (24 on the author's "
                "Mac).",
        "code": r"""#include <iostream>
#include <memory>

// Book, pp.195-196 - the stack grows and contracts
void func1() {
  auto i = 0;
  std::cout << "func1(): " << std::addressof(i) << '\n';
}

void func2() {
  auto i = 0;
  std::cout << "func2(): " << std::addressof(i) << '\n';
  func1();
}

int main() {
  auto i = 0;
  std::cout << "main():  " << std::addressof(i) << '\n';
  func2();
  func1();
  std::cout << "(addresses decrease while entering functions"
               " - the stack grows downward)\n";
}""",
    },
    "stacksize": {
        "label": "Stack size experiment (pp. 197–198)",
        "expect": "assert",
        "note": "Book pp. 197–198: infinite recursion with a 1 KB buffer "
                "per frame prints the stack size until the limit is "
                "reached and the program crashes (expected — that's the "
                "point). ~8 MB here, confirmed by `ulimit -s` = 8192 "
                "KB; the book got the same on macOS (Windows default: "
                "1 MB). Output is clipped by the sandbox.",
        "code": r"""#include <cstddef>
#include <iostream>

// Book, pp.197-198 - how big is the stack? (this program CRASHES
// on purpose: infinite recursion, 1 KB of stack per call)
void func(std::byte* stack_bottom_addr) {
  std::byte data[1024];
  std::cout << stack_bottom_addr - data << '\n';
  func(stack_bottom_addr);
}

int main() {
  std::byte b;
  func(&b);
}""",
    },
    "newops": {
        "label": "new/delete & placement new (pp. 201–203)",
        "expect": "run",
        "note": "Book pp. 201–203: overload the global operator "
                "new/delete (and new[]/delete[]) to watch allocation, "
                "and use placement new + explicit destructor + free to "
                "construct without allocating — the C++17 "
                "uninitialized_* / destroy_at and C++20 construct_at "
                "versions included.",
        "code": r"""#include <memory>
#include <cstdlib>
#include <iostream>
#include <string>

// Book, pp.201-203 - the new and delete operators + placement new
struct User {
  std::string name;
  explicit User(std::string n) : name{std::move(n)} {}
  void print_name() { std::cout << "User: " << name << '\n'; }
};

// Global operator new/delete pairs (book's tracing versions)
void* operator new(size_t size) {
  void* p = std::malloc(size);
  std::cout << "allocated " << size << " byte(s)\n";
  return p;
}
void operator delete(void* p) noexcept {
  std::cout << "deleted memory\n";
  return std::free(p);
}
void* operator new[](size_t size) {
  void* p = std::malloc(size);
  std::cout << "allocated " << size << " byte(s) with new[]\n";
  return p;
}
void operator delete[](void* p) noexcept {
  std::cout << "deleted memory with delete[]\n";
  return std::free(p);
}

int main() {
  // new/delete: allocate + construct / destruct + deallocate
  auto* user = new User{"John"};   // "allocated N byte(s)"
  user->print_name();
  delete user;                     // "deleted memory"

  // Arrays use the operator new[]/delete[] pair (non-trivial type:
  // trivial arrays like new int[4] are elided by gcc at -O1)
  auto* users = new User[2]{User{"Ann"}, User{"Bob"}};
  std::cout << "array[1] = " << users[1].name << "\n";
  delete[] users;                  // "deleted memory with delete[]"

  // Placement new: construct in memory we already own (no print)
  auto* memory = std::malloc(sizeof(User));
  auto* user2 = ::new (memory) User("john");
  user2->print_name();
  // The only time you call a destructor explicitly:
  user2->~User();
  std::free(memory);

  // C++20 construct_at instead of uninitialized_fill_n
  auto* mem2 = std::malloc(sizeof(User));
  auto* user3 = reinterpret_cast<User*>(mem2);
  std::construct_at(user3, User{"jane"});
  user3->print_name();
  std::destroy_at(user3);
  std::free(mem2);
}""",
    },
    "alignpad": {
        "label": "Alignment & padding (pp. 203–209)",
        "expect": "run",
        "note": "Book pp. 203–209: is_aligned() with std::align + "
                "has_single_bit, suitably aligned new, the Document "
                "padding story (24 → 16 bytes just by reordering "
                "members — exact book numbers), the char-allocation "
                "gap (implementation-defined: 32 bytes here) and "
                "alignas(64) CacheLine.",
        "code": r"""#include <bit>
#include <cassert>
#include <cstddef>
#include <iostream>
#include <limits>
#include <memory>

// Book, pp.203-209 - memory alignment and padding
bool is_aligned(void* ptr, std::size_t alignment) {
  assert(ptr != nullptr);
  assert(std::has_single_bit(alignment)); // Power of 2
  auto s = std::numeric_limits<std::size_t>::max();
  auto aligned_ptr = ptr;
  std::align(alignment, 1, aligned_ptr, s);
  return ptr == aligned_ptr;
}

// Version 1: bool, double, int — padding inserted by the compiler
class Document1 {
  bool is_cached_{};
  double rank_{};
  int id_{};
};

// Version 2: biggest alignment requirement first
class Document2 {
  double rank_{};
  int id_{};
  bool is_cached_{};
};

struct alignas(64) CacheLine {
  std::byte data[64];
};

int main() {
  std::cout << "alignof(int) = " << alignof(int) << "\n";   // 4

  auto* p = new int{};
  std::cout << "new int aligned to 4: " << is_aligned(p, 4) << "\n";
  delete p;

  auto* c = new char{};
  auto max_alignment = alignof(std::max_align_t);
  std::cout << "new char aligned to max_align_t("
            << max_alignment << "): "
            << is_aligned(c, max_alignment) << "\n";
  delete c;

  // Two separate char allocations: gap depends on max_align_t
  auto* p1 = new char{'a'};
  auto* p2 = new char{'b'};
  std::cout << "gap between two chars: "
            << (p2 - p1) << " bytes (implementation-defined)\n";
  delete p1;
  delete p2;

  // The padding story (exact book numbers)
  std::cout << "sizeof Document (bool,double,int) = "
            << sizeof(Document1) << "\n";    // 24
  std::cout << "sizeof Document (double,int,bool) = "
            << sizeof(Document2) << "\n";    // 16

  // alignas: exact one cache line
  auto x = CacheLine{};
  auto y = CacheLine{};
  std::cout << "sizeof CacheLine = " << sizeof(CacheLine)
            << ", aligned to 64: "
            << (is_aligned(&x, 64) && is_aligned(&y, 64)) << "\n";
}""",
    },
    "smartptr": {
        "label": "Smart pointer experiments (pp. 213–216)",
        "expect": "run",
        "note": "Book pp. 214–216: with operator new traced, "
                "std::make_shared needs ONE allocation while "
                "shared_ptr{new T} needs TWO (control block separate "
                "— also more cache-friendly). Plus unique_ptr "
                "ownership transfer and the weak_ptr lock() pattern "
                "(book outputs; exact byte counts are "
                "implementation-dependent).",
        "code": r"""#include <memory>
#include <cstdlib>
#include <iostream>
#include <string>

// Book, pp.213-216 - unique, shared and weak ownership
static size_t g_total = 0;
static bool g_trace = false;

void* operator new(size_t size) {
  void* p = std::malloc(size);
  if (g_trace) {
    g_total += size;
    std::cout << "  allocated " << size << " byte(s)\n";
  }
  return p;
}
void operator delete(void* p) noexcept { std::free(p); }

struct User {
  std::string name;
};

int main() {
  // Shared: make_shared = one allocation (p.215)
  g_trace = true;
  std::cout << "make_shared<double>:\n";
  g_total = 0;
  { auto i = std::make_shared<double>(42.0); }
  std::cout << "  total = " << g_total
            << " bytes, one allocation\n";

  std::cout << "shared_ptr{new double}:\n";
  g_total = 0;
  { auto i = std::shared_ptr<double>{new double{42.0}}; }
  std::cout << "  total = " << g_total
            << " bytes, two allocations\n";
  g_trace = false;

  // Unique: transfer with std::move, never copy (p.214)
  auto owner = std::make_unique<User>(User{"John"});
  auto new_owner = std::move(owner);
  std::cout << "unique_ptr after move: owner == nullptr: "
            << (owner == nullptr)
            << ", new_owner holds: " << new_owner->name << "\n";

  // Weak: lock() to check existence safely (p.216)
  auto i = std::make_shared<int>(10);
  auto weak_i = std::weak_ptr<int>{i};
  if (auto shared_i = weak_i.lock()) {
    std::cout << "weak lock succeeded: " << *shared_i << "\n";
  }
  weak_i.reset();
  if (auto shared_i = weak_i.lock()) {
    std::cout << *shared_i << "\n";
  } else {
    std::cout << "weak_i has expired, shared_ptr was nullptr\n";
  }
}""",
    },
    "arena": {
        "label": "Arena, ShortAlloc & pmr (pp. 222–235)",
        "expect": "run",
        "note": "Book pp. 222–235: the full Arena + ShortAlloc "
                "allocator driving a std::set entirely from a stack "
                "buffer (0 heap allocations with 10 numbers), then "
                "the C++17 polymorphic route — a pmr::vector behind "
                "PrintingResource printing the book's "
                "'allocate: 4 / allocate: 8' trace.",
        "code": r"""#include <set>
#include <memory>
#include <memory_resource>
#include <vector>
#include <array>
#include <cstddef>
#include <cstdint>
#include <cstdlib>
#include <iostream>

// Book, pp.222-230 - Arena (based on Howard Hinnant's short_alloc)
template <size_t N>
class Arena {
  static constexpr size_t alignment = alignof(std::max_align_t);
public:
  Arena() noexcept : ptr_(buffer_) {}
  Arena(const Arena&) = delete;
  Arena& operator=(const Arena&) = delete;

  auto reset() noexcept { ptr_ = buffer_; }
  static constexpr auto size() noexcept { return N; }
  auto used() const noexcept {
    return static_cast<size_t>(ptr_ - buffer_);
  }
  auto allocate(size_t n) -> std::byte*;
  auto deallocate(std::byte* p, size_t n) noexcept -> void;

private:
  static auto align_up(size_t n) noexcept -> size_t {
    return (n + (alignment-1)) & ~(alignment-1);
  }
  auto pointer_in_buffer(const std::byte* p) const noexcept -> bool {
    return std::uintptr_t(p) >= std::uintptr_t(buffer_) &&
           std::uintptr_t(p) < std::uintptr_t(buffer_) + N;
  }
  alignas(alignment) std::byte buffer_[N];
  std::byte* ptr_{};
};

template<size_t N>
auto Arena<N>::allocate(size_t n) -> std::byte* {
  const auto aligned_n = align_up(n);
  const auto available_bytes =
    static_cast<decltype(aligned_n)>(buffer_ + N - ptr_);
  if (available_bytes >= aligned_n) {
    auto* r = ptr_;
    ptr_ += aligned_n;
    return r;
  }
  return static_cast<std::byte*>(::operator new(n));
}

template<size_t N>
auto Arena<N>::deallocate(std::byte* p, size_t n) noexcept -> void {
  if (pointer_in_buffer(p)) {
    n = align_up(n);
    if (p + n == ptr_) {
      ptr_ = p;
    }
  }
  else {
    ::operator delete(p);
  }
}

// Book, pp.228-229 - the stateful allocator
template <class T, size_t N>
struct ShortAlloc {
  using value_type = T;
  using arena_type = Arena<N>;

  ShortAlloc(const ShortAlloc&) = default;
  ShortAlloc& operator=(const ShortAlloc&) = default;

  ShortAlloc(arena_type& arena) noexcept : arena_{&arena} { }

  template <class U>
  ShortAlloc(const ShortAlloc<U, N>& other) noexcept
      : arena_{other.arena_} {}

  template <class U> struct rebind {
    using other = ShortAlloc<U, N>;
  };
  auto allocate(size_t n) -> T* {
    return reinterpret_cast<T*>(arena_->allocate(n*sizeof(T)));
  }
  auto deallocate(T* p, size_t n) noexcept -> void {
    arena_->deallocate(reinterpret_cast<std::byte*>(p), n*sizeof(T));
  }
  template <class U, size_t M>
  auto operator==(const ShortAlloc<U, M>& other) const noexcept {
    return N == M && arena_ == other.arena_;
  }
  template <class U, size_t M>
  auto operator!=(const ShortAlloc<U, M>& other) const noexcept {
    return !(*this == other);
  }
  template <class U, size_t M> friend struct ShortAlloc;
private:
  arena_type* arena_;
};

// Trace global heap allocations
static size_t g_heap = 0;
static bool g_trace = false;
void* operator new(size_t size) {
  void* p = std::malloc(size);
  if (g_trace) { g_heap += size; }
  return p;
}
void operator delete(void* p) noexcept { std::free(p); }

// Book, p.235 - a custom memory resource (the pmr way)
class PrintingResource : public std::pmr::memory_resource {
public:
  PrintingResource() : res_{std::pmr::get_default_resource()} {}
private:
  void* do_allocate(std::size_t bytes,
                    std::size_t alignment) override {
    std::cout << "allocate: " << bytes << '\n';
    return res_->allocate(bytes, alignment);
  }
  void do_deallocate(void* p, std::size_t bytes,
                     std::size_t alignment) override {
    std::cout << "deallocate: " << bytes << '\n';
    return res_->deallocate(p, bytes, alignment);
  }
  bool do_is_equal(const std::pmr::memory_resource& other)
    const noexcept override {
    return (this == &other);
  }
  std::pmr::memory_resource* res_;
};

int main() {
  // Part 1: std::set backed by a stack arena (pp.229-230)
  using SmallSet =
    std::set<int, std::less<int>, ShortAlloc<int, 512>>;
  auto stack_arena = SmallSet::allocator_type::arena_type{};
  auto unique_numbers = SmallSet{stack_arena};

  g_trace = true;
  g_heap = 0;
  for (auto n : {5, 3, 9, 1, 7, 2, 8, 4, 6, 0})
    unique_numbers.insert(n);
  auto arena_heap = g_heap;

  std::cout << "unique numbers: ";
  for (const auto& number : unique_numbers)
    std::cout << number << ' ';
  std::cout << "\narena used: " << stack_arena.used()
            << " bytes of " << Arena<512>::size()
            << ", heap allocations while inserting: "
            << arena_heap << " bytes\n";

  // Same inserts with the default allocator for comparison
  auto heap_set = std::set<int>{};
  g_heap = 0;
  for (auto n : {5, 3, 9, 1, 7, 2, 8, 4, 6, 0})
    heap_set.insert(n);
  std::cout << "default std::set heap: "
            << g_heap << " bytes\n";
  g_trace = false;

  // Part 2: pmr::vector behind a PrintingResource (p.235)
  std::cout << "pmr::vector trace:\n";
  {
    auto res = PrintingResource{};
    auto vec = std::pmr::vector<int>{&res};
    vec.emplace_back(1);
    vec.emplace_back(2);
    std::cout << "vec = " << vec[0] << vec[1] << "\n";
  }   // vec destructed here -> final deallocate
}""",
    },
}

# --------------------------------------------------------------- TOC chips ---
TOC7 = "\n      ".join([
    '<a href="#ch7-overview">7 · Overview</a>',
    '<a href="#ch7-compmem">7 · Computer memory</a>',
    '<a href="#ch7-stackheap">7 · Stack &amp; heap</a>',
    '<a href="#ch7-newdelete">7 · new &amp; placement new</a>',
    '<a href="#ch7-align">7 · Alignment</a>',
    '<a href="#ch7-padding">7 · Padding</a>',
    '<a href="#ch7-ownership">7 · Ownership &amp; RAII</a>',
    '<a href="#ch7-smart">7 · Smart pointers</a>',
    '<a href="#ch7-sso">7 · Small object opt.</a>',
    '<a href="#ch7-custom">7 · Custom allocators</a>',
    '<a href="#ch7-takeaways">7 · Takeaways</a>',
    '<a href="#ch7-demo">7 · Live demo</a>',
])

# ------------------------------------------------------------ chapter body ---
CH7_BODY = r"""
<section id="ch7-overview">
  <h2>63 · Chapter 7 — Memory Management (pp. 191–236)</h2>
  <p>
    Memory handling has a huge impact on performance — the CPU spends a lot
    of time shuffling data between registers and main memory, and (Chapter 4)
    caches decide much of the real cost. This chapter covers:
  </p>
  <ul>
    <li><strong>Automatic memory allocation and dynamic memory management</strong> — virtual memory, paging, stack vs heap;</li>
    <li><strong>The life cycle of a C++ object</strong> and how to manage object ownership;</li>
    <li><strong>Efficient memory management</strong> — compact representations when memory is scarce, faster allocation when it isn't;</li>
    <li><strong>Minimizing dynamic allocations</strong> — allocating/deallocating is relatively expensive; avoid the unnecessary ones.</li>
  </ul>
</section>

<section id="ch7-compmem">
  <h2>64 · Computer memory</h2>
  <p>
    Physical memory is shared among all processes — but modern operating
    systems are <strong>virtual memory</strong> systems: each process gets
    the <em>illusion</em> of owning all memory, its own
    <strong>virtual address space</strong>. The OS and the CPU's
    <strong>MMU</strong> translate virtual to physical addresses on every
    access — so physical RAM can hold what a process <em>currently</em>
    uses while the rest sits on disk (<strong>swap space</strong> /
    pagefile). Physical memory becomes a <em>cache for virtual memory</em>,
    and address spaces can exceed physical memory.
  </p>
  <p>
    Virtual memory is implemented in fixed-size <strong>memory pages</strong>.
    Accessing an unmapped page raises a <strong>page fault</strong> — not an
    error, but a (slow) interrupt that loads the page from disk into a
    <strong>page frame</strong>. When frames run out, one must be evicted; a
    <strong>dirty</strong> page (modified since loading) must be written back
    first — this mechanism is <strong>paging</strong>. (iOS/Android never
    write dirty pages to flash — it drains batteries and wears storage — so
    they terminate processes instead.):
  </p>
  <figure class="fig">
    <img src="__C7_FIG1__" alt="Two processes with virtual pages mapped to physical frames">
    <figcaption>Figure 7.1: Virtual memory pages, mapped to memory frames in physical memory. Virtual memory pages that are not in use do not have to occupy physical memory (chapter, p. 193)</figcaption>
  </figure>
  <p>
    <strong>Thrashing</strong> happens when a system runs low on physical
    memory and pages constantly — moving data back and forth between disk
    and memory stalls the system. Watch the <strong>page fault
    frequency</strong> to detect it. (Note this is a different thing from
    Chapter 4's cache thrashing — same word, different layer of the
    hierarchy.)
  </p>
</section>

<section id="ch7-stackheap">
  <h2>65 · Process memory: stack and heap</h2>
  <p>
    The two most important segments in a C++ program (the standard says
    <em>free store</em> and storage durations, but the community says stack
    and heap — the book uses them interchangeably with free store). The
    <strong>stack</strong> holds local variables and arguments: it grows on
    function entry, contracts on return, is <strong>per-thread</strong>
    (hence thread-safe). The <strong>heap</strong> is shared by all threads,
    grows with <code>new</code>/<code>malloc()</code> and shrinks with
    <code>delete</code>/<code>free()</code> — starting at low addresses
    growing up, while the stack starts high and grows down:
  </p>
  <figure class="fig">
    <img src="__C7_FIG2__" alt="Address space with stack growing down and heap growing up">
    <figcaption>Figure 7.2: An address space of a process. The stack and the heap grow in opposite directions (chapter, p. 195)</figcaption>
  </figure>

  <h3>Stack memory</h3>
  <p>The stack's unique properties:</p>
  <ul>
    <li>A <strong>contiguous</strong> memory block with a <strong>fixed maximum size</strong> — exceeding it is <strong>stack overflow</strong> (crash);</li>
    <li><strong>Never fragmented</strong> — allocations happen at one end only;</li>
    <li>Allocation is <strong>(almost) always fast</strong> — page faults possible but rare;</li>
    <li><strong>Each thread has its own stack</strong> → no synchronization needed.</li>
  </ul>
  <p>Printing addresses of a local variable shows the growth direction:</p>
  __C7_STACKGROW__
  __C7_STACKGROWOUT__
  <figure class="fig">
    <img src="__C7_FIG3__" alt="Stack boxes growing and shrinking through main, func2, func1 frames">
    <figcaption>Figure 7.3: The stack grows and contracts when functions are entered (chapter, p. 196)</figcaption>
  </figure>
  <p>
    The stack is a fixed-size contiguous block created at thread startup.
    Overflow comes from deep recursion and/or large automatic variables.
    Measuring the default size with an infinite recursion of 1 KB frames:
  </p>
  __C7_STACKSIZE__
  <p>
    ~8 MB on the author's system, confirmed by <code>ulimit -s</code> =
    8192 KB (kilobytes). <strong>Windows default: 1 MB</strong> — a program
    fine on macOS may crash on Windows. Conclusion: never run out of stack —
    and note the stack is just a very efficient <em>memory allocator</em>:
    sequential usage at one end means it can allocate/deallocate by
    <strong>only moving a stack pointer</strong>, never fragmenting.
  </p>

  <h3>Heap memory</h3>
  <p>
    The heap (free store) holds dynamic-storage data. Shared across threads
    (allocation needs concurrency handling) and with
    <strong>arbitrarily ordered</strong> allocations/deallocations plus
    variable sizes — the recipe for <strong>fragmentation</strong>. A 16 KB
    block interleaved with 1 KB type-A and 2 KB type-B objects:
  </p>
  <div class="figs">
    <figure class="fig">
      <img src="__C7_FIG4__" alt="Memory block with alternating A and B objects">
      <figcaption>Figure 7.4: The memory after allocating objects of type A and B (p. 199)</figcaption>
    </figure>
    <figure class="fig">
      <img src="__C7_FIG5__" alt="Memory block with A objects freed, leaving holes">
      <figcaption>Figure 7.5: The memory after objects of type A are deallocated (p. 199)</figcaption>
    </figure>
  </div>
  <p>
    Free all A's: 10 KB in use, 6 KB free — yet a 2 KB B <strong>doesn't
    fit anywhere</strong>. That's fragmentation.
  </p>
</section>

<section id="ch7-newdelete">
  <h2>66 · Objects in memory: new, delete and placement new</h2>
  <p>Every <code>new</code> expression does two things — and
     <code>delete</code> two mirror ones:</p>
  __C7_NEWDELETE__
  <h3>Placement new</h3>
  <p>
    C++ lets you <strong>separate allocation from construction</strong> —
    allocate bytes yourself, construct with <strong>placement new</strong>:
  </p>
  __C7_PLACEMENT__
  <p>
    There is <strong>no placement delete</strong>: destruct explicitly, then
    free. This explicit destructor call is <em>the only time you should
    call one yourself</em>. C++17 added utilities for the same job, and
    C++20 added <code>construct_at()</code>:
  </p>
  __C7_UNINITIALIZED__
  <p>
    <em>"Keep these naked low-level facilities to an absolute minimum in a
    C++ code base."</em>
  </p>

  <h3>The new and delete operators</h3>
  <p>
    <code>operator new</code> allocates when a new-expression runs — you
    can overload it globally (useful for tracking, as we do several times
    in this chapter) or per class:
  </p>
  __C7_OPNEW__
  __C7_OPNEWARRAY__
  <p>
    Always overload <code>operator delete</code> alongside
    <code>operator new</code> — allocation and deallocation come in
    <em>pairs</em> (malloc↔free, new[]↔delete[]). Class-specific versions
    are usually more useful than global ones:
  </p>
  __C7_CLASSOPNEW__
  <div class="callout">
    <b>Summary:</b> a new-expression = allocation + construction;
    <code>operator new</code> can be customized globally or per class;
    placement new constructs without allocating.
  </div>
</section>

<section id="ch7-align">
  <h2>67 · Memory alignment</h2>
  <p>
    The CPU reads memory one <strong>word</strong> at a time (64 bits on
    64-bit architectures) and restricts where objects of each type may
    live. Every type has an <strong>alignment requirement</strong>: the
    number of bytes between successive valid addresses (alignment 1 = any
    address). Query it with <code>alignof</code>:
  </p>
  __C7_ALIGNOF__
  <figure class="fig">
    <img src="__C7_FIG6__" alt="Row of aligned ints versus ints straddling word boundaries">
    <figcaption>Figure 7.6: Two examples of memory that contain ints at aligned and unaligned memory addresses (chapter, p. 204)</figcaption>
  </figure>
  <p>
    Aligned ints load in one efficient word access; the unaligned second
    row spans word boundaries — inefficient at best, a crash on some
    platforms. In practice an object is aligned iff its address is a
    multiple of the alignment — but for <em>portable</em> code use
    <code>std::align()</code>:
  </p>
  __C7_ISALIGNED__
  <p>
    <code>new</code> and <code>malloc()</code> return memory suitably
    aligned for <strong>any scalar type</strong> — tracked by
    <code>std::max_align_t</code> from <code>&lt;cstddef&gt;</code>:
  </p>
  __C7_NEWALIGNED__
  <p>
    Two separate <code>new char{}</code>s, therefore, sit a whole
    max-alignment apart — 15 "wasted" bytes on the author's system:
  </p>
  __C7_TWOCHARS__
  <figure class="fig">
    <img src="__C7_FIG7__" alt="Two chars separated by padding up to max_align_t">
    <figcaption>Figure 7.7: Memory layout after two separate allocations of one char each (chapter, p. 206)</figcaption>
  </figure>
  <p>
    <code>alignas</code> demands stricter alignment — variables on
    separate cache lines, or a struct occupying exactly one line:
  </p>
  __C7_ALIGNAS__
  <p>
    Heap too: since C++17, alignment-aware <code>operator new()</code>
    overloads take <code>std::align_val_t</code> (and
    <code>aligned_alloc()</code> exists in <code>&lt;cstdlib&gt;</code>):
  </p>
  __C7_PAGEALIGN__
  <p>
    Page size is <em>not</em> part of the C++ abstract machine (use
    <code>boost::mapped_region::get_page_size()</code> or
    <code>getpagesize()</code>), and the set of supported alignments is
    implementation-defined, not standard.
  </p>
</section>

<section id="ch7-padding">
  <h2>68 · Padding</h2>
  <p>
    Members are laid out in declaration order, but the compiler must keep
    every member correctly aligned — so it inserts invisible
    <strong>padding</strong>:
  </p>
  __C7_DOCV1__
  __C7_DOCV1PAD__
  <p>
    The class's own alignment = its strictest member (8, because of
    <code>double</code>). Rearrange <strong>biggest alignment first</strong>:
  </p>
  __C7_DOCV2__
  <figure class="fig">
    <img src="__C7_FIG8__" alt="Side-by-side memory layouts of the two Document versions">
    <figcaption>Figure 7.8: Memory layouts of the two versions of the Document class. The size of an object can change just by changing the order in which its members are declared (chapter, p. 209)</figcaption>
  </figure>
  <div class="callout">
    <b>General rule:</b> biggest data members at the beginning, smallest at
    the end — minimize padding overhead. Also consider cache-line alignment
    for objects that span lines, and keep <em>frequently used together
    members next to each other</em>. Many applications are bound by memory
    access time — keep structures compact, and never leak memory for
    objects that are no longer needed.
  </div>
</section>

<section id="ch7-ownership">
  <h2>69 · Memory ownership and RAII</h2>
  <p>
    An <strong>owner</strong> frees a resource (memory, but also database
    connections, file handles, …) when it's no longer needed. In C++ this
    is explicit because nothing is garbage-collected. Most variables
    already have owners:
  </p>
  __C7_SCOPEOWNERSHIP__
  <p>
    <strong>Only dynamic variables have no default owner</strong> — the
    programmer must provide one. Raw pointers express no ownership → leaks,
    double deletes. <em>Make ownership clear and explicit, and minimize
    manual memory management.</em>
  </p>

  <h3>Handling resources implicitly</h3>
  <p>
    Let objects manage allocation implicitly — a <code>std::vector</code>
    on the stack owns its heap buffer and frees it in its destructor:
  </p>
  <p>
    <strong>RAII</strong> (Resource Acquisition Is Initialization) extends
    this to <em>all</em> resources: lifetime of an object = lifetime of the
    resource. Manual connection handling leaks the moment error handling
    adds exit paths:
  </p>
  __C7_RAIIMANUAL__
  <p>Wrap the resource so its lifetime is the connection's lifetime:</p>
  __C7_RAIICLASS__
  <p>
    Even if <code>send_request()</code> throws, the destructor closes the
    connection (and destructors must never throw — hence the try/catch).
    Same pattern as <code>std::scoped_lock</code> (Chapter 11). Containers
    and <code>std::optional</code> ("a container with max size 1") do the
    same for objects — covered in Chapter 4.
  </p>
</section>

<section id="ch7-smart">
  <h2>70 · Smart pointers</h2>
  <p>
    Smart pointers wrap a raw pointer and make <strong>ownership
    explicit</strong>. Three types, three ownership flavors:
  </p>
  <ul>
    <li><strong>Unique</strong> — "I, and only I, own it": <code>std::unique_ptr</code>;</li>
    <li><strong>Shared</strong> — "I own it along with others": <code>std::shared_ptr</code>;</li>
    <li><strong>Weak</strong> — "I'll use it if it exists, but don't keep it alive for me": <code>std::weak_ptr</code>.</li>
  </ul>

  <h3>Unique pointer</h3>
  <p>
    The safest and simplest — <strong>the first thing that should pop into
    your mind</strong>. Transferable via <code>std::move</code>, never
    copyable. Almost zero overhead — the only cost is a non-trivial
    destructor, so unlike a raw pointer it can't be passed in a CPU
    register:
  </p>
  __C7_UNIQUEPTR__

  <h3>Shared pointer</h3>
  <p>
    Reference-counted shared ownership; the counter hits 0 → deletion.
    The counter costs memory, and it must be updated
    <strong>atomically</strong> (thread-safety). Always create with
    <code>std::make_shared&lt;T&gt;()</code> — safer
    (exception-safety) <em>and</em> more efficient. The book proves it by
    tracing <code>operator new</code>:
  </p>
  __C7_SHAREDEXPERIMENT__
  <p>
    One allocation instead of two — also more cache-friendly thanks to
    spatial locality (control block and object share a cache line).
  </p>

  <h3>Weak pointer</h3>
  <p>
    Doesn't keep objects alive — its classic job is <strong>breaking
    reference cycles</strong> (objects sharing each other via
    <code>shared_ptr</code> never reach count 0). Unlike a dangling raw
    pointer, a weak pointer is <em>safe</em>: you must
    <code>lock()</code> it into a <code>shared_ptr</code> first, and get
    an empty pointer if the object expired:
  </p>
  __C7_WEAKPTR__
  <p>
    Ownership thinking — RAII, reference counting — improves your design
    skills even beyond C++ (Rust makes it central).
  </p>
</section>

<section id="ch7-sso">
  <h2>71 · Small object optimization</h2>
  <p>
    Containers allocate dynamically when needed — but for a few small
    elements the heap <em>hurts</em>. Most modern
    <code>std::string</code> implementations exploit that most strings are
    short: keep a small buffer <em>inside the object</em> (stack), heap
    only when it doesn't fit. A separate always-present buffer wastes
    space, so a <strong>union</strong> holds either the short buffer or
    the long-mode members — <em>small string optimization</em> (SSO) /
    small object / small buffer optimization. The book's experiment
    (libc++, 64-bit), tracking allocations through overloaded
    <code>operator new</code>:
  </p>
  __C7_SSOEXPERIMENT__
  __C7_SSOOUT__
  <p>How it works (simplified): two layouts in a union —</p>
  __C7_SSOSTRUCTS__
  <figure class="fig">
    <img src="__C7_FIG9__" alt="Union showing short and long string layouts side by side">
    <figcaption>Figure 7.9: The union of the two different layouts used for handling short strings and long strings, respectively (chapter, p. 220)</figcaption>
  </figure>
  <div class="callout">
    <b>Clever tricks like this are why you should use the standard
    library's efficient, well-tested classes before rolling your own</b> —
    but knowing how they work is important and useful anyway.
  </div>
</section>

<section id="ch7-custom">
  <h2>72 · Custom memory management</h2>
  <p>
    <code>new</code>/<code>malloc()</code> use the system's
    general-purpose allocator — hard to beat, and most programmers never
    need to customize it. Reasons to try anyway:
    <strong>debugging/diagnostics</strong> (we've done it twice already),
    <strong>sandboxing</strong> (restrict + track untrusted code), and
    <strong>performance</strong> (when your usage patterns are known and
    narrow). Remember the stack: fast because it's single-threaded and
    strictly LIFO — that's the recipe.
  </p>

  <h3>Building an arena</h3>
  <p>
    An <strong>arena</strong> (memory pool): a contiguous block plus a
    strategy for handing out and reclaiming pieces. Strategies that beat
    <code>malloc</code>: <strong>single-threaded</strong> (no locks/atomics,
    no blocking — matters for real time), <strong>fixed-size
    allocations</strong> (free lists without fragmentation),
    <strong>limited lifetime</strong> (reclaim everything at once — e.g.
    all allocations of one server request). The book's arena, based on
    Howard Hinnant's <em>short_alloc</em>:
  </p>
  __C7_ARENAHDR__
  __C7_ARENAALLOC__
  <p>
    Bump-pointer allocation with fallback to <code>::operator new</code>;
    deallocation reclaims only the <em>last</em> block (stack-like) and
    ignores the rest. Wired into a class:
  </p>
  __C7_ARENAUSER__
  <p>
    <strong>No dynamic memory</strong> for any of those Users — even
    <code>make_unique</code> routes through the class-specific
    <code>operator new</code>.
  </p>

  <h3>A custom memory allocator</h3>
  <p>
    Trap: class-specific <code>operator new</code> is <em>not</em> used
    everywhere — <code>std::make_shared</code> and
    <code>vector::reserve</code> both construct via <strong>placement
    new</strong> into their own single allocation. The fix: give the
    container a <strong>custom allocator</strong> (C++11 made this
    reasonably small — <code>std::allocator_traits</code> fills in
    defaults):
  </p>
  __C7_MINIMALALLOC__
  <p>The famous stateless <strong>Mallocator</strong> (Stephan T. Lavavej):</p>
  __C7_MALLOCATOR__
  <p>
    Stateless allocators always compare equal (memory allocated by one
    instance is deallocated by any). For a <em>stack</em> arena we need a
    <strong>stateful</strong> allocator — holding the arena reference:
  </p>
  __C7_SHORTALLOC__
  <p>
    Now standard containers can run entirely on the stack (when the data
    fits — otherwise the arena falls back to <code>operator new</code>):
  </p>
  __C7_SMALLSET__

  <h3>Using polymorphic memory allocators</h3>
  <p>
    Problem: the allocator is <strong>part of the type</strong> —
    <code>vector&lt;int, MyAlloc&gt;</code> won't bind to a
    <code>vector&lt;int&gt;&amp;</code> parameter:
  </p>
  __C7_PMRTYPEMISMATCH__
  <p>
    C++17's answer: an extra layer of indirection. All
    <code>std::pmr</code> containers use the same
    <code>std::pmr::polymorphic_allocator</code>, which dispatches to a
    <strong>memory resource</strong> — write <em>resources</em>, not
    allocators:
  </p>
  <figure class="fig">
    <img src="__C7_FIG10__" alt="vector delegates to polymorphic_allocator which delegates to a memory_resource">
    <figcaption>Figure 7.10: Allocating memory using a polymorphic_allocator (chapter, p. 232)</figcaption>
  </figure>
  __C7_PMRVICTORS__
  <p>
    Ready-made resources in <code>&lt;memory_resource&gt;</code> (all
    derive from <code>std::pmr::memory_resource</code>):
  </p>
  <ul>
    <li><code>monotonic_buffer_resource</code> — like our Arena: many short-lived objects, free everything at once (very fast);</li>
    <li><code>unsynchronized_pool_resource</code> — pools ("slabs") of fixed-size blocks, no fragmentation within a pool, one size class each (not thread-safe);</li>
    <li><code>synchronized_pool_resource</code> — the thread-safe version.</li>
  </ul>
  <p>
    Resources can be <strong>chained</strong> via an upstream resource
    (what we did with malloc fallback). Free functions provide globals:
    <code>new_delete_resource()</code>, <code>null_memory_resource()</code>
    (always throws <code>bad_alloc</code>), and
    <code>get_default_resource()</code> (settable at runtime; initially
    new_delete). The stack-buffer version of our set example:
  </p>
  __C7_PMRSET__
  <h3>Implementing a custom memory resource</h3>
  <p>
    Inherit from <code>std::pmr::memory_resource</code>, implement the
    three pure virtuals:
  </p>
  __C7_PRINTINGRESOURCE__
  <p>Tracing a <code>std::pmr::vector</code> (the book's output):</p>
  <p>
    allocate: 4<br>
    allocate: 8<br>
    deallocate: 4<br>
    deallocate: 8
  </p>
  <div class="callout warn">
    <b>Mind the lifetimes:</b> pmr containers hold <em>raw non-owning
    pointers</em> to their resource — return a
    <code>pmr::vector</code> built on a function-local resource and you
    get undefined behavior the moment you use it:
  </div>
  __C7_PMRDANGLING__
  <p>
    <b>Final advice:</b> custom allocators are tempting — but
    <em>carefully measure and analyze your memory access patterns
    first</em>. Typically only a small set of classes actually needs
    tuning. Reducing dynamic allocations or grouping objects in memory
    regions can have a dramatic effect — building fast, safe, robust
    custom memory managers is a challenge.
  </p>
</section>

<section id="ch7-takeaways">
  <h2>73 · Chapter 7 — key takeaways</h2>
  <ol>
    <li><strong>Virtual memory:</strong> processes see their own address
        space; pages swap to disk (page faults ≠ errors, but slow);
        <em>thrashing</em> = the disk doing your RAM's job — physical RAM
        is a cache for virtual memory;</li>
    <li><strong>Stack vs heap:</strong> stack = per-thread, contiguous,
        fixed size (8 MB typical on Unix, 1 MB Windows), never fragments,
        bump-pointer fast; heap = shared, arbitrary order → fragmentation
        (6 KB free ≠ one 2 KB block);</li>
    <li><strong>new = allocate + construct</strong> (delete = destruct +
        free); placement new splits the two (explicit destructor call only
        for placement-new'd objects); overload global/class
        <code>operator new/delete</code> (pairs!) for diagnostics or
        arenas;</li>
    <li><strong>Alignment:</strong> word-at-a-time access — unaligned
        spans are slow or fatal; <code>new</code>/malloc always return
        max-aligned memory for scalars; <code>alignas</code> for cache
        lines and pages (<code>align_val_t</code> since C++17);</li>
    <li><strong>Padding:</strong> member order changes size — Document
        24 → 16 bytes by putting <code>double</code> first; biggest
        alignment first, keep hot members together;</li>
    <li><strong>Ownership:</strong> everything except dynamic memory has
        a default owner; RAII ties resource lifetime to object lifetime
        (destructors must not throw);</li>
    <li><strong>Smart pointers:</strong> unique = move-only, near-zero
        overhead; shared = atomic refcount, <em>always</em>
        <code>make_shared</code> (1 allocation vs 2); weak =
        <code>lock()</code> to break cycles safely;</li>
    <li><strong>SSO:</strong> libc++ holds 22 chars in the string object
        itself (24 bytes, 0 heap) — union of short/long layouts with a
        flag in the LSB; use the library's cleverness instead of your
        own;</li>
    <li><strong>Custom memory:</strong> arenas + stateful allocators for
        known patterns (single-threaded, fixed-size, limited-lifetime);
        C++17 pmr shifts the type problem into runtime
        <code>memory_resource</code>s (monotonic/pool resources, chaining
        upstream) — but mind dangling resources, and
        <strong>measure before you customize</strong>.</li>
  </ol>
</section>

<section id="ch7-demo">
  <h2>74 · Live demo — run Chapter 7's code</h2>
  <p>
    Six presets on the sandbox's <code>g++ -std=c++20 -O1</code>. One of
    them (stack size) <strong>crashes on purpose</strong> — that's the
    experiment.
  </p>
  <div class="demo-box" data-demo="ch7">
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
    "__C7_STACKGROW__": lambda: H.block("C++", STACK_GROW),
    "__C7_STACKGROWOUT__": lambda: H.block("Output", STACK_GROW_OUT),
    "__C7_STACKSIZE__": lambda: H.block("C++ — crashes on purpose", STACK_SIZE),
    "__C7_NEWDELETE__": lambda: H.block("C++", NEW_DELETE),
    "__C7_PLACEMENT__": lambda: H.block("C++ — placement new", PLACEMENT),
    "__C7_UNINITIALIZED__": lambda: H.block("C++17 / C++20", UNINITIALIZED),
    "__C7_OPNEW__": lambda: H.block("C++ — tracing operator new/delete", OP_NEW),
    "__C7_OPNEWARRAY__": lambda: H.block("C++", OP_NEW_ARRAY),
    "__C7_CLASSOPNEW__": lambda: H.block("C++ — class-specific", CLASS_OP_NEW),
    "__C7_ALIGNOF__": lambda: H.block("C++", ALIGNOF),
    "__C7_ISALIGNED__": lambda: H.block("C++ — portable is_aligned()", IS_ALIGNED),
    "__C7_NEWALIGNED__": lambda: H.block("C++", NEW_ALIGNED),
    "__C7_TWOCHARS__": lambda: H.block("C++", TWO_CHARS),
    "__C7_ALIGNAS__": lambda: H.block("C++", ALIGNAS),
    "__C7_PAGEALIGN__": lambda: H.block("C++17 — page-aligned", PAGE_ALIGN),
    "__C7_DOCV1__": lambda: H.block("C++", DOC_V1),
    "__C7_DOCV1PAD__": lambda: H.block("C++ — with invisible padding", DOC_V1_PAD),
    "__C7_DOCV2__": lambda: H.block("C++ — version 2", DOC_V2),
    "__C7_SCOPEOWNERSHIP__": lambda: H.block("C++", SCOPE_OWNERSHIP),
    "__C7_RAIIMANUAL__": lambda: H.block("C++ — manual (leaks)", RAII_MANUAL),
    "__C7_RAIICLASS__": lambda: H.block("C++ — RAII", RAII_CLASS),
    "__C7_UNIQUEPTR__": lambda: H.block("C++", UNIQUE_PTR),
    "__C7_SHAREDEXPERIMENT__": lambda: H.block("C++ — the make_shared experiment", SHARED_EXPERIMENT),
    "__C7_WEAKPTR__": lambda: H.block("C++", WEAK_PTR),
    "__C7_SSOEXPERIMENT__": lambda: H.block("C++ — allocation tracking", SSO_EXPERIMENT),
    "__C7_SSOOUT__": lambda: H.block("Output — libc++ (author's machine)", SSO_OUT),
    "__C7_SSOSTRUCTS__": lambda: H.block("C++ — simplified libc++ layout", SSO_STRUCTS),
    "__C7_ARENAHDR__": lambda: H.block("C++ — the arena", ARENA_HDR),
    "__C7_ARENAALLOC__": lambda: H.block("C++ — bump allocate / stack-like reclaim", ARENA_ALLOC),
    "__C7_ARENAUSER__": lambda: H.block("C++ — User on the arena", ARENA_USER),
    "__C7_MINIMALALLOC__": lambda: H.block("C++11 — minimal allocator", MINIMAL_ALLOC),
    "__C7_MALLOCATOR__": lambda: H.block("C++ — the Mallocator", MALLOCATOR),
    "__C7_SHORTALLOC__": lambda: H.block("C++ — stateful arena allocator", SHORTALLOC),
    "__C7_SMALLSET__": lambda: H.block("C++ — set on the stack", SMALL_SET),
    "__C7_PMRTYPEMISMATCH__": lambda: H.block("C++ — the type problem", PMR_TYPE_MISMATCH),
    "__C7_PMRVICTORS__": lambda: H.block("C++17 — std::pmr", PMR_VECTORS),
    "__C7_PMRSET__": lambda: H.block("C++17 — monotonic buffer + pmr::set", PMR_SET),
    "__C7_PRINTINGRESOURCE__": lambda: H.block("C++17 — custom memory resource", PRINTING_RESOURCE),
    "__C7_PMRDANGLING__": lambda: H.block("C++ — dangling resource (UB!)", PMR_DANGLING),
    **{f"__C7_FIG{i}__": (lambda i=i: FIG7[i]) for i in range(1, 11)},
}


def build_ch7_body() -> str:
    """Assemble the chapter-7 HTML with all listings/figures embedded."""
    body = CH7_BODY
    for ph, fn in REPLACEMENTS.items():
        body = body.replace(ph, fn())
    return body
