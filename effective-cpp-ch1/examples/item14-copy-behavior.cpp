// Item 14 - Think carefully about copying behavior in resource-managing classes.
#include <iostream>
#include <memory>
#include <type_traits>

struct Mutex {                      // stand-in for a C API mutex
    int id;
    explicit Mutex(int i) : id(i) {}
};
void lock(Mutex* pm)   { std::cout << "    [api] lock(mutex#" << pm->id << ")\n"; }
void unlock(Mutex* pm) { std::cout << "    [api] unlock(mutex#" << pm->id << ")\n"; }

class Uncopyable {                  // Item 6's base class
protected:
    Uncopyable() {}
    ~Uncopyable() {}
private:
    Uncopyable(const Uncopyable&);
    Uncopyable& operator=(const Uncopyable&);
};

class Lock : private Uncopyable {   // policy 1: prohibit copying
public:
    explicit Lock(Mutex* pm) : mutexPtr(pm) { lock(mutexPtr); }
    ~Lock() { unlock(mutexPtr); }
private:
    Mutex* mutexPtr;
};

class RCLock {                      // policy 2: reference-count the resource
public:
    explicit RCLock(Mutex* pm)
        : mutexPtr(pm, unlock)      // shared_ptr with unlock as the DELETER
    { lock(mutexPtr.get()); }       // no destructor needed: the shared_ptr
    int count() const { return (int)mutexPtr.use_count(); }  // releases via unlock
private:
    std::shared_ptr<Mutex> mutexPtr;
};

int main() {
    Mutex m(1);
    std::cout << "policy 1 - copying prohibited:\n";
    { Lock ml(&m); }
    std::cout << "    Lock copy-constructible? " << std::boolalpha
              << std::is_copy_constructible<Lock>::value << "\n";

    std::cout << "policy 2 - copies share the lock until the last one dies:\n";
    {
        RCLock l1(&m);
        std::cout << "    refs=" << l1.count() << "\n";
        { RCLock l2(l1);
          std::cout << "    refs=" << l2.count() << " (copy increments)\n"; }
        std::cout << "    refs=" << l1.count() << " (copy destroyed)\n";
    }
    std::cout << "    ...and unlock happened exactly once, via the deleter.\n";
    std::cout << "other policies: deep-copy the resource, or transfer ownership\n"
                 "(auto_ptr-style); the resource decides what 'copy' means.\n";
}
