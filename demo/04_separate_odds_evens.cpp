// Chapter 1, "Deciding Between References and Pointers" (p. 68-69) —
// the final, modern separateOddsAndEvens() returning a struct of two vectors,
// using designated initializers. Live-demo adaptation: println -> cout.
#include <iostream>
#include <vector>

struct OddsAndEvens { std::vector<int> odds, evens; };

OddsAndEvens separateOddsAndEvens(const std::vector<int>& arr)
{
    std::vector<int> odds, evens;
    for (int i : arr) {
        if (i % 2 == 1) {
            odds.push_back(i);
        } else {
            evens.push_back(i);
        }
    }
    return { .odds = odds, .evens = evens };
}

int main()
{
    std::vector<int> vecUnSplit { 1, 2, 3, 4, 5, 6, 7, 8, 9, 10 };
    auto result { separateOddsAndEvens(vecUnSplit) };

    std::cout << "Odds: ";
    for (int i : result.odds) { std::cout << i << ' '; }
    std::cout << "\nEvens: ";
    for (int i : result.evens) { std::cout << i << ' '; }
    std::cout << std::endl;
    return 0;
}
