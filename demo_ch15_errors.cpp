// Compile-time error demonstrations for Chapter 15 (select with -DCASE_...).
#include <array>
#include <fstream>
#include <future>
#include <memory>
#include <optional>
#include <string>
#include <thread>
#include <utility>
#include <vector>

#ifdef CASE_COPY_UNIQUE_PTR
void test()
{
    std::unique_ptr<int> p = std::make_unique<int>(42);
    std::vector<std::unique_ptr<int>> coll;
    coll.push_back(p);              // ERROR: copying unique_ptr is disabled
}
#endif

#ifdef CASE_COPY_OSTREAM
void test(std::ostream& os)
{
    std::ofstream f{"ch15.tmp"};
    os << f;                        // ERROR: IOStreams are not copyable
}
#endif

#ifdef CASE_COPY_JTHREAD
void test()
{
    std::jthread t{[] {}};
    std::jthread t2{t};             // ERROR: std::jthread is move-only
}
#endif

#ifdef CASE_CONST_OPTIONAL_MOVEONLY
void test()
{
    const std::optional<std::unique_ptr<int>> opt{std::make_unique<int>(7)};
    std::unique_ptr<int> p = *std::move(opt);  // ERROR: const&& -> const unique_ptr&& (cannot move)
}
#endif
