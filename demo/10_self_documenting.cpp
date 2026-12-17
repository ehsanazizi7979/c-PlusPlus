// Chapter 3, "Coding with Style" (p. 119-141) — the chapter's own techniques,
// made runnable:
//   1. Replace magic numbers with named constants        (p. 135, "Use Constants")
//   2. Replace comment-translations with named functions (p. 125-126, isEven())
//   3. Decompose a monolith into single-task helpers     (p. 130, Figures 3.2/3.3)
// Live-demo adaptation: println -> cout (GCC 12, see Ch. 1 "I/O Streams").
#include <iostream>
#include <string>
#include <vector>

// Prefix comment (p. 127): a brief description of the file.
// Demonstrates the style guidelines of Chapter 3. Units: seconds.

// --- 1. Use Constants: no magic numbers -------------------------------
const double ApproximationForE { 2.71828182845904523536 };
const int HoursPerDay { 24 };
const int SecondsPerHour { 3'600 };

// --- 2. Self-documenting code: isEven() (p. 125-126) -----------------
bool isEven(int value) { return value % 2 == 0; }

// --- 3. Decomposition: single-task helpers (Figures 3.2 -> 3.3) ------
// Instead of one dense function, each step is its own small function.
double compoundInterestStep(double principal, double ratePerHour)
{
    // The "growth" step; in real code this would be the tricky math.
    return principal * (1.0 + ratePerHour / SecondsPerHour);
}

bool isWorthInvesting(double projected) { return projected > 100.0; }

std::string describeOutcome(bool invested)
{
    return invested ? "Invest: the projection looks good."
                    : "Skip: the projection is too low.";
}

int main()
{
    // Constants give meaning to what would be magic numbers.
    std::cout << "e ~= " << ApproximationForE << std::endl;
    std::cout << "Seconds in a day = HoursPerDay * SecondsPerHour = "
              << HoursPerDay * SecondsPerHour << std::endl;

    // The isEven() refactor: readable without any comment.
    std::vector<int> doodadResults { 2, 3, 4, 5, 6 };
    std::cout << "Even results:";
    for (int result : doodadResults) {
        if (isEven(result)) {
            std::cout << ' ' << result;
        }
    }
    std::cout << std::endl;

    // Decomposed "investment check" — reads like the sentence describing it:
    // "first compute the projection, then decide, then report."
    double projection { compoundInterestStep(50.0, 0.25) };
    bool invested { isWorthInvesting(projection) };
    std::cout << describeOutcome(invested) << std::endl;
    return 0;
}
