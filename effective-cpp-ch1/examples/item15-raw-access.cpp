// Item 15 - Provide access to raw resources in resource-managing classes.
#include <iostream>
#include <set>

typedef int FontHandle;             // opaque handle from a C API
FontHandle nextHandle = 1;
std::set<FontHandle> liveHandles;

FontHandle getFont() { FontHandle h = nextHandle++; liveHandles.insert(h);
    std::cout << "    [api] getFont -> handle " << h << "\n"; return h; }
void releaseFont(FontHandle fh) { liveHandles.erase(fh);
    std::cout << "    [api] releaseFont(handle " << fh << ")\n"; }
void changeFontSize(FontHandle fh, int size) {
    if (!liveHandles.count(fh))
        std::cout << "    [api] !! changeFontSize on RELEASED handle " << fh << "\n";
    else
        std::cout << "    [api] changeFontSize(handle " << fh << ", " << size << ")\n";
}

class Font {                        // explicit conversion only
public:
    explicit Font(FontHandle fh) : f(fh) {}
    ~Font() { releaseFont(f); }
    FontHandle get() const { return f; }
private:
    FontHandle f;
};

class FontImplicit {                // plus an implicit conversion operator
public:
    explicit FontImplicit(FontHandle fh) : f(fh) {}
    ~FontImplicit() { releaseFont(f); }
    operator FontHandle() const { return f; }   // convenient... and risky
private:
    FontHandle f;
};

int main() {
    std::cout << "explicit conversion via get():\n";
    { Font f(getFont());
      changeFontSize(f.get(), 12); }            // verbose but safe

    std::cout << "implicit conversion: natural, until it bites:\n";
    FontHandle leaked = 0;
    { FontImplicit f1(getFont());
      changeFontSize(f1, 14);                   // no .get() needed
      leaked = f1;                              // oops: meant to copy the Font,
      std::cout << "    but this line copies a bare handle: " << leaked << "\n"; }
    changeFontSize(leaked, 16);                 // f1 released it at scope exit
    std::cout << "explicit get() is usually the safer default (Item 18).\n";
}
