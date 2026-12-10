// Item 35 - Consider alternatives to virtual functions.
#include <functional>
#include <iostream>

int baselineHealth() { return 70; }        // the "default algorithm"

// 1) plain virtual function (the obvious design)
class CharVirtual {
public:
    virtual ~CharVirtual() = default;
    virtual int healthValue() const { return baselineHealth(); }
};

// 2) NVI idiom (Template Method): public non-virtual wrapper, private virtual
class CharNVI {
public:
    virtual ~CharNVI() = default;
    int healthValue() const {              // derived classes may NOT redefine
        std::cout << "[lock/log] ";
        int v = doHealthValue();           // the real work
        std::cout << "[unlock] ";
        return v;
    }
private:
    virtual int doHealthValue() const { return baselineHealth(); }
};
class ToughGuy : public CharNVI {
private:
    int doHealthValue() const override { return 95; }   // redefines, cannot call
};

// 3) Strategy via std::function (generalized function pointer)
class CharStrategy;
int defaultHealthCalc(const CharStrategy&);
class CharStrategy {
public:
    using HealthCalc = std::function<int(const CharStrategy&)>;
    explicit CharStrategy(HealthCalc f = defaultHealthCalc) : calc(std::move(f)) {}
    int healthValue() const { return calc(*this); }
    void setHealthCalculator(HealthCalc f) { calc = std::move(f); }   // runtime swap
private:
    HealthCalc calc;
};
int defaultHealthCalc(const CharStrategy&)  { return 70; }
int loseHealthQuickly(const CharStrategy&)  { return 30; }
struct HealthCalculator { int operator()(const CharStrategy&) const { return 55; } };
class GameLevel {
public:
    float health(const CharStrategy&) const { return 42.5f; }
};

// 4) classic Strategy: virtuals in a SEPARATE hierarchy
class CharClassic;
class HealthCalcFunc {
public:
    virtual ~HealthCalcFunc() = default;
    virtual int calc(const CharClassic&) const { return 70; }
};
inline HealthCalcFunc defaultCalc;
class SlowHealthLoser : public HealthCalcFunc {
public:
    int calc(const CharClassic&) const override { return 80; }
};
class CharClassic {
public:
    explicit CharClassic(const HealthCalcFunc* f = &defaultCalc) : pCalc(f) {}
    int healthValue() const { return pCalc->calc(*this); }
private:
    const HealthCalcFunc* pCalc;
};

int main() {
    std::cout << "1) plain virtual   : " << CharVirtual().healthValue() << "\n";
    std::cout << "2) NVI wrapper     : ";
    std::cout << ToughGuy().healthValue() << "  (before/after hooks guaranteed)\n";
    std::cout << "3) std::function strategies:\n";
    CharStrategy a(loseHealthQuickly), b(HealthCalculator{});
    GameLevel level;
    CharStrategy c(std::bind(&GameLevel::health, &level, std::placeholders::_1));
    std::cout << "    free function=" << a.healthValue()
              << ", functor=" << b.healthValue()
              << ", bound member=" << c.healthValue() << "\n";
    a.setHealthCalculator(defaultHealthCalc);
    std::cout << "    runtime swap -> " << a.healthValue()
              << "  (per-object calculators, same type)\n";
    SlowHealthLoser slow;
    std::cout << "4) classic Strategy: " << CharClassic().healthValue() << " / "
              << CharClassic(&slow).healthValue() << "\n";
    std::cout << "outside calculators lose access to non-public parts:\n"
                 "weigh that against per-object & runtime-swappable behavior.\n";
}
