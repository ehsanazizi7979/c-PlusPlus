// demo/14_smart_pointers.cpp — Chapter 7's memory story made runnable: a Simple
// object whose constructor/destructor announce themselves, then the same ownership
// patterns the chapter teaches: unique_ptr (sole ownership), shared_ptr (reference
// counting beats double deletion), and weak_ptr (observe without owning).
#include <iostream>
#include <memory>
#include <string>
#include <vector>

class Simple {
public:
    explicit Simple(std::string name) : m_name{std::move(name)} {
        std::cout << "  [" << m_name << "] constructor called!\n";
    }
    ~Simple() { std::cout << "  [" << m_name << "] destructor called!\n"; }
    void go() const { std::cout << "  [" << m_name << "] go()\n"; }
private:
    std::string m_name;
};

// leaky() from the book: memory is never released. (Not called here!)
// void leaky() { Simple* p { new Simple{"leaked"} }; p->go(); }

void notLeaky() {
    std::cout << "unique_ptr: sole ownership, freed at scope exit:\n";
    auto mySimpleSmartPtr { std::make_unique<Simple>("unique") };
    mySimpleSmartPtr->go();
}   // <-- Simple "unique" destroyed here automatically

void sharedOwnership() {
    std::cout << "\nshared_ptr: two owners, one free (no double deletion):\n";
    auto smartPtr1 { std::make_shared<Simple>("shared") };
    auto smartPtr2 { smartPtr1 };   // make a copy of the pointer
    std::cout << "  use count: " << smartPtr1.use_count() << "\n";
    smartPtr1->go();
}   // <-- destroyed exactly once, by the last owner

void weakObservation() {
    std::cout << "\nweak_ptr: observe without owning:\n";
    std::weak_ptr<Simple> weakSimple;
    {
        auto sharedSimple { std::make_shared<Simple>("observed") };
        weakSimple = sharedSimple;
        if (auto resource { weakSimple.lock() }) {
            std::cout << "  Resource still alive.\n";
            resource->go();
        }
    }   // <-- "observed" destroyed here
    if (auto resource { weakSimple.lock() }) {
        std::cout << "  Resource still alive.\n";
    } else {
        std::cout << "  Resource has been freed!\n";
    }
}

int main() {
    notLeaky();
    sharedOwnership();
    weakObservation();
    std::cout << "\nEverything cleaned up: no delete anywhere in this program.\n";
    return 0;
}
