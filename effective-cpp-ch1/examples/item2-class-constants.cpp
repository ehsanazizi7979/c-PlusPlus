// Item 2 - class-scoped constants: static const, and the "enum hack".
#include <iostream>

class GamePlayer {
public:
    static const int NumTurns = 5;   // in-class declaration (integral const)
    int scores[NumTurns];            // usable as an array bound
    enum { LegacyTurns = 5 };        // "the enum hack": symbolic name for 5
    int legacy[LegacyTurns];
    GamePlayer() { for (int i = 0; i < NumTurns; ++i) { scores[i] = i; legacy[i] = i * 10; } }
};
const int GamePlayer::NumTurns;      // definition goes in a .cpp (no value repeated)

class CostEstimate {
public:
    static const double FudgeFactor; // non-integral: value only at definition
};
const double CostEstimate::FudgeFactor = 1.35;

int main() {
    GamePlayer gp;
    std::cout << "scores elements : " << sizeof(gp.scores) / sizeof(int) << "\n";
    std::cout << "legacy elements : " << sizeof(gp.legacy) / sizeof(int) << "\n";
    std::cout << "FudgeFactor     : " << CostEstimate::FudgeFactor << "\n";
    std::cout << "&NumTurns       : " << &GamePlayer::NumTurns << " (taking the address is legal)\n";
    std::cout << "An enum has no address: you cannot take &LegacyTurns.\n";
}
