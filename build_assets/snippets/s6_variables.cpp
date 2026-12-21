// Variables, assignment, and input — the chapter's second fundamental
#include <iostream>
using namespace std;

int main()
{
    int var1;                       // declaration: name + type (a definition too)
    int var2 = 0;

    var1 = 20;                      // assignment: value flows right to left
    var2 = var1 + 10;               // expression evaluated, then stored

    cout << "var1 + 10 is ";        // output text...
    cout << var2 << endl;           // ...then the value, then a new line

    int grade = 0;
    cout << "Enter a grade: ";
    cin >> grade;                   // the extraction ("get from") operator
    cout << "You entered " << grade << " (as a char: '" << char(grade) << "')\n";
    return 0;
}
