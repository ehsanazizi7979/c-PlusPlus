// s47_landlord.cpp — Ch.16 "Object-Oriented Software Development" (Lafore pp. 801-848)
// The LANDLORD program distilled: nouns -> classes, verbs -> messages
// (pp. 816-820), then the code you would actually write (pp. 824-841).
#include <iostream>
#include <string>
#include <vector>
using namespace std;

// ---- from the refined noun list (p. 817) ----
class Tenant {
private:
    string name;
    double rentDue;
    double paid;
public:
    Tenant(string n, double due) : name(n), rentDue(due), paid(0) {}
    // "from verbs to messages" (p. 818): landlord RECORDS a payment
    void applyPayment(double amount) {
        paid += amount;
    }
    bool owes() const { return paid < rentDue; }
    double balance() const { return rentDue - paid; }
    string nameOf() const { return name; }
};

class Receipt {
private:
    string tenant;
    double amount;
    int no;
public:
    Receipt(string t, double a, int n) : tenant(t), amount(a), no(n) {}
    void print() const {
        cout << "  Receipt #" << no << ": " << tenant
             << " paid $" << amount << "\n";
    }
};

// the use case "record payment" lives here (p. 820, class diagram)
class Landlord {
private:
    vector<Tenant*> tenants;
    int receiptNo;
public:
    Landlord() : receiptNo(100) {}
    ~Landlord() { for (size_t i = 0; i < tenants.size(); i++) delete tenants[i]; }

    void addTenant(string name, double due) {
        tenants.push_back(new Tenant(name, due));   // composition: has-many
    }
    // message chain for one scenario (sequence diagram, p. 820):
    // Actor -> Landlord.recordPayment -> Tenant.applyPayment -> Receipt.print
    Receipt recordPayment(size_t idx, double amount) {
        tenants[idx]->applyPayment(amount);
        Receipt r(tenants[idx]->nameOf(), amount, ++receiptNo);
        r.print();
        return r;
    }
    void roster() const {
        cout << "  --- roster ---\n";
        for (size_t i = 0; i < tenants.size(); i++) {
            cout << "  " << tenants[i]->nameOf();
            if (tenants[i]->owes()) cout << "  OWES $" << tenants[i]->balance();
            else cout << "  paid up";
            cout << "\n";
        }
    }
};

int main() {
    cout << "=== LANDLORD: elaboration -> code (Ch.16) ===" << "\n";
    Landlord ll;
    ll.addTenant("Alice", 800);
    ll.addTenant("Bob", 800);

    cout << "-- use case: record payment --\n";
    ll.recordPayment(0, 800);      // Alice pays in full
    ll.recordPayment(1, 500);      // Bob pays part
    ll.roster();

    cout << "=== assumptions honored (p. 811) ===\n";
    cout << "  single landlord, monthly rent, no late fees — scope stays tiny\n";
    return 0;
}
