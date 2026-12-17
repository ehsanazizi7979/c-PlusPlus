#include <iostream>
#include <map>
#include <string>

int main() {
    std::map<std::string, int> primary{{"alpha", 1}, {"shared", 10}};
    std::map<std::string, int> incoming{{"beta", 2}, {"shared", 20}};
    primary.merge(incoming);
    std::cout << "moved keys: alpha, beta; retained collision: " << primary.at("shared")
              << "; source entries left: " << incoming.size() << '\n';
}
