#include <iostream>
#include <string_view>
#include <vector>

std::vector<std::string_view> fields(std::string_view line, char delimiter) {
    std::vector<std::string_view> out;
    while (true) {
        const auto pos = line.find(delimiter);
        out.push_back(line.substr(0, pos));
        if (pos == std::string_view::npos) break;
        line.remove_prefix(pos + 1);
    }
    return out;
}

int main() {
    const std::string_view row = "Frankfurt;DE;60311";
    for (auto field : fields(row, ';')) std::cout << '[' << field << "] ";
    std::cout << '\n';
}
