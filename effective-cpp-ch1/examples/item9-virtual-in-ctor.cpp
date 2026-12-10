// Item 9 - Never call virtual functions during construction or destruction.
#include <iostream>
#include <string>

class TransactionV1 {
public:
    TransactionV1() { logTransaction(); }   // BUG: virtual call in base ctor
    virtual void logTransaction() const {
        std::cout << "    [v1] Transaction::logTransaction  <- BASE version ran!\n";
    }
    virtual ~TransactionV1() = default;
};
class BuyTransactionV1 : public TransactionV1 {
public:
    void logTransaction() const override {
        std::cout << "    [v1] BuyTransaction::logTransaction\n";
    }
};

class Transaction {
public:
    explicit Transaction(const std::string& logInfo) {
        logTransaction(logInfo);           // non-virtual call: safe
    }
    void logTransaction(const std::string& logInfo) const {
        std::cout << "    [v2] logged: " << logInfo << "\n";
    }
    virtual ~Transaction() = default;
};
class BuyTransaction : public Transaction {
public:
    BuyTransaction() : Transaction(createLogString()) {}  // info passed UP
private:
    static std::string createLogString() {   // static: cannot touch
        return "Buy transaction";            // un-initialized members
    }
};

int main() {
    std::cout << "v1: virtual call inside the base ctor resolves to BASE:\n";
    BuyTransactionV1 b1;
    std::cout << "v2: derived ctor passes log info up; correct entry made:\n";
    BuyTransaction b2;
    std::cout << "once fully constructed, virtual dispatch is normal again:\n    ";
    b1.logTransaction();
}
