#include <functional>
#include <iostream>
#include <string>
#include <vector>
int main() {
    std::vector<int> values;
    std::vector<std::function<void(int)>> observers;
    observers.emplace_back([&](int x) { values.push_back(x); });
    observers.emplace_back([](int x) { std::cout << "observed " << x << '\n'; });
    for (int x : {2, 4, 6}) for (auto& observe : observers) observe(x);
    std::cout << "stored=" << values.size() << '\n';
}
