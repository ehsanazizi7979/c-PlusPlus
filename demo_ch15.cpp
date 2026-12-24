// Chapter 15 live demo: Move Semantics in Types of the C++ Standard Library
// Compile: g++ -std=c++20 -O0 -pthread demo_ch15.cpp -o demo_ch15
#include <algorithm>
#include <array>
#include <cassert>
#include <fstream>
#include <future>
#include <iostream>
#include <iterator>
#include <list>
#include <memory>
#include <optional>
#include <sstream>
#include <string>
#include <thread>
#include <type_traits>
#include <utility>
#include <vector>

static void show(const std::string& label, const std::string& s)
{
    std::cout << "  " << label << " capa: " << s.capacity() << " ('" << s << "')\n";
}

static std::list<std::string> createAndInsert()
{
    std::list<std::string> coll{"alpha", "beta", "gamma"};
    return coll;                           // implicit move if not elided
}

static std::pair<int, const char*> makePairDemo()
{
    return std::make_pair(42, "hello");    // decay_t: pair<int, const char*>
}

static void sinkUnique(std::unique_ptr<std::string> p)   // takes ownership by value
{
    (void)p;
}

static void storeData(std::ofstream fstrm)              // takes ownership of file
{
    fstrm << 42 << '\n';
}

static void doThis(const std::string& arg)
{
    std::cout << "  doThis(): " << arg << '\n';
}

static void doThat(const std::string& arg)
{
    std::cout << "  doThat(): " << arg << '\n';
}

static void getValue(std::promise<std::string> p)
{
    std::string ret{"vote"};
    p.set_value_at_thread_exit(std::move(ret));
}

