// Item 6 - Explicitly disallow compiler-generated functions you do not want.
#include <iostream>
#include <type_traits>

class Uncopyable {           // Meyers' base-class trick
protected:
    Uncopyable() {}          // allow construction and destruction
    ~Uncopyable() {}         // of derived objects...
private:
    Uncopyable(const Uncopyable&);              // ...but prevent copying:
    Uncopyable& operator=(const Uncopyable&);   // declared, never defined
};

class HomeForSale : private Uncopyable {
public:
    int price() const { return 42; }
    // no copy ctor / operator= declared here at all
};

class ModernNoCopy {         // C++11 says the same thing in one word
public:
    ModernNoCopy() = default;
    ModernNoCopy(const ModernNoCopy&) = delete;
    ModernNoCopy& operator=(const ModernNoCopy&) = delete;
};

int main() {
    HomeForSale h1;          // ordinary use: fine
    // HomeForSale h2(h1);   // compile error: base copy ctor inaccessible
    // h1 = h2;              // compile error: base operator= inaccessible
    // (pre-C++11 variant: if a member/friend still calls them -> link error,
    //  because the private functions are deliberately never defined)

    ModernNoCopy m1;
    // ModernNoCopy m2(m1);  // compile error: deleted function

    std::cout << std::boolalpha;
    std::cout << "HomeForSale   copy-constructible? "
              << std::is_copy_constructible<HomeForSale>::value
              << ", copy-assignable? "
              << std::is_copy_assignable<HomeForSale>::value << "\n";
    std::cout << "ModernNoCopy  copy-constructible? "
              << std::is_copy_constructible<ModernNoCopy>::value
              << ", copy-assignable? "
              << std::is_copy_assignable<ModernNoCopy>::value << "\n";
    std::cout << "normal use still works: price = " << h1.price() << "\n";
}
