// Compile-time error demonstrations for the book's front-matter conventions (select -DCASE_...).
#include <initializer_list>
#include <memory>
#include <vector>

#ifdef CASE_NARROWING_BRACE_INIT
// Book p. xvi: brace initialization detects narrowing errors
void test()
{
    int i{42.3};                  // ERROR: narrowing conversion from double to int
}
#endif

#ifdef CASE_NARROWING_LIST_INIT
// Book p. xvi: narrowing inside container brace initialization
void test()
{
    std::vector<int> v{1, 2, 3.5}; // ERROR: narrowing conversion in list-initialization
}
#endif

#ifdef CASE_ERROR_COMMENT_MEANS_COMPILE_ERROR
// Book p. xvii: "// ERROR" marks code that must NOT compile
void test()
{
    auto p = std::make_unique<int>(42);
    auto q{p};                     // ERROR: copy constructor of unique_ptr is deleted
}
#endif
