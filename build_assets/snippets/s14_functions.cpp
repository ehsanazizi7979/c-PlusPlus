// s14_functions.cpp — Simple functions, declarations, pass-by-value (Lafore Ch.5)
#include <iostream>
using namespace std;

void banner();                  // (1) DECLARATION — tells the compiler the signature
int  addEm(int a, int b);       // (1) declaration
void tryToChange(int n);        // (1) declaration

int main() {                    // (2) DEFINITION of main
  banner();                     // (3) CALL

  int x = 10;
  cout << "before tryToChange: x = " << x << "\n";
  tryToChange(x);               // pass BY VALUE: only a copy goes in
  cout << "after  tryToChange: x = " << x << "\n";

  cout << "addEm(3, 4) = " << addEm(3, 4) << "\n";
  cout << "addEm(x, 5) = " << addEm(x, 5) << "\n";
  return 0;
}

void banner()            { cout << "-- functions --\n"; }   // DEFINITION
int  addEm(int a, int b) { return a + b; }                 // DEFINITION
void tryToChange(int n)  { n = 999; }                      // touches only the local copy
