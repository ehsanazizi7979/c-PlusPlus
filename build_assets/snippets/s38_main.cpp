// s38_main.cpp — a SECOND translation unit; links against account.o (p. 637)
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
