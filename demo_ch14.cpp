// Chapter 14 live demo: Moving Algorithms and Iterators
// Compile: g++ -std=c++20 -O0 demo_ch14.cpp -o demo_ch14
#include <algorithm>
#include <cassert>
#include <iostream>
#include <iterator>
#include <list>
#include <string>
#include <vector>

/* ---- Email from lib/email.hpp: shows explicit moved-from state ---- */
class Email {
    std::string value;
    bool movedFrom{false};
public:
    Email(const std::string& val) : value{val} {
        assert(value.find('@') != std::string::npos);
    }
    Email(const char* val) : Email{std::string{val}} {}
    Email(const Email&) = default;
    Email& operator=(const Email&) = default;
    Email(Email&& e) noexcept : value{std::move(e.value)}, movedFrom{e.movedFrom} {
        e.movedFrom = true;
    }
    Email& operator=(Email&& e) noexcept {
        value = std::move(e.value);
        movedFrom = e.movedFrom;
        e.movedFrom = true;
        return *this;
    }
    std::string getValue() const { assert(!movedFrom); return value; }
    friend std::ostream& operator<<(std::ostream& strm, const Email& e) {
        return strm << (e.movedFrom ? "MOVED-FROM" : e.value);
    }
};

template <typename T>
static void print(const std::string& name, const T& coll)
{
    std::cout << "  " << name << " (" << coll.size() << " elems):";
    for (const auto& elem : coll) std::cout << " '" << elem << "'";
    std::cout << '\n';
}

int main()
{
    std::cout << "=== Chapter 14 live demo: Moving Algorithms and Iterators ===\n\n";

    std::cout << "[14.1] std::move() algorithm (list -> resized vector) and std::move_backward():\n";
    std::list<std::string> coll1{"love", "is", "all", "you", "need"};
    std::vector<std::string> coll2(coll1.size());       // must already have enough elements
    print("coll1 before", coll1);
    print("coll2 before", coll2);
    std::move(coll1.begin(), coll1.end(), coll2.begin());  // 3-iterator overload of std::move
    print("coll1 after move()", coll1);
    print("coll2 after move()", coll2);
    std::move_backward(coll2.begin(), coll2.begin() + 3, coll2.end());
    print("coll2 after move_backward()", coll2);
    std::cout << "  (source elements are valid but unspecified; sizes never change)\n";

    std::cout << "\n[14.2] Removing algorithms: std::remove() moves non-removed values forward:\n";
    std::vector<int> nums{1, 2, 3, 4, 5, 4, 3, 2, 1};
    auto newEnd = std::remove(nums.begin(), nums.end(), 2);
    std::cout << "  sequence: ";
    for (int n : nums) std::cout << n << ' ';
    std::cout << "\n  newEnd index = " << (newEnd - nums.begin())
              << " (physical size still " << nums.size() << ")\n";
    nums.erase(newEnd, nums.end());       // the usual erase-remove idiom
    std::cout << "  after erase: ";
    for (int n : nums) std::cout << n << ' ';
    std::cout << '\n';

    std::cout << "  std::remove_if() with Email (moved-from state visible):\n";
    std::vector<Email> emails{"tom@domain.de", "jill@company.com",
                              "sarah@domain.de", "hana@company.com"};
    auto emailEnd = std::remove_if(emails.begin(), emails.end(),
        [](const Email& e) {
            auto val = e.getValue();
            return val.size() > 2 && val.substr(val.size() - 3) == ".de";
        });
    std::cout << "  remaining elements:";
    for (auto pos = emails.begin(); pos != emailEnd; ++pos) std::cout << " '" << *pos << "'";
    std::cout << "\n  all elements:     ";
    for (const auto& e : emails) std::cout << " '" << e << "'";
    std::cout << '\n';

    std::cout << "\n[14.3.1] std::for_each() with move iterators (each element accessed once):\n";
    std::vector<Email> fe{"don't@x.com", "vote@x.com", "for@x.com", "liars@x.com"};
    std::cout << "  before:";
    for (const auto& e : fe) std::cout << " '" << e << "'";
    std::cout << '\n';
    std::for_each(std::move_iterator{fe.begin()},    // C++17 CTAD
                  std::move_iterator{fe.end()},
                  [](auto&& elem) {
                      if (elem.getValue().size() != 11) {   // move only short ones
                          Email target{std::move(elem)};    // takes ownership
                          std::cout << "    moved: " << target << '\n';
                      }
                  });
    std::cout << "  after: ";
    for (const auto& e : fe) std::cout << " '" << e << "'";
    std::cout << '\n';

    std::cout << "\n[14.3.2] Move iterators in container constructors (list -> vector):\n";
    std::list<Email> src{"don't@x.com", "vote@x.com", "for@x.com", "liars@x.com"};
    std::vector<Email> vec{std::make_move_iterator(src.begin()),
                           std::make_move_iterator(src.end())};
    print("src after", src);
    print("vec      ", vec);

    std::cout << "\nAll calls completed successfully.\n";
}
