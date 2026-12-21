// switch, break/continue, and looping over choices (written for this summary)
#include <iostream>
using namespace std;

int main()
{
    int speed = 33;
    switch (speed) {                             // multiple decisions on one variable
        case 16:  cout << "LP, quarter speed\n";  break;
        case 33:  cout << "LP speed\n";           break;
        case 45:  cout << "78 rpm\n";             break;
        default:  cout << "unknown speed\n";      break;
    }

    // break exits the nearest loop; continue skips to the next iteration
    cout << "odd numbers under 10: ";
    for (int i = 1; i < 10; i += 2)
        cout << i << ' ';
    cout << '\n';

    for (int i = 1; i <= 6; i++) {
        if (i == 3) continue;                    // skip the third pass
        if (i == 6) break;                       // leave the loop entirely
        cout << i << ' ';
    }
    cout << "\n(continue skipped 3, break stopped at 6)\n";
    return 0;
}