int main()
{
    std::cout << "=== Chapter 15 live demo: Move Semantics in the Standard Library ===\n\n";

    std::cout << "[15.1] String assignments and capacity (SSO / move assignment):\n";
    std::string s0;
    std::string s1{"short"};
    std::string s2{"a string with an extraordinarily long value"};
    show("s0", s0);
    show("s1", s1);
    show("s2", s2);
    std::string s3{std::move(s1)};
    std::string s4{std::move(s2)};
    show("s1 after move", s1);
    show("s2 after move", s2);
    show("s3", s3);
    show("s4", s4);
    std::string s5{"quite a reasonable value"};
    show("s5", s5);
    s4 = std::move(s5);                    // capacity of s4 may shrink
    show("s4 after move-assign", s4);
    show("s5 after move-assign", s5);

    std::cout << "\n[15.2.1] Container whole-object moves (constant complexity for move ctor):\n";
    std::list<std::string> lc = createAndInsert();
    std::list<std::string> lc2{std::move(lc)};
    std::vector<std::string> vc{"one", "two", "three"};
    std::cout << "  after list move ctor: lc.size()=" << lc.size()
              << ", lc2.size()=" << lc2.size() << '\n';
    std::vector<std::string> vc2{"x", "y"};
    vc = std::move(vc2);                   // move assignment: destroys old elements
    std::cout << "  after vector move-assign: vc.size()=" << vc.size()
              << ", vc2.size()=" << vc2.size() << '\n';

    std::cout << "\n[15.2.2] push_back (rvalue overload) and emplace_back (perfect forwarding):\n";
    std::vector<std::string> items;
    std::string elem{"a long string to see whether it gets moved"};
    items.push_back(elem);                 // copies
    items.push_back(std::move(elem));      // moves
    items.emplace_back(5, 'x');            // constructs in place
    std::cout << "  items.size()=" << items.size()
              << ", elem after move='" << elem << "'\n";

    std::cout << "\n[15.2.3] std::array<> must move element by element:\n";
    std::array<double, 1000> arrD{};
    arrD[0] = 3.14;
    auto arrD2{std::move(arrD)};           // still copies all doubles
    std::cout << "  array<double> move: arrD[0]=" << arrD[0]
              << ", arrD2[0]=" << arrD2[0] << '\n';
    std::array<std::string, 3> arrS{"a short string with heap storage",
                                    "another long string with heap storage",
                                    "third long string with heap storage"};
    auto arrS2{std::move(arrS)};           // moves string by string
    std::cout << "  array<string> move: arrS[0]='" << arrS[0]
              << "', arrS2[0]='" << arrS2[0] << "'\n";

    std::cout << "\n[15.3.1] std::pair<> and std::make_pair<> with decay:\n";
    std::pair<std::string, std::string> p1{"some value", "some other value"};
    auto p2{p1};
    auto p3{std::move(p1)};
    std::cout << "  p1: '" << p1.first << "'/'" << p1.second << "'\n"
              << "  p2: '" << p2.first << "'/'" << p2.second << "'\n"
              << "  p3: '" << p3.first << "'/'" << p3.second << "'\n";
    int val = 42;
    std::string s1p{"value of s1"};
    std::pair<std::string, std::string> p4{std::to_string(val), std::move(s1p)};
    std::cout << "  s1p: '" << s1p << "'\n"
              << "  p4: '" << p4.first << "'/'" << p4.second << "'\n";
    auto p5 = makePairDemo();
    static_assert(std::is_same_v<decltype(p5), std::pair<int, const char*>>);
    std::cout << "  make_pair(42, \"hello\") -> pair<int, const char*>: "
              << p5.first << '/' << p5.second << '\n';

    std::cout << "\n[15.3.2] std::optional<> ref-qualified operator*()/value():\n";
    std::optional<std::string> os;
    std::string longstr = "a very very very long string";
    os = std::move(longstr);               // moves into optional
    std::string copyFromOpt = *os;         // lvalue optional -> copies
    std::vector<std::string> coll;
    coll.push_back(std::move(os).value()); // rvalue optional -> moves (&& overload)
    std::cout << "  os still has_value()=" << bool(os)
              << ", value now '" << os.value() << "' (unspecified)\n"
              << "  copied '" << copyFromOpt << "', moved into coll '"
              << coll[0] << "'\n";

    std::cout << "\n[15.4.1] std::shared_ptr<> copy vs. move (atomic owner counter):\n";
    std::shared_ptr<int> sp1;
    {
        auto sp2 = std::make_shared<int>(42);
        sp1 = sp2;                         // increments use_count
        std::cout << "  after copy: use_count=" << sp1.use_count() << '\n';
        *sp2 = 77;
    }
    std::cout << "  sp1 owns " << *sp1 << ", use_count=" << sp1.use_count() << '\n';
    auto sp3 = std::move(sp1);             // cheap move, no atomic increment
    std::cout << "  after move: sp1=" << (sp1 ? "non-null" : "null")
              << ", *sp3=" << *sp3 << ", use_count=" << sp3.use_count() << '\n';

    std::cout << "\n[15.4.2] std::unique_ptr<> returning & moving into containers:\n";
    auto makeUnique = [](int n) {
        static long id{0};
        return std::make_unique<std::string>("obj" + std::to_string(n + ++id));
    };
    std::vector<std::unique_ptr<std::string>> upColl;
    std::unique_ptr<std::string> up = makeUnique(0);
    std::cout << "  returned '" << *up << "'\n";
    upColl.push_back(std::move(up));
    std::cout << "  after push_back(std::move(up)): up="
              << (up ? "still owns" : "null") << ", coll[0]='"
              << *upColl[0] << "'\n";
    sinkUnique(std::move(upColl[0]));       // by-value sink takes ownership
    std::cout << "  after by-value sink: coll[0]="
              << (upColl[0] ? "still owns" : "null") << '\n';

    std::cout << "\n[15.5] IOStreams: moving ofstream and temporary streams:\n";
    const std::string tmp = "/tmp/ch15_iostream.tmp";
    std::ofstream outFile(tmp);
    if (!outFile) { std::cerr << "can't open " << tmp << '\n'; return 1; }
    storeData(std::move(outFile));          // by value takes ownership, closes file
    if (outFile.is_open()) outFile.close(); // ensure closed either way
    std::ifstream inFile(tmp);
    int readBack = 0;
    inFile >> readBack;
    std::cout << "  read back from moved-to file: " << readBack << '\n';
    std::ofstream(tmp) << "temporary stream\n"; // C++11 rvalue stream overload
    std::string name = "Tina Turner", first, last;
    std::istringstream{name} >> first >> last;
    std::cout << "  temporary istringstream parsed: '" << first << "' '" << last << "'\n";

    std::cout << "\n[15.6.1] std::vector<std::jthread> (move-only threads):\n";
    std::vector<std::jthread> threads;
    std::string arg{"Black Lives Matter"};
    threads.emplace_back(doThis, arg);            // copies arg
    threads.emplace_back(doThat, std::move(arg)); // moves arg
    for (auto& t : threads) t.join();

    std::cout << "\n[15.6.2] std::promise / std::future (move-only synchronization):\n";
    std::vector<std::future<std::string>> results;
    std::promise<std::string> p;
    std::future<std::string> f{p.get_future()};
    results.push_back(std::move(f));
    std::jthread worker{getValue, std::move(p)};
    std::cout << "  moved-from f.valid()=" << f.valid()
              << ", results[0].valid()=" << results[0].valid() << '\n';
    for (auto& fut : results) std::cout << "  future result: " << fut.get() << '\n';

    std::cout << "\nAll calls completed successfully.\n";
}
