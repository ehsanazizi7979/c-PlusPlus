// Compile-time error demonstrations for Chapter 14 (select with -DCASE_...).
#include <algorithm>
#include <iterator>
#include <memory>
#include <vector>

class MoveOnly {
public:
    MoveOnly() = default;
    MoveOnly(const MoveOnly&) = delete;
    MoveOnly& operator=(const MoveOnly&) = delete;
    MoveOnly(MoveOnly&&) noexcept = default;
    MoveOnly& operator=(MoveOnly&&) noexcept = default;
};

#ifdef CASE_COPY_MOVEONLY
// std::copy() copies -> cannot work for move-only elements (use std::move() algorithm)
void test()
{
    std::vector<MoveOnly> src(2), dst(2);
    std::copy(src.begin(), src.end(), dst.begin());   // ERROR: deleted copy ctor
}
#endif

#ifdef CASE_CTOR_WITHOUT_MOVE_ITER
// Constructing from plain iterators copies -> needs std::make_move_iterator
void test()
{
    std::vector<MoveOnly> src(2);
    std::vector<MoveOnly> dst{src.begin(), src.end()}; // ERROR: deleted copy ctor
}
#endif

#ifdef CASE_MOVE_BACKWARD_BACKINSERTER
// std::move_backward needs bidirectional output iterators, not back_inserter
void test()
{
    std::vector<std::unique_ptr<int>> src;
    src.push_back(std::make_unique<int>(1));
    std::vector<std::unique_ptr<int>> dst;
    std::move_backward(src.begin(), src.end(), std::back_inserter(dst));  // ERROR
}
#endif
