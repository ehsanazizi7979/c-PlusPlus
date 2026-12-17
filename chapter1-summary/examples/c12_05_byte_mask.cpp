#include <cstddef>
#include <iostream>

int main() {
    std::byte flags{0b0101};
    const std::byte write_permission{0b0001};
    const std::byte execute_permission{0b0100};
    const bool can_write = (flags & write_permission) != std::byte{0};
    const bool can_execute = (flags & execute_permission) != std::byte{0};
    std::cout << "write=" << std::boolalpha << can_write
              << " execute=" << can_execute
              << " raw=" << std::to_integer<unsigned>(flags) << '\n';
}
