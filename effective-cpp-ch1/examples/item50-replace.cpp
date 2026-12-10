// Item 50 - Understand when it makes sense to replace new and delete.
#include <cstddef>
#include <iostream>
#include <set>

class Widget {
public:
    Widget() { std::cout << "    [Widget ctor]\n"; }
    void corrupt() {                        // write past the user area
        reinterpret_cast<unsigned char*>(this)[sizeof(Widget)] = 0xFF;
        std::cout << "    (client scribbled past the end of the block)\n";
    }
    static void* operator new(std::size_t size);          // usage-error detection +
    static void operator delete(void* p, std::size_t size); // statistics
    static void operator delete(void* p) { operator delete(p, sizeof(Widget)); }
    static long allocs, deallocs;
    static std::set<void*> live;
private:
    double payload[4] = {0, 0, 0, 0};
};
long Widget::allocs = 0; long Widget::deallocs = 0;
std::set<void*> Widget::live;

const std::size_t SIG = 0xC0FFEE1u;
const std::size_t PAD = alignof(std::max_align_t);        // keep alignment valid

void* Widget::operator new(std::size_t size) {
    const std::size_t real = size + 2 * PAD;              // room for 2 signatures
    unsigned char* mem = static_cast<unsigned char*>(::operator new(real));
    *reinterpret_cast<std::size_t*>(mem) = SIG;           // front signature
    *reinterpret_cast<std::size_t*>(mem + PAD + size) = SIG;  // back signature
    ++allocs; live.insert(mem);
    std::cout << "    [custom new] block " << real << " bytes, signatures planted\n";
    return mem + PAD;                                     // aligned user area
}
void Widget::operator delete(void* p, std::size_t size) {
    if (!p) return;
    unsigned char* mem = static_cast<unsigned char*>(p) - PAD;
    const std::size_t front = *reinterpret_cast<std::size_t*>(mem);
    const std::size_t back  = *reinterpret_cast<std::size_t*>(mem + PAD + size);
    ++deallocs; live.erase(mem);
    if (front != SIG || back != SIG)
        std::cout << "    [custom delete] SIGNATURE BROKEN -> overrun/underrun"
                     " detected for this pointer!\n";
    else
        std::cout << "    [custom delete] signatures intact, block released\n";
    ::operator delete(mem);
}

int main() {
    std::cout << "why replace new/delete? detection, statistics, speed, space,\n"
                 "alignment, clustering, unconventional behavior.\n";
    Widget* w1 = new Widget;
    Widget* w2 = new Widget;
    w2->corrupt();
    delete w1;
    delete w2;
    std::cout << "stats: allocs=" << Widget::allocs
              << " deallocs=" << Widget::deallocs
              << " leaked blocks=" << Widget::live.size() << "\n";
    std::cout << "hand-rolled managers are easy to get almost right: alignment,\n"
                 "thread safety and zero-size rules separate almost from really.\n";
}
