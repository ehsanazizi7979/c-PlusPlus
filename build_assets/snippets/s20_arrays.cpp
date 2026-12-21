// s20_arrays.cpp — Array fundamentals: define, init, access, average (Lafore Ch.7)
#include <iostream>
using namespace std;

double average(const int a[], int n);   // array argument: size must be passed separately

int main() {
  const int SIZE = 5;
  int grade[SIZE] = { 88, 94, 72, 99, 85 };   // size must be a constant

  int sum = 0;
  for (int j = 0; j < SIZE; j++) {            // subscript = the loop variable
    sum += grade[j];
    cout << "grade[" << j << "] = " << grade[j] << "\n";
  }
  cout << "sum = " << sum << "\n";
  cout << "average = " << average(grade, SIZE) << "\n";

  int table[2][3] = { {1, 2, 3}, {4, 5, 6} }; // multidimensional: array of arrays
  cout << "table[1][2] = " << table[1][2] << "\n";
  return 0;
}

double average(const int a[], int n) {         // a[] arrives as the array's ADDRESS
  double s = 0;
  for (int j = 0; j < n; j++) s += a[j];      // the function cannot know n on its own
  return s / n;
}
