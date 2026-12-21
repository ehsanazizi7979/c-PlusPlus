// The card game example meets enumerations (written for this summary)
#include <iostream>
using namespace std;

enum Suit { clubs, diamonds, hearts, spades };   // four named integers: 0..3

struct Card {
    int rank;                       // 1=ace … 11=jack, 12=queen, 13=king
    Suit suit;
};

const char* suitName(Suit s)
{
    switch (s) {
        case clubs:    return "clubs";
        case diamonds: return "diamonds";
        case hearts:   return "hearts";
        case spades:   return "spades";
    }
    return "?";
}

const char* rankName(int r)
{
    switch (r) {
        case 1:  return "ace";
        case 11: return "jack";
        case 12: return "queen";
        case 13: return "king";
        default: return nullptr;    // handled by caller for 2..10
    }
}

void printCard(const Card& c)
{
    const char* rn = rankName(c.rank);
    if (rn) cout << rn << " of ";
    else    cout << c.rank << " of ";
    cout << suitName(c.suit) << '\n';
}

int main()
{
    Card hand[2] = { { 1, hearts }, { 13, spades } };  // ace of hearts, king of spades
    printCard(hand[0]);
    printCard(hand[1]);

    cout << "suit as integer: hearts = " << hearts    // enums are secretly ints
         << ", spades = " << spades << '\n';
    cout << "hearts + 1 = " << hearts + 1 << " (i.e. spades)\n";
    return 0;
}
