// Illustrative example for Chapter 3 concepts (written for this summary)
#include <iostream>
using namespace std;

int main()
{
    int score = 87;

    // relational operators: > < == != >= <=  (each yields true or false)
    if (score >= 90)
        cout << "Grade: A\n";                    // if statement
    else if (score >= 80)
        cout << "Grade: B\n";                    // else...if construction
    else if (score >= 70)
        cout << "Grade: C\n";
    else
        cout << "Grade: F\n";                    // the other path

    // if...else in one view
    if (score > 100)
        cout << "Impossible score!\n";
    else
        cout << score << " is a valid score\n";

    // logical operators combine Boolean expressions
    if (score >= 70 && score <= 100)             // AND: both must be true
        cout << "Passing range\n";
    if (score < 60 || score >= 90)               // OR: either may be true
        cout << "Either failing or honors range\n";
    if (!(score == 0))                           // NOT: reverses the value
        cout << "Score is not zero\n";

    // conditional operator: a compact if...else in one expression
    string verdict = (score >= 60) ? "pass" : "fail";
    cout << "Verdict: " << verdict << "\n";
    return 0;
}
