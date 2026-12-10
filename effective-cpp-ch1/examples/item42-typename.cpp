// Item 42 - Understand the two meanings of "typename".
#include <iostream>
#include <list>
#include <string>
#include <vector>

template<typename C>                  // "class C" would mean exactly the same
void print2nd(const C& container) {
    if (container.size() >= 2) {
        typename C::const_iterator iter(container.begin());  // typename REQUIRED:
        ++iter;                                              // nested dependent
        int value = *iter;                                   // type name
        std::cout << "    second element = " << value << "\n";
    }
}
template<typename IterT>
void workWithIterator(IterT iter) {
    typedef typename std::iterator_traits<IterT>::value_type value_type;
    value_type temp(*iter);           // local copy of the pointee's type
    std::cout << "    pointee type copied; value = " << temp << "\n";
}

template<typename T>
class Base {
public:
    class Nested {                    // nested class inside a class template
    public:
        explicit Nested(int v) : v_(v) {}
        int v() const { return v_; }
    private:
        int v_;
    };
};
template<typename T>
class Derived: public Base<T>::Nested {          // base list: typename FORBIDDEN
public:
    explicit Derived(int x)
        : Base<T>::Nested(x)                     // mem-init list: typename FORBIDDEN
    {
        typename Base<T>::Nested temp(x + 1);    // elsewhere: typename REQUIRED
        std::cout << "    base part=" << this->v() << ", temp=" << temp.v() << "\n";
    }
};

int main() {
    std::vector<int> v{1, 2, 3};
    std::list<int>   l{7, 8};
    std::cout << "typename marks nested dependent TYPE names:\n";
    print2nd(v); print2nd(l);
    workWithIterator(v.begin());
    std::cout << "but never in a base-class list or mem-init list:\n";
    Derived<double> d(5);
    std::cout << "in a template parameter list, class and typename are synonyms.\n";
}
