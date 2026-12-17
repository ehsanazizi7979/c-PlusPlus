#include <iostream>
#include <string>
#include <unordered_map>

int main() {
    std::unordered_map<std::string, int> counts;
    counts.max_load_factor(0.7f);
    counts.reserve(1000);
    for (int i = 0; i < 1000; ++i) ++counts["group-" + std::to_string(i % 10)];
    std::cout << "buckets: " << counts.bucket_count() << ", load factor: "
              << counts.load_factor() << ", group-0: " << counts.at("group-0") << '\n';
}
