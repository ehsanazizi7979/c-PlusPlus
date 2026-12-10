// Item 13 - Use objects to manage resources (RAII).
#include <iostream>
#include <memory>
#include <stdexcept>

struct Investment {                 // root of a hierarchy
    static int live;                // how many are alive right now
    Investment()  { ++live; std::cout << "    Investment created  (live=" << live << ")\n"; }
    ~Investment() { --live; std::cout << "    Investment destroyed (live=" << live << ")\n"; }
};
int Investment::live = 0;

Investment* createInvestment() { return new Investment; }   // caller must delete
void riskyWork() { throw std::runtime_error("something failed mid-function"); }

void fRaw() {                       // manual management: the leak path
    Investment* pInv = createInvestment();
    riskyWork();                    // early return / break / throw => delete skipped
    delete pInv;
}

void fSmart() {                     // RAII: the destructor cannot be skipped
    std::shared_ptr<Investment> pInv(createInvestment());
    riskyWork();
}                                   // pInv's dtor deletes the Investment

int main() {
    std::cout << "manual delete, exception takes the early exit:\n";
    int before = Investment::live;
    try { fRaw(); } catch (const std::exception& e) {
        std::cout << "    caught: " << e.what() << "\n";
    }
    std::cout << "investments leaked by this call: " << Investment::live - before
              << "  <- the delete never ran\n";

    std::cout << "same function, resource inside a shared_ptr:\n";
    before = Investment::live;
    try { fSmart(); } catch (const std::exception& e) {
        std::cout << "    caught: " << e.what() << "\n";
    }
    std::cout << "investments leaked by this call: " << Investment::live - before
              << "  <- the dtor released it\n";

    std::cout << "copying semantics of the two classic RAII pointers:\n";
    std::shared_ptr<Investment> s1(createInvestment());
    { std::shared_ptr<Investment> s2(s1);
      std::cout << "    shared_ptr copies share: use_count=" << s1.use_count() << "\n"; }
    std::cout << "    after s2 dies: use_count=" << s1.use_count() << "\n";
    std::unique_ptr<Investment> u1(createInvestment());
    std::unique_ptr<Investment> u2(std::move(u1));   // ownership transferred
    std::cout << "    unique_ptr move: u1 now " << (u1 ? "owns" : "null")
              << ", u2 " << (u2 ? "owns" : "null") << "\n";
}
