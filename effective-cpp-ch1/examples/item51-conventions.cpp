// Item 51 - Adhere to convention when writing new and delete.
#include <cstddef>
#include <cstdlib>
#include <iostream>
#include <new>

class Base {
public:
    virtual ~Base() = default;
    static void* operator new(std::size_t size) {
        if (size != sizeof(Base))                 // wrong size (incl. 0, derived,
            return ::operator new(size);          // arrays): forward to standard
        while (true) {                            // Item 51's infinite loop
            if (void* p = std::malloc(sizeof(Base))) {
                std::cout << "    [Base::new] served sizeof(Base) request\n";
                return p;
            }
            std::new_handler h = std::set_new_handler(nullptr);
            std::set_new_handler(h);
            if (h) h();
            else throw std::bad_alloc();
        }
    }
    static void operator delete(void* p, std::size_t size) noexcept {
        if (p == nullptr) { std::cout << "    [Base::delete] null: no-op\n"; return; }
        if (size != sizeof(Base)) { ::operator delete(p); 
            std::cout << "    [Base::delete] wrong size forwarded\n"; return; }
        std::cout << "    [Base::delete] block released\n";
        std::free(p);
    }
private:
    double data[2] = {0, 0};
};
class Derived : public Base {                     // inherits Base's operator new
private:
    double more[4] = {0, 0, 0, 0};
};

int main() {
    std::cout << "conformant operator new: loop + new-handler + zero-byte care;\n"
                 "class versions forward 'wrong' sizes:\n";
    Base* b = new Base;                           // sizeof(Base): class manager
    delete b;
    std::cout << "derived object through inherited operator new:\n";
    Derived* d = new Derived;                     // size != sizeof(Base) -> forward
    delete d;                                     // delete forwards too
    std::cout << "zero-byte request still yields a legitimate pointer:\n";
    void* p0 = Base::operator new(0);             // forwarded; never null
    std::cout << "    p0 = " << (p0 ? "valid" : "null") << "\n";
    Base::operator delete(p0, 0);
    std::cout << "deleting null must always be safe:\n";
    Base::operator delete(nullptr, sizeof(Base));
    std::cout << "operator delete: null-check first, forward wrong sizes;\n"
                 "missing virtual dtors can even make the size argument lie.\n";
}
