// Illustrative example for Chapter 4 concepts (written for this summary)
#include <iostream>
using namespace std;

struct Distance {                    // a structure: several variables in one package
    int feet;
    float inches;
};

struct StreetAddress {               // structures within structures
    string street;
    int number;
};

struct Company {
    string name;
    StreetAddress addr;              // nested member
};

void showDistance(const Distance& d) // (functions arrive in Ch.5; used here to print)
{
    cout << d.feet << "' " << d.inches << "\"\n";
}

int main()
{
    Distance bookshelf;              // define a structure variable
    bookshelf.feet = 8;              // access members with the dot operator
    bookshelf.inches = 6.5;

    Distance d2 = { 10, 2.5 };       // initialization at declaration
    showDistance(bookshelf);         // 8' 6.5"
    showDistance(d2);                // 10' 2.5"

    Company acme;
    acme.name = "Acme Corp";         // nested member: two dots
    acme.addr.street = "Main St";
    acme.addr.number = 42;
    cout << acme.name << ", " << acme.addr.number << " "
         << acme.addr.street << "\n";
    return 0;
}
