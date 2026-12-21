// The same idea in object-oriented style: data + functions in one unit
#include <iostream>
using namespace std;

class BankAccount {                    // a class: data + member functions together
private:                               // data is hidden...
    double balance;                    // ...safe from accidental alteration
public:
    BankAccount() : balance(0) {}
    void deposit(double n)  { if (n > 0) balance += n; }
    void withdraw(double n) { if (n > 0 && n <= balance) balance -= n; }
    void show() const       { cout << "Balance: " << balance << "\n"; }
};

int main() {
    BankAccount acct;                 // an object: an instance of the class
    acct.deposit(100);
    acct.withdraw(40);
    acct.show();                      // Balance: 60
    // acct.balance = -999999;        // won't compile: balance is private
    return 0;
}
