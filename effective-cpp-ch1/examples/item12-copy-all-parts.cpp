// Item 12 - Copy all parts of an object.
#include <iostream>
#include <string>

void logCall(const std::string& f) { std::cout << "    [log] " << f << "\n"; }

struct Date { int day = 0; };

class Customer {
public:
    explicit Customer(const std::string& n = "", int d = 0) : name(n) {
        lastTransaction.day = d;
    }
    Customer(const Customer& rhs)
        : name(rhs.name), lastTransaction(rhs.lastTransaction) {
        logCall("Customer copy ctor");
    }
    Customer& operator=(const Customer& rhs) {
        logCall("Customer copy assignment");
        name = rhs.name;
        lastTransaction = rhs.lastTransaction;
        return *this;
    }
    std::string describe() const {
        return name + " / last day " + std::to_string(lastTransaction.day);
    }
private:
    std::string name;
    Date lastTransaction;
};

class PriorityBuggy : public Customer {    // forgets the base class parts
public:
    PriorityBuggy(const std::string& n, int d, int p)
        : Customer(n, d), priority(p) {}
    PriorityBuggy(const PriorityBuggy& rhs)
        : priority(rhs.priority) {         // no Customer(rhs) on the init list!
        logCall("PriorityBuggy copy ctor (forgets base parts)");
    }
    int priority;
};

class PriorityFixed : public Customer {    // copies base parts too
public:
    PriorityFixed(const std::string& n, int d, int p)
        : Customer(n, d), priority(p) {}
    PriorityFixed(const PriorityFixed& rhs)
        : Customer(rhs),                   // invoke base copy ctor
          priority(rhs.priority) {
        logCall("PriorityFixed copy ctor (copies base parts)");
    }
    int priority;
};

int main() {
    PriorityBuggy srcB("Meyers", 15, 7);
    PriorityBuggy copyB(srcB);
    std::cout << "buggy copy : base = [" << copyB.describe()
              << "], priority = " << copyB.priority << "\n";

    PriorityFixed src("Meyers", 15, 7);
    PriorityFixed copy(src);
    std::cout << "fixed copy : base = [" << copy.describe()
              << "], priority = " << copy.priority << "\n";
    std::cout << "derived copying functions must copy local members AND\n"
                 "invoke the base class copying functions.\n";
}
