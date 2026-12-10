// Item 40 - Use multiple inheritance judiciously.
#include <iostream>
#include <memory>
#include <string>
#include <type_traits>

class BorrowableItem {
public:
    void checkOut() { std::cout << "    library checkout\n"; }
};
class ElectronicGadget {
private:
    bool checkOut() const { return true; }      // self-test (private!)
};
class MP3Player : public BorrowableItem, public ElectronicGadget { };
// mp.checkOut();  // ERROR: ambiguous even though only ONE is accessible
template<class T, class = void> struct can_checkOut : std::false_type {};
template<class T>
struct can_checkOut<T, std::void_t<decltype(std::declval<T&>().checkOut())>>
    : std::true_type {};

struct File      { std::string fileName = "?"; };
struct InputFile  : File {};
struct OutputFile : File {};
struct IOFile : InputFile, OutputFile {};       // default: fileName REPLICATED
struct VFile      { std::string fileName = "?"; };
struct VInputFile  : virtual VFile {};
struct VOutputFile : virtual VFile {};
struct VIOFile : VInputFile, VOutputFile {};    // virtual base: ONE fileName

class IPerson {
public:
    virtual ~IPerson() = default;
    virtual std::string name() const = 0;
};
class PersonInfo {                              // old, reusable helper
public:
    explicit PersonInfo(std::string n) : n_(std::move(n)) {}
    virtual ~PersonInfo() = default;
    std::string theName() const { return valueDelimOpen() + n_ + valueDelimClose(); }
private:
    virtual std::string valueDelimOpen()  const { return "["; }
    virtual std::string valueDelimClose() const { return "]"; }
    std::string n_;
};
class CPerson : public IPerson, private PersonInfo {   // the legitimate MI mix
public:
    explicit CPerson(std::string n) : PersonInfo(std::move(n)) {}
    std::string name() const override { return PersonInfo::theName(); }
private:
    std::string valueDelimOpen()  const override { return ""; }
    std::string valueDelimClose() const override { return ""; }
};

int main() {
    std::cout << "ambiguity precedes accessibility:\n";
    std::cout << "    unqualified mp.checkOut() callable? "
              << can_checkOut<MP3Player>::value << " (name lookup is ambiguous)\n";
    MP3Player mp;
    mp.BorrowableItem::checkOut();              // qualification resolves it
    std::cout << "the deadly diamond, non-virtual vs virtual base:\n";
    IOFile io;
    io.InputFile::fileName  = "in.txt";
    io.OutputFile::fileName = "out.txt";
    std::cout << "    two copies: " << io.InputFile::fileName << " / "
              << io.OutputFile::fileName << "\n";
    VIOFile vio;
    vio.fileName = "both.txt";                  // one shared base subobject
    std::cout << "    one copy  : " << vio.fileName
              << " | sizeof IOFile=" << sizeof(IOFile)
              << " vs VIOFile=" << sizeof(VIOFile) << "\n";
    std::cout << "legitimate MI: public Interface + private implementation help:\n";
    std::cout << "    " << std::make_shared<CPerson>("Homer")->name()
              << "  (delimiters stripped by CPerson)\n";
    std::cout << "MI costs size, speed and init complexity; use it when it is\n"
                 "truly the clearest design, e.g. Interface + implementation mix.\n";
}
