// Enumerations in depth (written for this summary)
#include <iostream>
using namespace std;

enum Day { sunday, monday, tuesday, wednesday, thursday, friday, saturday };
enum Color { red = 10, green = 20, blue = 30 };         // specify integer values

int main()
{
    Day today = wednesday;
    cout << "today = " << today << " (3rd day, counting from sunday = 0)\n";

    if (today == wednesday)                             // readable comparisons
        cout << "midweek already\n";

    Color c = green;
    cout << "green = " << c << ", blue - red = " << blue - red << "\n";

    // "Not perfect": an enum converts freely to int and back (pre-C++11 style)
    int n = blue;                                       // legal
    // n = 99;                                          // also legal — no type safety!
    cout << "n = " << n << " — any int would fit, which is why\n"
         << "modern C++ prefers 'enum class Color { red, green };'\n";
    return 0;
}
