// Ch.10 — pointers and arrays, pointers as function arguments (pp. 440–451)
#include <iostream>
using namespace std;

void vswap(int* a, int* b) {         // takes ADDRESSES...
    int t = *a; *a = *b; *b = t;     // ...edits the caller's own variables
}
void show(int* arr, int n) {
    for (int i = 0; i < n; i++) cout << arr[i] << ' ';
    cout << endl;
}

int main() {
    int arr[] = {3, 6, 1, 9, 4};
    int* p = arr;                    // array name = address of element 0
    cout << "arr[0]=" << arr[0] << "  *p=" << *p << "  *(p+2)=" << *(p+2) << endl;
    cout << "&arr[2] - arr = " << (&arr[2] - arr) << "  (pointer arithmetic)" << endl;
    cout << "before: "; show(arr, 5);
    vswap(&arr[0], &arr[3]);         // pass two addresses
    cout << "after vswap: "; show(arr, 5);
    return 0;
}
