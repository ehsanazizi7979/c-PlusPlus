// Compile-time error demonstrations for Chapter 3 (select with -DCASE_...).
#include <utility>
#include <vector>

class MoveOnly {
    int x;
public:
    MoveOnly(int v) : x(v) {}
    MoveOnly(const MoveOnly&) = delete;
    MoveOnly& operator=(const MoveOnly&) = delete;
    MoveOnly(MoveOnly&&) = default;
    MoveOnly& operator=(MoveOnly&&) = default;
};

class NoMove {
    int x;
public:
    NoMove(int v) : x(v) {}
    NoMove(const NoMove&) = default;
    NoMove& operator=(const NoMove&) = default;
    NoMove(NoMove&&) = delete;
    NoMove& operator=(NoMove&&) = delete;
};

#ifdef CASE_COPY_MOVEONLY
void test()
{
    std::vector<MoveOnly> coll;
    MoveOnly m{42};
    coll.push_back(m);             // ERROR: copy constructor is deleted
}
#endif

#ifdef CASE_DELETED_MOVE
void test()
{
    std::vector<NoMove> coll;
    NoMove n{42};
    coll.push_back(std::move(n));  // ERROR: explicitly deleted move constructor
}
#endif
