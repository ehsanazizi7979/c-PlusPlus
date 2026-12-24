// Compile-time error demonstrations for Chapter 6 (select with -DCASE_...).
#include <memory>
#include <utility>

class SharedIntBroken {
    std::shared_ptr<int> sp;
public:
    explicit SharedIntBroken(int v) : sp{std::make_shared<int>(v)} {}
    SharedIntBroken(const SharedIntBroken&) = default;
    SharedIntBroken& operator=(const SharedIntBroken&) = default;
    SharedIntBroken(SharedIntBroken&&) = delete;          // book's pitfall: never =delete moves
    SharedIntBroken& operator=(SharedIntBroken&&) = delete;
};

class SharedIntNoDefaultedCopy {   // forgot to =default copy after declaring moves
    std::shared_ptr<int> sp;
public:
    explicit SharedIntNoDefaultedCopy(int v) : sp{std::make_shared<int>(v)} {}
    SharedIntNoDefaultedCopy(SharedIntNoDefaultedCopy&&) = default;
    SharedIntNoDefaultedCopy& operator=(SharedIntNoDefaultedCopy&&) = default;
};

#ifdef CASE_DELETED_MOVE
void test()
{
    SharedIntBroken si{42};
    SharedIntBroken other{std::move(si)};  // ERROR: explicitly deleted move ctor
}
#endif

#ifdef CASE_COPY_DISABLED_BY_MOVE
void test()
{
    SharedIntNoDefaultedCopy si{42};
    SharedIntNoDefaultedCopy copy{si};     // ERROR: copy deleted by user-declared move ops
}
#endif
