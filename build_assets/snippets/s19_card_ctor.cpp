// s19_card_ctor.cpp — Card-game example: constructors + objects as arguments (Lafore Ch.6)
#include <iostream>
using namespace std;

enum Suit { clubs, diamonds, hearts, spades };

class Card {
private:
  int  rank;                       // 1..13
  Suit suit;
public:
  Card() : rank(1), suit(clubs) {}                 // default constructor
  Card(int r, Suit s) : rank(r), suit(s) {}        // overloaded constructor
  void show() const;               // defined outside the class
  int  getrank() const { return rank; }
};

void Card::show() const {
  static const char* rn[] = { "?","A","2","3","4","5","6","7","8","9","10","J","Q","K" };
  static const char* sn[] = { "clubs","diamonds","hearts","spades" };
  cout << rn[rank] << " of " << sn[suit];
}

Card higher(const Card& a, const Card& b) {        // const-reference args; returns an object
  return (a.getrank() > b.getrank()) ? a : b;
}

int main() {
  Card c1;                          // default ctor  -> A of clubs
  Card c2(12, hearts);              // overloaded    -> Q of hearts
  Card c3(13, spades);              // overloaded    -> K of spades
  c1.show(); cout << "\n";
  c2.show(); cout << "\n";
  c3.show(); cout << "\n";

  Card best = higher(c2, c3);       // object returned from a function
  cout << "higher: "; best.show(); cout << "\n";

  Card copy = c2;                   // default (member-wise) copy constructor
  cout << "copy:   "; copy.show(); cout << "\n";
  return 0;
}
