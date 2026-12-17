// Recipe 2: if / switch with initializers — tight scopes
#include <iostream>
#include <map>
#include <mutex>

int main() {
    std::map<char,int> character_map{{'a',1},{'b',2}};
    char c = 'a';
    // C++17: itr lives only inside if/else
    if (auto itr = character_map.find(c); itr != character_map.end()) {
        std::cout << "found '" << c << "' -> " << itr->second << "\n";
    } else {
        std::cout << "not found\n";
    }
    // switch with initializer
    char key = 'w';
    switch (char k = key; k) {
        case 'a': std::cout << "move_left\n"; break;
        case 's': std::cout << "move_back\n"; break;
        case 'w': std::cout << "move_fwd\n"; break;
        case 'd': std::cout << "move_right\n"; break;
        case 'q': std::cout << "quit_game\n"; break;
        default:  std::cout << "invalid input: " << k << "\n";
    }
    // lock_guard scoped to if
    std::mutex my_mutex;
    if (std::lock_guard<std::mutex> lg{my_mutex}; true) {
        std::cout << "critical section (mutex locked here, unlocked after })\n";
    }
    return 0;
}
