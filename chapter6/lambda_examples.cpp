// Companion code for the Chapter 6 summary (Items 31-34).
//
// Original, short examples on lambda captures, init capture, generic lambdas,
// and lambdas versus std::bind. Each check is run-time and prints its result.
// If the program prints "All Chapter 6 checks passed.", every check held.
//
// Build and run:
//   g++ -std=c++14 -Wall -Wextra -pedantic -o lambda_examples lambda_examples.cpp
//   ./lambda_examples

#include <cstddef>
#include <functional>
#include <iostream>
#include <memory>
#include <string>
#include <tuple>
#include <type_traits>
#include <utility>
#include <vector>

#define CHECK(cond)                                                              \
    do {                                                                         \
        if (!(cond)) {                                                           \
            std::cerr << "check failed: " #cond " (line " << __LINE__ << ")\n";  \
            return 1;                                                            \
        }                                                                        \
    } while (0)

// Namespace-scope state. Lambdas can use these without capturing them.
static int g_bias = 10;
static int g_now = 100;
int getNow() { return g_now; }

// Counts copies and moves, so tests can tell which operation ran.
struct Tracer {
    static int copies;
    static int moves;
    int v;
    explicit Tracer(int x) : v(x) {}
    Tracer(const Tracer& o) : v(o.v) { ++copies; }
    Tracer(Tracer&& o) noexcept : v(o.v) { ++moves; }
    Tracer& operator=(const Tracer&) = delete;
    Tracer& operator=(Tracer&&) = delete;
};
int Tracer::copies = 0;
int Tracer::moves = 0;

void resetCounts() {
    Tracer::copies = 0;
    Tracer::moves = 0;
}

// ---------------------------------------------------------------------------
// Item 31: avoid default capture modes
// ---------------------------------------------------------------------------

// A default by-value capture inside a member function captures `this`
// (a pointer), not the member. The member is read through that pointer.
class Scaler {
public:
    explicit Scaler(int f) : factor(f) {}

    std::function<int(int)> byDefaultCapture() const {
        return [=](int x) { return x * factor; };          // captures this
    }

    std::function<int(int)> byExplicitCopy() const {
        return [f = factor](int x) { return x * f; };      // copies the value
    }

    int factor;
};

int checkItem31() {
    std::cout << "Item 31: default capture modes\n";

    // An explicit by-value capture takes a snapshot at closure creation.
    int threshold = 5;
    auto isBig = [threshold](int x) { return x > threshold; };
    threshold = 100;
    CHECK(isBig(6));          // still compares with the snapshot, 5

    // An explicit by-reference capture sees later changes.
    int limit = 3;
    auto under = [&limit](int x) { return x < limit; };
    limit = 10;
    CHECK(under(5));

    // [=] here captures nothing, because g_bias is not a local variable.
    // The lambda reads the live global value.
    auto withBias = [=](int x) { return x + g_bias; };
    g_bias = 20;
    CHECK(withBias(1) == 21);

    // The member-function case: [=] captures this, so changes show through.
    Scaler s(2);
    auto byDefault = s.byDefaultCapture();
    auto byCopy = s.byExplicitCopy();
    CHECK(byDefault(3) == 6 && byCopy(3) == 6);
    s.factor = 5;
    CHECK(byDefault(3) == 15);   // pointer capture: sees the new factor
    CHECK(byCopy(3) == 6);       // value capture: keeps the old factor

    // Hazard, not run: a by-reference capture that outlives its local.
    //   std::function<int(int)> bad;
    //   { int divisor = 5; bad = [&](int v) { return v % divisor; }; }
    //   bad(10);   // undefined behavior: divisor no longer exists

    std::cout << "  explicit captures snapshot or reference as written; [=] captures this or nothing: ok\n";
    return 0;
}

// ---------------------------------------------------------------------------
// Item 32: init capture moves objects into closures
// ---------------------------------------------------------------------------

