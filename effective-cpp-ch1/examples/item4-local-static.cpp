// Item 4 - replace non-local statics with functions returning local statics.
#include <iostream>

struct FileSystem {
    FileSystem() { std::cout << "    FileSystem constructed\n"; }
    int numDisks() const { return 2; }
};

struct Directory {
    Directory() { std::cout << "    Directory constructed (needs the file system)\n"; }
};

// Meyers' fix: each non-local static becomes a local static in a function.
FileSystem& tfs()     { static FileSystem fs; return fs; }
Directory&  tempDir() { (void)tfs().numDisks(); static Directory td; return td; }

int main() {
    std::cout << "First call to tempDir(): the file system is built first.\n";
    tempDir();
    std::cout << "Second call: nothing is constructed again (lazy, once).\n";
    tempDir();
    std::cout << "Order is now guaranteed and construction happens only if used.\n";
}
