// Chapter 1, "std::optional" (p. 40-41) — the book's getData() example.
// Live-demo adaptation: std::println -> std::cout.
#include <iostream>
#include <optional>

std::optional<int> getData(bool giveIt)
{
    if (giveIt) {
        return 42;
    }
    return std::nullopt;  // or simply return {};
}

int main()
{
    std::optional<int> data1 { getData(true) };
    std::optional<int> data2 { getData(false) };

    std::cout << "data1.has_value = " << data1.has_value() << std::endl;
    if (!data2) {
        std::cout << "data2 has no value." << std::endl;
    }

    std::cout << "data1.value = " << data1.value() << std::endl;
    std::cout << "data1.value = " << *data1 << std::endl;

    std::cout << "data2.value = " << data2.value_or(0) << std::endl;
    return 0;
}
