// Item 11 - Handle assignment to self in operator=.
#include <iostream>
#include <set>
#include <string>
#include <utility>

struct Bitmap {
    explicit Bitmap(std::string t) : tag(std::move(t)) { live.insert(this); }
    Bitmap(const Bitmap& o)
        : tag(live.count(&o) ? o.tag + "'" : "<dangling read!>") {
        if (!live.count(&o))
            std::cout << "    !! copied from an already-DELETED bitmap\n";
        live.insert(this);
    }
    ~Bitmap() { live.erase(this); }
    std::string tag;
    static std::set<const Bitmap*> live;   // stand-in for "is this memory alive?"
};
std::set<const Bitmap*> Bitmap::live;

struct WidgetUnsafe {                      // delete-then-copy: unsafe ordering
    Bitmap* pb;
    explicit WidgetUnsafe(const std::string& t) : pb(new Bitmap(t)) {}
    WidgetUnsafe(const WidgetUnsafe& o) : pb(new Bitmap(*o.pb)) {}  // deep copy
    ~WidgetUnsafe() { delete pb; }
    WidgetUnsafe& operator=(const WidgetUnsafe& rhs) {
        delete pb;              // if this == &rhs, rhs.pb dangles now
        pb = new Bitmap(*rhs.pb);
        return *this;
    }
};

struct WidgetSafe {                        // copy first, delete second
    Bitmap* pb;
    explicit WidgetSafe(const std::string& t) : pb(new Bitmap(t)) {}
    WidgetSafe(const WidgetSafe& o) : pb(new Bitmap(*o.pb)) {}      // deep copy
    ~WidgetSafe() { delete pb; }
    WidgetSafe& operator=(const WidgetSafe& rhs) {
        Bitmap* pOrig = pb;
        pb = new Bitmap(*rhs.pb);
        delete pOrig;
        return *this;
    }
};

struct WidgetSwap {                        // copy-and-swap (pass by value)
    Bitmap* pb;
    explicit WidgetSwap(const std::string& t) : pb(new Bitmap(t)) {}
    WidgetSwap(const WidgetSwap& o) : pb(new Bitmap(*o.pb)) {}      // deep copy
    ~WidgetSwap() { delete pb; }
    void swap(WidgetSwap& o) noexcept { std::swap(pb, o.pb); }
    WidgetSwap& operator=(WidgetSwap rhs) { swap(rhs); return *this; }
};

int main() {
    std::cout << "unsafe ordering, w = w:\n";
    { WidgetUnsafe w("art"); w = w; std::cout << "    tag: " << w.pb->tag << "\n"; }
    std::cout << "careful ordering, w = w:\n";
    { WidgetSafe w("art"); w = w; std::cout << "    tag: " << w.pb->tag << "\n"; }
    std::cout << "copy-and-swap, w = w:\n";
    { WidgetSwap w("art"); w = w; std::cout << "    tag: " << w.pb->tag << "\n"; }
}
