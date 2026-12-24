// Compile-time error demonstrations for Chapter 4 (select with -DCASE_...).
#include <string>
#include <utility>

class PersonNonConstRef {
    std::string first, last;
public:
    PersonNonConstRef(std::string& f, std::string& l)
        : first{std::move(f)}, last{std::move(l)} {}
};

class PersonRRef {
    std::string first, last;
public:
    PersonRRef(std::string&& f, std::string&& l)
        : first{std::move(f)}, last{std::move(l)} {}
};

class GeoObj {
protected:
    std::string name;
    GeoObj(std::string n) : name{std::move(n)} {}
public:
    virtual ~GeoObj() = default;
protected:
    GeoObj(const GeoObj&) = default;
    GeoObj(GeoObj&&) = default;
    GeoObj& operator=(const GeoObj&) = delete;   // avoid slicing
    GeoObj& operator=(GeoObj&&) = delete;
};
class Circle : public GeoObj {
public:
    Circle() : GeoObj{"circle"} {}
};

#ifdef CASE_NONCONST_LREF
void test()
{
    PersonNonConstRef p{"Ben", "Cook"};  // ERROR: non-const T& cannot bind to temporaries
}
#endif

#ifdef CASE_RREF_LVALUE
void test()
{
    std::string name1{"Jane"}, name2{"White"};
    PersonRRef p{name1, name2};          // ERROR: T&& cannot bind to named lvalues
}
#endif

#ifdef CASE_SLICING_ASSIGN
void test()
{
    Circle c1, c2;
    GeoObj& geoRef{c1};
    geoRef = c2;                         // ERROR: base assignment deleted to prevent slicing
}
#endif
