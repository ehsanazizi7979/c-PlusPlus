// s38_account.h — the INTERFACE (p. 637): declaration only, include guards
#ifndef ACCOUNT_H
#define ACCOUNT_H

#include <string>

class Account {
private:
    std::string owner;
    double balance;
public:
    Account(std::string o, double b);
    void deposit(double amount);
    double getBalance() const;
    void show() const;
};

#endif // ACCOUNT_H