int checkItem32() {
    std::cout << "Item 32: init capture\n";

    // A move-only unique_ptr moves into the closure.
    auto pw = std::make_unique<int>(41);
    auto f = [p = std::move(pw)]() { return *p + 1; };
    CHECK(pw == nullptr);
    CHECK(f() == 42);

    // The closure holds a move-only object, so the closure is move-only too.
    CHECK(!std::is_copy_constructible<decltype(f)>::value);

    // A tracked object moves in with no copies. The move count may be
    // more than one, because a closure can be move-constructed on return.
    resetCounts();
    Tracer t(7);
    auto g = [t = std::move(t)]() { return t.v; };
    CHECK(Tracer::copies == 0);
    CHECK(Tracer::moves >= 1);
    CHECK(g() == 7);

    // An init capture can hold the result of an expression, evaluated once.
    int calls = 0;
    auto make = [&calls]() { ++calls; return 5; };
    auto h = [n = make()]() { return n * 2; };
    CHECK(calls == 1);
    CHECK(h() == 10 && h() == 10);
    CHECK(calls == 1);

    // C++11 emulation: std::bind stores the moved argument, and the lambda
    // receives it by reference.
    auto pw2 = std::make_unique<int>(9);
    auto bound = std::bind(
        [](const std::unique_ptr<int>& p) { return *p * 2; },
        std::move(pw2));
    CHECK(pw2 == nullptr);
    CHECK(bound() == 18);

    std::cout << "  unique_ptr and tracked objects move into closures; init capture evaluates once: ok\n";
    return 0;
}

// ---------------------------------------------------------------------------
// Item 33: decltype on auto&& parameters to std::forward them
// ---------------------------------------------------------------------------

std::string classify(int&) { return "lvalue"; }
std::string classify(int&&) { return "rvalue"; }

int checkItem33() {
    std::cout << "Item 33: auto&& and forwarding in generic lambdas\n";

    // Without forwarding, a named parameter is always an lvalue.
    auto noForward = [](auto&& x) { return classify(x); };
    CHECK(noForward(1) == "lvalue");

    // With decltype, the parameter's category reaches the callee.
    auto perfect = [](auto&& x) { return classify(std::forward<decltype(x)>(x)); };
    int n = 1;
    CHECK(perfect(n) == "lvalue");
    CHECK(perfect(2) == "rvalue");

    // The variadic form forwards every argument. The tuple is built from
    // the forwarded values: a copy for lvalues, a move for rvalues.
    auto pack = [](auto&&... xs) {
        return std::make_tuple(std::forward<decltype(xs)>(xs)...);
    };

    resetCounts();
    Tracer a(1);
    auto tupleFromLvalue = pack(a);
    CHECK(Tracer::copies == 1);           // exactly one copy from the lvalue
    CHECK(std::get<0>(tupleFromLvalue).v == 1);

    resetCounts();
    auto tupleFromRvalue = pack(Tracer(2));
    CHECK(Tracer::copies == 0);           // rvalue: no copies
    CHECK(Tracer::moves >= 1);
    CHECK(std::get<0>(tupleFromRvalue).v == 2);

    std::cout << "  decltype(x) keeps the lvalue or rvalue category; variadic packs forward: ok\n";
    return 0;
}

// ---------------------------------------------------------------------------
// Item 34: prefer lambdas to std::bind
// ---------------------------------------------------------------------------

enum class Sound { Beep, Siren, Whistle };

struct AlarmCall {
    int at;
    Sound s;
    int secs;
    int volume;   // -1 for the three-argument overload
};
std::vector<AlarmCall> g_alarms;

// Overloads: the lambda picks one by normal overload resolution. std::bind
// needs an explicit cast to choose one.
void setAlarm(int at, Sound s, int secs) { g_alarms.push_back({at, s, secs, -1}); }
void setAlarm(int at, Sound s, int secs, int volume) { g_alarms.push_back({at, s, secs, volume}); }

struct Widget {
    int size;
};

Widget compress(const Widget& w, int level) {
    return Widget{w.size / level};
}

// Stores a callable that is polymorphic: its call operator is a template.
struct PolyCounter {
    int* calls;
    template <typename T>
    void operator()(const T&) const { ++*calls; }
};

