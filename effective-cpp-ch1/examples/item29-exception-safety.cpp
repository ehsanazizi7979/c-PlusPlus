// Item 29 - Strive for exception-safe code.
#include <iostream>
#include <memory>
#include <stdexcept>

struct Image {
    int id;
    explicit Image(int src, bool fail) : id(src) {
        if (fail) throw std::runtime_error("new Image failed");
        std::cout << "    [Image " << id << " created]\n";
    }
};

class MenuUnsafe {                      // offers no guarantee at all
public:
    MenuUnsafe() : bgImage(new Image(1, false)), imageChanges(0) {}
    ~MenuUnsafe() { delete bgImage; }
    bool hasImage() const { return bgImage != nullptr; }
    void changeBackground(int src, bool fail) {
        delete bgImage;                 // old resource destroyed first...
        bgImage = nullptr;
        ++imageChanges;                 // ...counter lies if the new one throws
        bgImage = new Image(src, fail); // throw => no image AND a lying counter
    }
    Image* bgImage;
    int imageChanges;
};

class MenuStrong {                      // strong guarantee: RAII + commit-last
public:
    MenuStrong() : bgImage(std::make_shared<Image>(1, false)), imageChanges(0) {}
    void changeBackground(int src, bool fail) {
        std::shared_ptr<Image> pNew(new Image(src, fail));  // may throw: nothing changed
        bgImage = pNew;                 // commit only after success
        ++imageChanges;
    }
    std::shared_ptr<Image> bgImage;
    int imageChanges;
};

int main() {
    std::cout << "unsafe version, exception mid-change:\n";
    MenuUnsafe mu;
    try { mu.changeBackground(2, true); }
    catch (const std::exception& e) { std::cout << "    caught: " << e.what() << "\n"; }
    std::cout << "    imageChanges=" << mu.imageChanges
              << " (claims success) but hasImage? " << std::boolalpha << mu.hasImage()
              << "  <- corrupted state\n";

    std::cout << "strong version, same exception:\n";
    MenuStrong ms;
    int idBefore = ms.bgImage->id, chBefore = ms.imageChanges;
    try { ms.changeBackground(2, true); }
    catch (const std::exception& e) { std::cout << "    caught: " << e.what() << "\n"; }
    std::cout << "    state untouched: id " << ms.bgImage->id << " (was " << idBefore
              << "), changes " << ms.imageChanges << " (was " << chBefore << ")\n";
    std::cout << "guarantees: basic (valid), strong (unchanged), nothrow (never);\n"
                 "a system is only as safe as its weakest called function.\n";
}
