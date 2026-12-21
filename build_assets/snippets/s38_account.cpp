// s38_account.cpp — the IMPLEMENTATION, compiled on its own (p. 637)
#include "s38_account.h"
#include <iostream>
using namespace std;

Account::Account(string o, double b) : owner(o), balance(b) {}
void Account::deposit(double amount) { balance += amount; }
double Account::getBalance() const { return balance; }
void Account::show() const {
    cout << owner << " holds $" << balance << endl;
}
