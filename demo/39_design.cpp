// Chapter 32 demo: design techniques in action.
// 1) The copy-and-swap idiom: an assignment that throws leaves the target unchanged.
// 2) RAII: a File-style guard that acquires on construction and frees on destruction.
// 3) Double dispatch: the Animal truth table via eats()/eatenBy().
// 4) A CRTP mixin (SelfDrivable) and the constrained SimpleWrapper.
// 5) Exercise 32-4's generic sum lambda for ints, doubles, and strings.
#include <cstdio>
#include <memory>
#include <stdexcept>
#include <string>
#include <utility>

/* ---- 1) Copy-and-swap (Chapter 9 idiom) ---- */
class CopyAndSwap {
public:
    CopyAndSwap() = default;
    explicit CopyAndSwap(std::string value, bool throwOnCopy = false)
        : m_value { std::move(value) }, m_throwOnCopy { throwOnCopy } {}
    CopyAndSwap(const CopyAndSwap& src)
        : m_value { src.m_value }, m_throwOnCopy { src.m_throwOnCopy } {
        if (m_throwOnCopy) { throw std::runtime_error { "copy failed" }; }
    }
    CopyAndSwap& operator=(CopyAndSwap rhs) noexcept {   // copy (may throw) ...
        swap(rhs);                                       // ... then noexcept swap
        return *this;
    }
    void swap(CopyAndSwap& other) noexcept {
        std::swap(m_value, other.m_value);
        std::swap(m_throwOnCopy, other.m_throwOnCopy);
    }
    const std::string& value() const { return m_value; }
private:
    std::string m_value;
    bool m_throwOnCopy { false };
};

/* ---- 2) RAII guard for a fake resource ---- */
static int s_liveResources { 0 };
class ResourceGuard {
public:
    ResourceGuard() { ++s_liveResources; }
    ~ResourceGuard() { --s_liveResources; }
    ResourceGuard(const ResourceGuard&) = delete;
    ResourceGuard& operator=(const ResourceGuard&) = delete;
    [[nodiscard]] static int liveCount() { return s_liveResources; }
};

/* ---- 3) Double dispatch: Bear, Fish, TRex ---- */
class Bear; class Fish; class TRex;
class Animal {
public:
    virtual ~Animal() = default;
    virtual bool eats(const Animal& prey) const = 0;
    virtual bool eatenBy(const Bear&) const = 0;
    virtual bool eatenBy(const Fish&) const = 0;
    virtual bool eatenBy(const TRex&) const = 0;
};
class Bear : public Animal {
public:
    bool eats(const Animal& prey) const override { return prey.eatenBy(*this); }
    bool eatenBy(const Bear&) const override { return false; }
    bool eatenBy(const Fish&) const override { return false; }
    bool eatenBy(const TRex&) const override { return true; }
};
class Fish : public Animal {
public:
    bool eats(const Animal& prey) const override { return prey.eatenBy(*this); }
    bool eatenBy(const Bear&) const override { return true; }
    bool eatenBy(const Fish&) const override { return true; }
    bool eatenBy(const TRex&) const override { return true; }
};
class TRex : public Animal {
public:
    bool eats(const Animal& prey) const override { return prey.eatenBy(*this); }
    bool eatenBy(const Bear&) const override { return false; }
    bool eatenBy(const Fish&) const override { return false; }
    bool eatenBy(const TRex&) const override { return true; }
};

/* ---- 4) CRTP mixin and a constrained wrapper ---- */
class Car {
public:
    void setSpeed(double speed) { m_speed = speed; }
    double speed() const { return m_speed; }
private:
    double m_speed { 0.0 };
};
template <typename Derived>
class SelfDrivable {
public:
    void drive() {
        auto& self { static_cast<Derived&>(*this) };
        self.setSpeed(1.2);
    }
};
class SelfDrivingCar : public SelfDrivable<SelfDrivingCar>, public Car { };

template <typename T> requires (std::is_floating_point_v<T> || std::is_integral_v<T>)
class SimpleWrapper {
public:
    explicit SimpleWrapper(T& object) : m_object { object } { }
    T& get() const { return m_object; }
private:
    T& m_object;
};

int main() {
    std::printf("=== Chapter 32 demo: design techniques in action ===\n");

    // 1) Copy-and-swap: a throwing assignment leaves the original untouched.
    std::printf("\n[CopyAndSwap] strong exception safety:\n");
    CopyAndSwap original { "original" };
    try {
        CopyAndSwap bad { "new value", true };   // copying this throws
        original = bad;
    } catch (const std::runtime_error& e) {
        std::printf("  assignment threw: %s\n", e.what());
    }
    std::printf("  original still: \"%s\" (all-or-nothing)\n", original.value().c_str());

    // 2) RAII: resources are freed deterministically at scope exit.
    std::printf("\n[RAII] live resources: %d\n", ResourceGuard::liveCount());
    {
        ResourceGuard guard1;
        ResourceGuard guard2;
        std::printf("  inside scope: %d live\n", ResourceGuard::liveCount());
    }
    std::printf("  after scope:  %d live\n", ResourceGuard::liveCount());

    // 3) Double dispatch truth table.
    std::printf("\n[DoubleDispatch] eats() truth table:\n");
    Bear bear; Fish fish; TRex trex;
    const Animal* animals[] { &bear, &fish, &trex };
    const char* names[] { "Bear ", "Fish ", "TRex " };
    for (size_t i { 0 }; i < 3; ++i) {
        std::printf("  %s:", names[i]);
        for (size_t j { 0 }; j < 3; ++j) {
            std::printf("  eats %s -> %-5s", names[j], animals[i]->eats(*animals[j]) ? "true" : "false");
        }
        std::printf("\n");
    }

    // 4) CRTP mixin.
    std::printf("\n[Mixin] SelfDrivable<Car> via CRTP:\n");
    SelfDrivingCar car;
    car.drive();
    std::printf("  car.speed() = %.1f\n", car.speed());

    // Constrained wrapper (the concept rejects non-numeric types at compile time).
    int i { 7 };
    SimpleWrapper wrapped { i };   // CTAD
    i = 2;
    std::printf("  SimpleWrapper<int> get() = %d\n", wrapped.get());

    // 5) Exercise 32-4: one sum lambda for ints, doubles, and strings.
    std::printf("\n[Exercise 32-4] generic sum lambda:\n");
    auto sum { [](const auto& a, const auto& b) { return a + b; } };
    std::printf("  sum(11, 22)        = %d\n", sum(11, 22));
    std::printf("  sum(1.1, 2.2)      = %g\n", sum(1.1, 2.2));
    std::printf("  sum(\"Hello \", \"world!\") = %s\n", sum(std::string { "Hello " }, std::string { "world!" }).c_str());

    std::printf("\nSpend less time reinventing the wheel.\n");
    return 0;
}
