// Ch.11 - friend functions, friend classes, static functions (pp. 520-532)
#include <iostream>
#include <string>
using namespace std;

class BankAccount;                     // forward declaration

class Audit {                          // friend CLASS (p. 528)
public:
    static void check(const BankAccount& a);   // static member function (p. 529)
};

class BankAccount {
    static int nextId;                 // static data + static function: no 'this' (p. 529)
    int id;
    double balance;                    // private - the wall (p. 522)
    string owner;
public:
    BankAccount(string o, double b) : id(nextId++), balance(b), owner(o) {
        cout << owner << " opened (id " << id << ")" << endl;
    }
    friend void deposit(BankAccount& a, double amt);          // friend FUNCTION (p. 520)
    friend class Audit;                                       // friend CLASS
    friend ostream& operator<<(ostream& os, const BankAccount& a); // functional notation (p. 526)
    static int count() { return nextId - 1; }   // static function: needs no object (p. 531)
};
int BankAccount::nextId = 1;

void deposit(BankAccount& a, double amt) { a.balance += amt; }   // reaches through the wall

ostream& operator<<(ostream& os, const BankAccount& a) {
    return os << a.owner << ": $" << a.balance;
}

void Audit::check(const BankAccount& a) {
    cout << "Audit reads private: " << a.owner << " holds $" << a.balance << endl;
}

int main() {
    BankAccount alice("Alice", 100), bob("Bob", 50);
    deposit(alice, 50);                          // friend edits private state
    cout << "deposit via friend: " << alice << endl;
    Audit::check(alice);                         // friend class sees the wall's inside
    cout << "accounts so far: " << BankAccount::count()
         << " (static count - no object needed)" << endl;
    return 0;
}
