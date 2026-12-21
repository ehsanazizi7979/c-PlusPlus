// ============================================================
// Ch.13 — a multifile program, shown whole (p. 637).
// The three parts below live in THREE separate files and are
// compiled SEPARATELY, then linked:
//   g++ -c s38_account.cpp   ->  s38_account.o
//   g++ -c s38_main.cpp      ->  s38_main.o
//   g++ s38_main.o s38_account.o  ->  executable
// (this display file is the concatenation; it is not compiled as one)
// ============================================================

// ---------------- file 1: s38_account.h (the interface) ----------------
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

// ---------------- file 2: s38_account.cpp (the implementation) ---------
#include "s38_account.h"
#include <iostream>
using namespace std;

Account::Account(string o, double b) : owner(o), balance(b) {}
void Account::deposit(double amount) { balance += amount; }
double Account::getBalance() const { return balance; }
void Account::show() const {
    cout << owner << " holds $" << balance << endl;
}

// ---------------- file 3: s38_main.cpp (a second translation unit) -----
#include "s38_account.h"         // sees the same declaration, not the code
#include <iostream>
using namespace std;

int main() {
    Account a("Alice", 100);
    a.deposit(50);
    a.show();                    // code lives in the OTHER object file
    cout << "balance = " << a.getBalance() << endl;
    return 0;
}
