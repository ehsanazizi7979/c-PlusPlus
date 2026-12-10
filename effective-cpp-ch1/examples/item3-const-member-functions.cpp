// Item 3 - const/non-const overloads, mutable caches, and de-duplication.
#include <cstring>
#include <iostream>
#include <string>

class TextBlock {
public:
    explicit TextBlock(const std::string& s) : text(s) {}

    const char& operator[](std::size_t pos) const {
        std::cout << "    [const operator[]] ";
        return text[pos];
    }
    char& operator[](std::size_t pos) {
        std::cout << "    [non-const operator[], delegates to const] ";
        return const_cast<char&>(                    // drop const on result
            static_cast<const TextBlock&>(*this)[pos]); // add const on *this
    }
private:
    std::string text;
};

class CTextBlock {
public:
    explicit CTextBlock(const char* s) : textLength(0), lengthIsValid(false) {
        pText = new char[std::strlen(s) + 1];
        std::strcpy(pText, s);
    }
    ~CTextBlock() { delete[] pText; }

    std::size_t length() const {          // logically const: caches invisibly
        if (!lengthIsValid) {
            textLength = std::strlen(pText);   // needs mutable members
            lengthIsValid = true;
        }
        return textLength;
    }
private:
    char* pText;
    mutable std::size_t textLength;   // may change even in const functions
    mutable bool lengthIsValid;
};

int main() {
    TextBlock tb("Hello");
    const TextBlock ctb("World");

    std::cout << "tb[0]  -> "; std::cout << tb[0] << '\n';
    std::cout << "ctb[0] -> "; std::cout << ctb[0] << '\n';

    tb[0] = 'h';                      // ok: non-const object, char& returned
    // ctb[0] = 'w';                  // error: const version returns const char&

    std::cout << "tb now reads: ";
    std::cout << tb[0] << tb[1] << tb[2] << tb[3] << tb[4] << '\n';

    const CTextBlock cctb("Hello");
    std::cout << "length() = " << cctb.length()
              << ", cached second call = " << cctb.length() << '\n';
}
