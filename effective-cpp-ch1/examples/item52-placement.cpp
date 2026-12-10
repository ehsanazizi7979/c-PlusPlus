// Item 52 - Write placement delete if you write placement new.
#include <iostream>
#include <new>
#include <ostream>
#include <stdexcept>

static int liveBlocks = 0;

class StandardNewDeleteForms {          // the three standard form pairs
public:
    static void* operator new(std::size_t s) { return ::operator new(s); }
    static void operator delete(void* p) noexcept { ::operator delete(p); }
    static void* operator new(std::size_t s, void* ptr) noexcept { return ::operator new(s, ptr); }
    static void operator delete(void* p, void*) noexcept { ::operator delete(p); }
    static void* operator new(std::size_t s, const std::nothrow_t& nt) noexcept { return ::operator new(s, nt); }
    static void operator delete(void* p, const std::nothrow_t&) noexcept { ::operator delete(p); }
};

class Widget : public StandardNewDeleteForms {
public:
    using StandardNewDeleteForms::operator new;      // don't hide the standard
    using StandardNewDeleteForms::operator delete;   // forms (Item 33 hiding!)
    explicit Widget(bool ctorThrows) {
        if (ctorThrows) throw std::runtime_error("ctor failed");
        std::cout << "    [Widget ctor ok]\n";
    }
    static void* operator new(std::size_t s, std::ostream& os) {
        os << "    [placement new] logging allocation\n";
        ++liveBlocks;
        return ::operator new(s);
    }
    static void operator delete(void* p, std::ostream& os) noexcept {
        os << "    [placement delete] ctor threw: undoing the allocation\n";
        --liveBlocks;
        ::operator delete(p);
    }
    static void normalDelete(void* p) noexcept {                   // normal class form
        std::cout << "    [normal class delete]\n";
        --liveBlocks;
        ::operator delete(p);
    }
    static void operator delete(void* p) noexcept { normalDelete(p); }
    static void operator delete(void* p, std::size_t) noexcept { normalDelete(p); }
    static void* operator new(std::size_t s) {
        std::cout << "    [normal class new]\n";
        ++liveBlocks;
        return ::operator new(s);
    }
};

int main() {
    std::cout << "ctor throws after placement new:\n";
    try { Widget* pw = new (std::cout) Widget(true); (void)pw; }
    catch (const std::exception& e) {
        std::cout << "    caught: " << e.what() << " (runtime called the matching\n"
                     "    placement delete; live blocks = " << liveBlocks << ")\n";
    }
    std::cout << "ordinary lifetime uses the NORMAL delete, never placement:\n";
    Widget* pw2 = new (std::cout) Widget(false);
    delete pw2;                          // normal operator delete only
    std::cout << "live blocks at end: " << liveBlocks
              << "  (placement delete exists solely for ctor-throw rollback)\n";
    std::cout << "declaring only placement new in a class hides the normal form;\n"
                 "inherit StandardNewDeleteForms + using declarations to keep both.\n";
}
