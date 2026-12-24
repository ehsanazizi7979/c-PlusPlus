// Chapter 13 live demo: Move-Only Types
// Compile: g++ -std=c++20 -O0 -pthread demo_ch13.cpp -o demo_ch13
#include <fstream>
#include <future>
#include <iostream>
#include <memory>
#include <string>
#include <thread>
#include <utility>
#include <vector>

class MoveOnly {
    static inline int nextId = 1;
    int id;
    bool owns{true};
public:
    MoveOnly() : id{nextId++} {}
    explicit MoveOnly(std::string label) : id{nextId++}, name{std::move(label)} {}
    std::string name;
    bool ownsResource() const { return owns; }
    int getId() const { return id; }
    void close() { owns = false; }      // explicitly release the resource

    MoveOnly(const MoveOnly&) = delete;
    MoveOnly& operator=(const MoveOnly&) = delete;
    MoveOnly(MoveOnly&& other) noexcept
        : id{other.id}, owns{other.owns}, name{std::move(other.name)} {
        other.owns = false;
        other.id = -1;
    }
    MoveOnly& operator=(MoveOnly&& other) noexcept {
        if (this != &other) {
            id = other.id; owns = other.owns; name = std::move(other.name);
            other.owns = false; other.id = -1;
        }
        return *this;
    }
};

static void sinkByValue(MoveOnly arg)
{
    std::cout << "  sinkByValue: took ownership of id=" << arg.getId()
              << ", owns=" << arg.ownsResource() << '\n';
}
static void sinkByRRef(MoveOnly&& arg)
{
    std::cout << "  sinkByRRef(MoveOnly&&): might take ownership (caller ensures release)\n";
    (void)arg;
}
static MoveOnly source()
{
    MoveOnly mo{"created-in-source"};
    return mo;                      // implicit move (or NRVO) to caller
}

int main()
{
    std::cout << "=== Chapter 13 live demo: Move-Only Types ===\n\n";

    std::cout << "[13.1.2] Using a move-only type in a vector:\n";
    std::vector<MoveOnly> coll;
    coll.push_back(MoveOnly{});                     // temporary moved in
    MoveOnly mo{"lvalue-mo"};
    coll.push_back(std::move(mo));                  // explicit std::move()
    std::cout << "  coll.size()=" << coll.size() << ", mo.ownsResource()=" << mo.ownsResource() << '\n';
    std::cout << "  iterate by const&: ";
    for (const auto& elem : coll) std::cout << elem.getId() << (elem.ownsResource() ? "(owns) " : "(empty) ");
    std::cout << '\n';

    std::cout << "  move element out of vector: ";
    mo = std::move(coll[0]);
    std::cout << "mo.id=" << mo.getId() << ", coll[0].ownsResource()=" << coll[0].ownsResource()
              << " (element still in vector, moved-from)\n";

    std::vector<MoveOnly> coll2;
    for (auto& elem : coll) coll2.push_back(std::move(elem));   // non-const ref + std::move
    std::cout << "  after loop move: coll2.size()=" << coll2.size()
              << ", coll elements still present=" << coll.size() << '\n';

    std::cout << "\n[13.1.3] Passing move-only objects to sink functions:\n";
    MoveOnly a{"sink-value"};
    sinkByValue(std::move(a));                      // ownership clearly transferred
    std::cout << "  a.ownsResource()=" << a.ownsResource() << '\n';
    MoveOnly b{"sink-rref"};
    sinkByRRef(std::move(b));                       // might or might not take ownership
    b.close();                                      // ensure resource is released
    std::cout << "  after b.close(): b.ownsResource()=" << b.ownsResource() << '\n';
    std::cout << "  sinkByValue(lvalue) / initializer_list / for(auto elem : coll) -> ERROR (see errors file)\n";

    std::cout << "\n[13.1.4] Returning move-only objects by value:\n";
    MoveOnly created{source()};
    std::cout << "  source() -> name=\"" << created.name << "\", id=" << created.getId() << '\n';
    MoveOnly created2{MoveOnly{"prvalue"}};         // C++17 guaranteed copy elision
    std::cout << "  prvalue init -> name=\"" << created2.name << "\"\n";

    std::cout << "\n[13.1.5] Checking 'owns nothing / moved-from' states in the standard library:\n";
    auto up = std::make_unique<std::string>("heap resource");
    std::cout << "  unique_ptr before move: " << static_cast<bool>(up) << " (*up=\"" << *up << "\")\n";
    auto up2 = std::move(up);
    std::cout << "  unique_ptr after move:  up=" << static_cast<bool>(up)
              << ", up2=" << static_cast<bool>(up2) << " (*up2=\"" << *up2 << "\")\n";
    up.reset();

    std::ofstream ofs{"/tmp/ch13_demo_file.txt"};
    std::cout << "  ofstream before move: is_open()=" << ofs.is_open() << '\n';
    std::ofstream ofs2{std::move(ofs)};
    std::cout << "  ofstream after move:  ofs.is_open()=" << ofs.is_open()
              << ", ofs2.is_open()=" << ofs2.is_open() << '\n';

    std::thread t{[] {}};
    std::cout << "  thread before move: joinable()=" << t.joinable() << '\n';
    std::thread t2{std::move(t)};
    std::cout << "  thread after move:  t.joinable()=" << t.joinable()
              << ", t2.joinable()=" << t2.joinable() << '\n';
    t2.join();

    std::future<int> fut = std::async(std::launch::deferred, [] { return 42; });
    std::cout << "  future before move: valid()=" << fut.valid() << '\n';
    std::future<int> fut2{std::move(fut)};
    std::cout << "  future after move:  fut.valid()=" << fut.valid()
              << ", fut2.valid()=" << fut2.valid() << ", value=" << fut2.get() << '\n';

    std::cout << "\nAll calls completed successfully.\n";
}
