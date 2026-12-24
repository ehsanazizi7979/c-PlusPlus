// Compile-time error demonstrations for Chapter 13 (select with -DCASE_...).
#include <utility>
#include <vector>

class MoveOnly {
public:
    MoveOnly() = default;
    MoveOnly(const MoveOnly&) = delete;
    MoveOnly& operator=(const MoveOnly&) = delete;
    MoveOnly(MoveOnly&&) noexcept = default;
    MoveOnly& operator=(MoveOnly&&) noexcept = default;
};

static void sinkByValue(MoveOnly) {}

#ifdef CASE_COPY_MOVEONLY
void test()
{
    MoveOnly mo;
    MoveOnly copy{mo};           // ERROR: copy constructor is deleted
}
#endif

#ifdef CASE_INITIALIZER_LIST
void test()
{
    // std::initializer_list<> elements are const and would need copying
    std::vector<MoveOnly> coll{MoveOnly{}, MoveOnly{}};   // ERROR
}
#endif

#ifdef CASE_BY_VALUE_ITERATION
void test()
{
    std::vector<MoveOnly> coll;
    coll.push_back(MoveOnly{});
    for (auto elem : coll) {     // ERROR: copying move-only element
        (void)elem;
    }
}
#endif

#ifdef CASE_SINK_LVALUE
void test()
{
    MoveOnly mo;
    sinkByValue(mo);             // ERROR: cannot copy into by-value sink
}
#endif
