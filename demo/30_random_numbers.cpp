// Demo 30 for Chapter 23 - Random Number Facilities
// Interactive random-number tour. g++ 12 compatible, deterministic
// (all software engines use FIXED seeds; random_device output is not printed).

#include <algorithm>
#include <ctime>
#include <functional>
#include <iostream>
#include <map>
#include <random>
#include <string>
#include <vector>

using namespace std;

int main()
{
    cout << "=== Random Numbers Tour ===\n\n";

    // --- 1. C-style rand(): same seed, same sequence ---
    cout << "-- 1. C-style rand() --\n";
    srand(42);
    cout << "  srand(42) -> ";
    for (int i { 0 }; i < 5; ++i) { cout << rand() << ' '; }
    cout << '\n';
    srand(42);
    cout << "  srand(42) -> ";
    for (int i { 0 }; i < 5; ++i) { cout << rand() << ' '; }
    cout << "  (same sequence!)\n";
    cout << "  RAND_MAX = " << RAND_MAX << ", low-order bits are weak -> use <random>\n\n";

    // --- 2. random_device: hardware randomness (value not printed) ---
    cout << "-- 2. random_device --\n";
    random_device rnd;
    cout << "  entropy: " << rnd.entropy() << "  min: " << rnd.min() << "  max: " << rnd.max() << '\n'
         << "  (raw rnd() value not printed: it is non-deterministic)\n\n";

    // --- 3. Engines with fixed seeds ---
    cout << "-- 3. engines (fixed seeds) --\n";
    mt19937 engine { 12345 };
    cout << "  mt19937(12345):      ";
    for (int i { 0 }; i < 4; ++i) { cout << engine() << ' '; }
    cout << '\n';
    minstd_rand lce { 12345 };
    cout << "  minstd_rand(12345):  ";
    for (int i { 0 }; i < 4; ++i) { cout << lce() << ' '; }
    cout << '\n';
    subtract_with_carry_engine<unsigned int, 24, 10, 24> swc { 12345 };
    cout << "  subtract_with_carry: ";
    for (int i { 0 }; i < 4; ++i) { cout << swc() << ' '; }
    cout << "\n\n";

    // --- 4. Engine adapter: shuffle_order changes the order ---
    cout << "-- 4. engine adapter --\n";
    shuffle_order_engine<mt19937, 32> shuffled { 12345 };
    cout << "  shuffle_order<mt19937,32>(12345): ";
    for (int i { 0 }; i < 4; ++i) { cout << shuffled() << ' '; }
    cout << "  (same base engine, different order)\n\n";

    // --- 5. Distribution + engine + bind + ranges::generate ---
    cout << "-- 5. generating random numbers --\n";
    mt19937 engine2 { 12345 };
    uniform_int_distribution<int> distribution { 1, 99 };
    cout << "  distribution(engine2): ";
    for (int i { 0 }; i < 5; ++i) { cout << distribution(engine2) << ' '; }
    cout << '\n';
    auto generator { bind(distribution, engine2) };
    vector<int> values(10);
    generate(begin(values), end(values), generator);
    cout << "  bind + generate -> ";
    for (int v : values) { cout << v << ' '; }
    cout << '\n';

    // --- 6. Passing generators: function, invocable template, auto ---
    cout << "-- 6. passing generators --\n";
    auto makeGen { [] {
        mt19937 e { 99 };
        uniform_int_distribution<int> d { 1, 6 };
        return bind(d, e);
    } };
    { // std::function
        vector<int> v(5);
        const function<int()>& g { makeGen() };
        generate(begin(v), end(v), g);
        cout << "  via std::function:      ";
        for (int x : v) { cout << x << ' '; }
        cout << '\n';
    }
    { // abbreviated template (auto)
        vector<int> v(5);
        const auto& g { makeGen() };
        generate(begin(v), end(v), g);
        cout << "  via const auto&:        ";
        for (int x : v) { cout << x << ' '; }
        cout << '\n';
    }
    cout << '\n';

    // --- 7. Distributions: statistics with a fixed-seed engine ---
    cout << "-- 7. distributions (100000 samples each) --\n";
    const int N { 100'000 };
    {
        mt19937 e { 7 };
        uniform_int_distribution<int> d { 1, 99 };
        long sum { 0 };
        for (int i { 0 }; i < N; ++i) { sum += d(e); }
        cout << "  uniform_int(1,99)   mean = " << static_cast<double>(sum) / N << '\n';
    }
    {
        mt19937 e { 7 };
        normal_distribution<double> d { 50, 10 };
        long sum { 0 };
        for (int i { 0 }; i < N; ++i) { sum += static_cast<int>(d(e)); }
        cout << "  normal(50,10)       mean = " << static_cast<double>(sum) / N << '\n';
    }
    {
        mt19937 e { 7 };
        bernoulli_distribution d { 0.5 };
        int trues { 0 };
        for (int i { 0 }; i < N; ++i) { if (d(e)) { ++trues; } }
        cout << "  bernoulli(0.5)      true = " << trues << " of " << N << '\n';
    }
    {
        mt19937 e { 7 };
        binomial_distribution<int> d { 10, 0.5 };
        long sum { 0 };
        for (int i { 0 }; i < N; ++i) { sum += d(e); }
        cout << "  binomial(10,0.5)    mean = " << static_cast<double>(sum) / N << " (expect 5)\n";
    }
    {
        mt19937 e { 7 };
        poisson_distribution<int> d { 4.0 };
        long sum { 0 };
        for (int i { 0 }; i < N; ++i) { sum += d(e); }
        cout << "  poisson(4.0)        mean = " << static_cast<double>(sum) / N << " (expect 4)\n";
    }
    {
        mt19937 e { 7 };
        exponential_distribution<double> d { 1.0 };
        double sum { 0 };
        for (int i { 0 }; i < N; ++i) { sum += d(e); }
        cout << "  exponential(1.0)    mean = " << sum / N << " (expect 1)\n";
    }
    {
        mt19937 e { 7 };
        discrete_distribution<int> d { { 1, 1, 1, 1, 6 } }; // weights
        int hits { 0 };
        for (int i { 0 }; i < N; ++i) { if (d(e) == 4) { ++hits; } }
        cout << "  discrete({1,1,1,1,6}) P(4) = " << static_cast<double>(hits) / N << " (expect 0.6)\n";
    }

    // --- 8. ASCII histogram: uniform vs normal (the book's Figures 23.1/23.2) ---
    cout << "\n-- 8. histograms (100000 samples, 20 buckets of 5) --\n";
    auto drawHistogram = [](auto& dist, auto& eng, const char* title) {
        map<int, int> hist;
        for (int i { 0 }; i < 100'000; ++i) {
            int value { static_cast<int>(dist(eng)) };
            if (value >= 1 && value <= 100) { ++hist[value / 5]; }
        }
        int maxCount { 0 };
        for (const auto& [bucket, count] : hist) { maxCount = max(maxCount, count); }
        cout << "  " << title << '\n';
        for (int b { 0 }; b < 20; ++b) {
            int count { hist[b] };
            int bar { maxCount > 0 ? count * 40 / maxCount : 0 };
            cout << "  " << (b * 5 + 1) / 10 << (b * 5 + 1) % 10 << '-';
            cout.width(2);
            cout << (b + 1) * 5 - 1 << " |";
            for (int i { 0 }; i < bar; ++i) { cout << '#'; }
            cout << '\n';
        }
    };
    {
        mt19937 e { 42 };
        uniform_int_distribution<int> d { 1, 99 };
        drawHistogram(d, e, "uniform_int(1,99): flat like Figure 23.1");
    }
    {
        mt19937 e { 42 };
        normal_distribution<double> d { 50, 10 };
        drawHistogram(d, e, "normal(50,10): bell curve like Figure 23.2");
    }

    // --- 9. Interactive dice loop (Exercise 23-1 style) ---
    cout << "\n-- 9. throw dice (Exercise 23-1 style) --\n";
    auto createDiceValueGenerator { [] {
        mt19937 engine { 2024 }; // fixed seed so the demo is reproducible
        uniform_int_distribution<int> die { 1, 6 };
        return bind(die, engine);
    } };
    auto dice { createDiceValueGenerator() };
    for (;;) {
        cout << "Throw dice? (y/n): " << flush;
        string answer;
        getline(cin, answer);
        cout << answer << '\n'; // echo as a terminal would
        if (answer != "y") {
            cout << "  stopping.\n";
            break;
        }
        cout << "  die 1 = " << dice() << ", die 2 = " << dice() << '\n';
    }

    return 0;
}
