// s21_array_objects.cpp — Arrays of objects: a deck of Cards (Lafore Ch.7)
#include <iostream>
using namespace std;

enum Suit { clubs, diamonds, hearts, spades };

class Card {
private:
  int  rank;                      // 1..13
  Suit suit;
public:
  void set(int r, Suit s) { rank = r; suit = s; }     // like the book's CARDARAY
  void show() const {
    static const char* rn[] = { "?","A","2","3","4","5","6","7","8","9","10","J","Q","K" };
    static const char* sn[] = { "clubs","diamonds","hearts","spades" };
    cout << rn[rank] << " of " << sn[suit];
  }
};

int main() {
  Card deck[52];                  // an ARRAY OF OBJECTS — 52 ctors run, 52 lives

  for (int j = 0; j < 52; j++)    // make an ordered deck (the book's formula)
    deck[j].set((j % 13) + 1, Suit(j / 13));

  cout << "first 4: ";
  for (int j = 0; j < 4; j++) { deck[j].show(); cout << ", "; }
  cout << "\n";

  Card temp = deck[0];            // object assignment = member-wise copy (Ch.6)
  deck[0] = deck[13];
  deck[13] = temp;                // swap two elements of the array

  cout << "after swap deck[0] <-> deck[13]:\n  deck[0] = "; deck[0].show();
  cout << "\n  deck[13] = "; deck[13].show(); cout << "\n";
  return 0;
}
