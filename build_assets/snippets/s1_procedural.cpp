// Illustrative example for Chapter 1 concepts (written for this summary)
#include <iostream>
using namespace std;

double balance;                       // global data: anyone can touch it

void deposit(double n)  { balance += n; }
void withdraw(double n) { balance -= n; }
void showBalance()      { cout << "Balance: " << balance << "\n"; }

int main() {
    deposit(100);
    withdraw(40);
    showBalance();                    // Balance: 60
    balance = -999999;                // OOPS: data altered directly, no checks
    showBalance();                    // Balance: -999999
    return 0;
}
