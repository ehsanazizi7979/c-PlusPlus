// Recipe 6: inline variables — header-only libraries (ODR-safe)
#include <iostream>
#include <string>

// foo_lib.hpp equivalent (single TU demo):
class process_monitor {
public:
    static const inline std::string standard_string{"some static globally available string"};
};
inline process_monitor global_process_monitor;

int main() {
    std::cout << process_monitor::standard_string << "\n";
    std::cout << "global monitor address: " << &global_process_monitor << "\n";
    // Before C++17 workaround: static function returning static ref (lazy init)
    // static std::string& s() { static std::string v{"..."}; return v; }
    return 0;
}
