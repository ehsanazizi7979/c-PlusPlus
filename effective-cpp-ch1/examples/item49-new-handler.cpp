// Item 49 - Understand the behavior of the new-handler.
#include <cstdlib>
#include <iostream>
#include <new>

static int g_forceFail = 0;                 // simulates operator new exhaustion

void* operator new(std::size_t size) {      // Item 51's loop, made visible
    while (true) {
        if (g_forceFail == 0) {
            if (void* p = std::malloc(size ? size : 1)) return p;
        } else {
            --g_forceFail;                  // this attempt "fails"
        }
        std::new_handler h = std::set_new_handler(nullptr);   // query (no direct
        std::set_new_handler(h);                              // access exists)
        if (h) h();                         // handler must help, switch, quit...
        else throw std::bad_alloc();        // ...or we throw
    }
}
void operator delete(void* p) noexcept { std::free(p); }
void operator delete(void* p, std::size_t) noexcept { std::free(p); }

int handlerCalls = 0;
void makeMemoryAvailable() {                // option 1: make more memory available
    ++handlerCalls;
    std::cout << "    [new-handler] releasing reserve; operator new may retry\n";
    g_forceFail = 0;
}
void widgetHandler() {
    std::cout << "    [Widget's new-handler] class-specific reaction\n";
    g_forceFail = 0;
}

template<typename T>                        // mixin (CRTP): per-class handlers
class NewHandlerSupport {
public:
    static std::new_handler set_new_handler(std::new_handler p) noexcept {
        std::new_handler old = currentHandler; currentHandler = p; return old;
    }
    static void* operator new(std::size_t size) {
        NewHandlerHolder h(std::set_new_handler(currentHandler));
        return ::operator new(size);        // global handler restored by h's dtor
    }
    static void operator delete(void* p, std::size_t) { ::operator delete(p); }
private:
    struct NewHandlerHolder {               // RAII for the global new-handler
        explicit NewHandlerHolder(std::new_handler nh) : handler(nh) {}
        ~NewHandlerHolder() { std::set_new_handler(handler); }
        std::new_handler handler;
    };
    static std::new_handler currentHandler;
};
template<typename T> std::new_handler NewHandlerSupport<T>::currentHandler = nullptr;

class Widget : public NewHandlerSupport<Widget> {
public:
    Widget() { std::cout << "    [Widget ctor]\n"; }
};

int main() {
    std::cout << "global handler runs until allocation succeeds:\n";
    std::set_new_handler(makeMemoryAvailable);
    g_forceFail = 1;
    int* p = static_cast<int*>(::operator new(sizeof(int)));  // direct call:
    *p = 7;                                                   // cannot be elided
    std::cout << "    handler calls: " << handlerCalls << ", got int " << *p << "\n";
    ::operator delete(p);

    std::cout << "class-specific handler (mixin), global one restored after:\n";
    Widget::set_new_handler(widgetHandler);
    g_forceFail = 1;
    Widget* pw = new Widget;                // widgetHandler invoked, then restored
    delete pw;
    g_forceFail = 1;
    int* q = new int(1);                    // global handler again
    delete q;

    std::cout << "no handler installed => immediate bad_alloc:\n";
    Widget::set_new_handler(nullptr);
    g_forceFail = 1;
    try { Widget* pz = new Widget; (void)pz; }
    catch (const std::bad_alloc&) { std::cout << "    caught bad_alloc\n"; }
    g_forceFail = 0;

    std::cout << "nothrow new guarantees only that operator new won't throw:\n";
    std::set_new_handler(nullptr);
    g_forceFail = 1;
    int* pn = new (std::nothrow) int;
    std::cout << "    nothrow result with failing alloc & no handler: "
              << (pn == nullptr ? "nullptr" : "pointer") << "\n";
    g_forceFail = 0;
    std::cout << "a good new-handler: frees memory, installs another, deinstalls,\n"
                 "throws bad_alloc, or never returns — otherwise the loop spins.\n";
}
