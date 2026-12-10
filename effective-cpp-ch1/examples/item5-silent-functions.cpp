// Item 5 - Know what functions C++ silently writes and calls.
#include <iostream>
#include <string>
#include <type_traits>

class Empty {};   // compilers silently declare: default ctor, copy ctor,
                  // copy assignment operator, destructor (all public+inline)

template<typename T>
class NamedObject {
public:
    NamedObject(const std::string& name, const T& value)
        : nameValue(name), objectValue(value) {}
private:
    std::string nameValue;   // copy ctor: string's copy ctor runs
    T objectValue;           // built-in T: bits are copied
};

template<typename T>
class NamedObjectRef {
public:
    NamedObjectRef(std::string& name, const T& value)
        : nameValue(name), objectValue(value) {}
private:
    std::string& nameValue;  // a reference member...
    const T objectValue;     // ...and a const member
};

int main() {
    Empty e1;          // generated default ctor
    Empty e2(e1);      // generated copy ctor
    e2 = e1;           // generated copy assignment operator

    NamedObject<int> no1("Smallest Prime Number", 2);
    NamedObject<int> no2(no1);   // generated copy ctor: memberwise
    no2 = no1;                   // generated operator=: memberwise, legal here

    std::string newDog("Persephone"), oldDog("Satch");
    NamedObjectRef<int> p(newDog, 2), s(oldDog, 36);
    // p = s;   // ERROR: compilers refuse to generate operator= for
                // classes with reference or const members

    std::cout << std::boolalpha;
    std::cout << "NamedObject<int>    copy-assignable? "
              << std::is_copy_assignable<NamedObject<int>>::value << "\n";
    std::cout << "NamedObjectRef<int> copy-assignable? "
              << std::is_copy_assignable<NamedObjectRef<int>>::value
              << "   (ref/const members => no implicit operator=)\n";
    std::cout << "NamedObjectRef<int> copy-constructible? "
              << std::is_copy_constructible<NamedObjectRef<int>>::value
              << "   (binding refs in a copy is fine)\n";
}
