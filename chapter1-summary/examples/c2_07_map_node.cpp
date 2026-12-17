#include <iostream>
#include <map>
#include <string>

int main() {
    std::map<int, std::string> race{{1,"Mario"},{2,"Luigi"},{3,"Peach"}};
    auto node = race.extract(1); // detach node; no payload copy
    if (!node.empty()) {
        node.key() = 4;           // keys are editable while detached
        race.insert(std::move(node));
    }
    for (const auto& [place, driver] : race) std::cout << place << ": " << driver << '\n';
}