int checkItem34() {
    std::cout << "Item 34: lambdas versus std::bind\n";
    using namespace std::placeholders;
    using Set3 = void (*)(int, Sound, int);

    // The lambda calls the three-argument overload.
    g_alarms.clear();
    g_now = 100;
    auto setSoundL = [](Sound s) { setAlarm(g_now + 60, s, 30); };
    setSoundL(Sound::Siren);
    CHECK(g_alarms.size() == 1);
    CHECK(g_alarms[0].at == 160 && g_alarms[0].s == Sound::Siren && g_alarms[0].secs == 30);

    // The bind version needs a cast to pick the overload. The nested bind
    // defers the addition until the call, so g_now is read at call time.
    auto setSoundB = std::bind(
        static_cast<Set3>(setAlarm),
        std::bind(std::plus<>(), std::bind(getNow), 60),
        _1,
        30);
    g_alarms.clear();
    g_now = 200;
    setSoundB(Sound::Beep);
    CHECK(g_alarms.size() == 1 && g_alarms[0].at == 260);

    // Binding a value instead of a call evaluates it once, at bind time.
    // This is the mistake to avoid: the alarm time is frozen.
    auto frozenB = std::bind(static_cast<Set3>(setAlarm), g_now + 60, _1, 30);
    g_now = 300;
    g_alarms.clear();
    frozenB(Sound::Beep);
    CHECK(g_alarms[0].at == 260);  // 200 + 60, frozen when bound
    auto liveL = [](Sound s) { setAlarm(g_now + 60, s, 30); };
    g_alarms.clear();
    liveL(Sound::Beep);
    CHECK(g_alarms[0].at == 360);  // 300 + 60, read at call time

    // The overloads cause no trouble for the lambda. Four arguments are
    // selected by the call, so the four-argument form is used directly.
    g_alarms.clear();
    setAlarm(1, Sound::Whistle, 5, 3);
    CHECK(g_alarms[0].volume == 3);

    // bind copies its arguments, so a later change to w is not seen.
    // A lambda capture by value does the same. A reference capture sees it.
    Widget w{100};
    auto rateB = std::bind(compress, w, _1);
    auto rateL = [w](int level) { return compress(w, level); };
    auto rateRef = [&w](int level) { return compress(w, level); };
    w.size = 500;
    CHECK(rateB(2).size == 50);
    CHECK(rateL(2).size == 50);
    CHECK(rateRef(2).size == 250);

    // A polymorphic function object binds, and the bind object accepts any type.
    int calls = 0;
    PolyCounter pc{&calls};
    auto boundPW = std::bind(pc, _1);
    boundPW(1930);
    boundPW(nullptr);
    boundPW("Rosebud");
    CHECK(calls == 3);

    // The same thing with a generic lambda.
    calls = 0;
    auto lamPW = [pc](const auto& param) { pc(param); };
    lamPW(1930);
    lamPW(nullptr);
    lamPW("Rosebud");
    CHECK(calls == 3);

    // A range check written both ways. The results agree for every value.
    int lowVal = 3, highVal = 7;
    auto betweenL = [lowVal, highVal](const auto& val) {
        return lowVal <= val && val <= highVal;
    };
    auto betweenB = std::bind(
        std::logical_and<>(),
        std::bind(std::less_equal<>(), lowVal, _1),
        std::bind(std::less_equal<>(), _1, highVal));
    for (int v = -1; v <= 11; ++v) {
        CHECK(betweenL(v) == betweenB(v));
        CHECK(betweenL(v) == (v >= 3 && v <= 7));
    }

    std::cout << "  lambdas read values at call time, pick overloads directly, and show their captures; bind needs casts and freezes arguments: ok\n";
    return 0;
}

// ---------------------------------------------------------------------------
int main() {
    if (checkItem31() != 0) return 1;
    if (checkItem32() != 0) return 1;
    if (checkItem33() != 0) return 1;
    if (checkItem34() != 0) return 1;
    std::cout << "\nAll Chapter 6 checks passed.\n";
    return 0;
}
