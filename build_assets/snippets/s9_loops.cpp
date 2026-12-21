// The three loops of Chapter 3 (written for this summary)
#include <iostream>
using namespace std;

int main()
{
    // for: the number of iterations is known in advance
    cout << "squares: ";
    for (int i = 1; i <= 5; i++)
        cout << i * i << ' ';                    // 1 4 9 16 25
    cout << '\n';

    // while: runs as long as the condition holds (unknown count)
    int n = 1234, digits = 0;
    while (n > 0) {                              // count digits of n
        n /= 10;
        digits++;
    }
    cout << "digits: " << digits << '\n';        // 4

    // do: always executes at least once
    int value = -5;
    do {
        cout << "trying value " << value << '\n';
        value = 0;                               // make the test fail next time
    } while (value != 0);
    return 0;
}
