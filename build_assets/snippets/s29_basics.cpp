// Ch.10 — addresses, pointer variables, dereference (pp. 430–439)
#include <iostream>
using namespace std;

int main() {
    int var = 77;
    int* ptr = &var;                 // pointer holds the ADDRESS of var
    cout << "var = " << var << endl;
    cout << "*ptr = " << *ptr << endl;        // dereference: value at that address
    cout << (ptr == &var ? "ptr == &var: same address" : "different?") << endl;
    *ptr = 99;                       // change var THROUGH the pointer
    cout << "var now = " << var << endl;
    int* pnull = nullptr;            // a pointer that points nowhere
    if (pnull == nullptr)
        cout << "pnull points nowhere - never dereference it" << endl;
    return 0;
}
