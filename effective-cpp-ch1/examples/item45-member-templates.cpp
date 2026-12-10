// Item 45 - Use member function templates to accept "all compatible types."
#include <iostream>

class Top { };
class Middle : public Top { };
class Bottom : public Middle { };

template<typename T>
class SmartPtr {
public:
    explicit SmartPtr(T* realPtr) : heldPtr(realPtr) {}
    SmartPtr(const SmartPtr& other) : heldPtr(other.heldPtr) { ++logCopy; }   // normal copy ctor
    template<typename U>                          // generalized copy constructor:
    SmartPtr(const SmartPtr<U>& other)            // compiles only if U* -> T* converts
        : heldPtr(other.get()) { ++logGen; }
    T* get() const { return heldPtr; }
    static int logCopy, logGen;         // public counters for the demo
private:
    T* heldPtr;
};
template<typename T> int SmartPtr<T>::logCopy = 0;
template<typename T> int SmartPtr<T>::logGen  = 0;

int main() {
    SmartPtr<Middle> pm(new Middle);
    SmartPtr<Top>    pt = pm;                 // SmartPtr<Middle> => SmartPtr<Top>
    SmartPtr<const Top> pct = pt;             // => SmartPtr<const Top>
    SmartPtr<Top>    pt2(pt);                 // same type: normal copy ctor
    std::cout << "generalized copy ctor calls : Top=" << SmartPtr<Top>::logGen
              << " Middle=" << SmartPtr<Middle>::logGen
              << " constTop=" << SmartPtr<const Top>::logGen << "\n";
    std::cout << "normal copy ctor calls      : " << SmartPtr<Top>::logCopy << "\n";
    std::cout << "conversions mirror built-in pointers (derived->base, ->const);\n"
                 "SmartPtr<Bottom> from SmartPtr<Top> or SmartPtr<int> from\n"
                 "SmartPtr<double> still fail to compile: the member init list\n"
                 "heldPtr(other.get()) only compiles for compatible U* -> T*.\n"
                 "Member templates don't suppress generated copy ops: declare the\n"
                 "normal copy ctor / operator= too when you must control copying.\n";
    (void)pct; (void)pt2;
}
