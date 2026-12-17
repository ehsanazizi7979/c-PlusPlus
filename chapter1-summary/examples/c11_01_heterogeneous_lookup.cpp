#include <iostream>
#include <map>
#include <string>
#include <string_view>

int main() {
    std::map<std::string, int, std::less<>> inventory{{"apples", 8}, {"pears", 3}};
    const std::string_view query = "apples";
    if (const auto it = inventory.find(query); it != inventory.end())
        std::cout << query << ": " << it->second << '\n';
}
