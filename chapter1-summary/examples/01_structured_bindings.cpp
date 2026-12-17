// Recipe 1: Structured bindings — unpack pair / tuple / struct / map
#include <iostream>
#include <utility>
#include <tuple>
#include <string>
#include <vector>
#include <map>
#include <chrono>

std::pair<int,int> divide_remainder(int dividend, int divisor) {
    return {dividend / divisor, dividend % divisor};
}
std::tuple<std::string, std::chrono::system_clock::time_point, unsigned>
stock_info(const std::string &name) {
    return {name, std::chrono::system_clock::now(), 150u};
}
struct employee { unsigned id; std::string name; std::string role; unsigned salary; };

int main() {
    // Before C++17: result.first / result.second
    const auto result = divide_remainder(16, 3);
    std::cout << "Before: 16 / 3 is " << result.first << " remainder " << result.second << "\n";

    // C++17: structured bindings
    auto [fraction, remainder] = divide_remainder(16, 3);
    std::cout << "After:  16 / 3 is " << fraction << " remainder " << remainder << "\n";

    const auto [name, valid_time, price] = stock_info("INTC");
    std::cout << "Stock " << name << " price " << price << "\n";

    std::vector<employee> employees{{1,"Ada","Dev",90000},{2,"Alan","QA",80000}};
    for (const auto &[id, ename, role, salary] : employees)
        std::cout << "Employee " << id << ": " << ename << " (" << role << ") $" << salary << "\n";

    std::map<std::string, std::size_t> pop{{"humans",7000000000},{"camels",24246291},{"sheep",1086881528}};
    for (const auto &[species, count] : pop)
        std::cout << "There are " << count << " " << species << " on this planet.\n";
    return 0;
}
