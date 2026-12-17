#include <iostream>
#include <string>
#include <unordered_map>

struct Coord { int x; int y; };
struct CoordHash {
    std::size_t operator()(const Coord& p) const noexcept {
        return std::hash<int>{}(p.x) ^ (std::hash<int>{}(p.y) << 1);
    }
};
struct CoordEqual {
    bool operator()(const Coord& a, const Coord& b) const noexcept {
        return a.x == b.x && a.y == b.y;
    }
};

int main() {
    std::unordered_map<Coord, std::string, CoordHash, CoordEqual> labels;
    labels.emplace(Coord{3, 4}, "origin marker");
    std::cout << labels.at(Coord{3, 4}) << '\n';
}
