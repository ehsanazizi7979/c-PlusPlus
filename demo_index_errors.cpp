// Compile-time error demonstrations tied to index entries (select with -DCASE_...).
#include <initializer_list>
#include <memory>
#include <string>
#include <type_traits>
#include <utility>
#include <vector>

struct MoveOnly {
    MoveOnly() = default;
    MoveOnly(const MoveOnly&) = delete;
    MoveOnly& operator=(const MoveOnly&) = delete;
    MoveOnly(MoveOnly&&) noexcept = default;
    MoveOnly& operator=(MoveOnly&&) noexcept = default;
};

#ifdef CASE_CONST_MOVE_STILL_COPIES
// Index: "const" / "std::move()" (p. 22): std::move on const yields const&& -> copies
void test()
{
    const std::string cs{"constant"};
    std::string dst{std::move(cs)};   // OK only if copyable; does NOT move
    static_assert(std::is_same_v<decltype(std::move(cs)), const std::string&&>);
    const MoveOnly cmo;
    MoveOnly dst2{std::move(cmo)};    // ERROR: const MoveOnly&& -> copy deleted
}
#endif

#ifdef CASE_INITIALIZER_LIST_MOVEONLY
// Index: "initializer_list<>" / "move-only types" (p. 196)
void test()
{
    std::vector<MoveOnly> coll{MoveOnly{}, MoveOnly{}};  // ERROR: initializer_list elements are const
}
#endif

#ifdef CASE_STD_MOVE_ONE_ARG
// Index: "std::move()" (p. 27) vs. "move() algorithm" (p. 201)
void test()
{
    std::vector<int> a{1, 2}, b(2);
    std::move(a.begin(), a.end(), b.begin(), b.end());   // ERROR: no 4-iterator std::move
}
#endif
