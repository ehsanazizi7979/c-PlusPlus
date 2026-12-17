#include <charconv>
#include <iostream>
#include <string_view>
#include <system_error>

int main() {
    constexpr std::string_view text = "2048";
    int value{};
    const auto parsed = std::from_chars(text.data(), text.data() + text.size(), value);
    if (parsed.ec != std::errc{} || parsed.ptr != text.data() + text.size()) return 1;
    char buffer[32];
    const auto formatted = std::to_chars(buffer, buffer + sizeof buffer, value * 2);
    if (formatted.ec != std::errc{}) return 1;
    std::cout << "parsed: " << value << ", doubled: "
              << std::string_view(buffer, static_cast<std::size_t>(formatted.ptr - buffer)) << '\n';
}
