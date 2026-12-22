// classes_and_objects.cpp — companion program for Chapter 3 of Booch,
// "Object-Oriented Analysis and Design with Applications" (3rd ed.).
//
// The chapter is prose and diagrams: it contains no listings. This program was
// written for the study page so that the chapter's claims can be run rather
// than merely read. One section per chapter section, printed in the same order:
//
//   3.1  state, behaviour and identity; operation kinds; roles and
//        responsibilities (controller, server, proxy); active vs passive
//   3.2  links, visibility, aggregation, sequential / guarded objects
//   3.3  class as interface plus implementation; public / protected / private
//        parts; friendship; class versus instance
//   3.4  association, inheritance, polymorphism (late binding), mixins,
//        multiple and repeated inheritance, aggregation versus inheritance
//   3.5  classes are static, objects are created and destroyed at a furious rate
//   3.6  coupling, cohesion, sufficiency, completeness, primitiveness
//
// Build:  g++ -std=c++17 -O2 -pthread -Wall -Wextra -o classes_and_objects classes_and_objects.cpp

#include <algorithm>
#include <cstring>
#include <functional>
#include <iomanip>
#include <iostream>
#include <memory>
#include <mutex>
#include <string>
#include <thread>
#include <typeinfo>
#include <utility>
#include <vector>

namespace {

constexpr const char* rule = "--------------------------------------------------------------";

void heading(const char* text) {
    std::cout << "\n=== " << text << " " << std::string(static_cast<std::size_t>(std::max<int>(0, 58 - static_cast<int>(std::strlen(text)))), '-') << "\n";
}

/* =====================================================================
   3.1  State, behaviour, identity
   ---------------------------------------------------------------------
   An object has state (the values of its properties), behaviour (how it
   acts and reacts) and identity (that which distinguishes it from every
   other object). The class holds the structure: which properties exist,
   and which operations may be applied.
   ===================================================================== */

class Employee {
public:
    // Constructor: creates and initialises an object.
    Employee(std::string name, std::string ssn, std::string dept, double salary)
        : name_(std::move(name)), ssn_(std::move(ssn)), dept_(std::move(dept)), salary_(salary),
          id_(++serial_) {}

    // Selectors (queries, no state change) — const.
    const std::string& name() const { return name_; }
    const std::string& department() const { return dept_; }
    double salary() const { return salary_; }
    long id() const { return id_; }

    // Modifier (mutator, state change).
    void promote(double raise) { salary_ += raise; }

    // A copy is a new object, so it receives a new identity. Copying the
    // serial number would give two objects the same identity, which is
    // precisely what identity is meant to prevent.
    Employee(const Employee& other)
        : name_(other.name_), ssn_(other.ssn_), dept_(other.dept_), salary_(other.salary_),
          id_(++serial_) {}

    // Destructor: has no work to do here, but it is part of every object's
    // life cycle and is the reason C++ classes so often need all five.
    ~Employee() = default;

    // Identity is not state: two objects may hold equal state and still be
    // different objects. Compare state deliberately, by value.
    bool sameStateAs(const Employee& other) const {
        return name_ == other.name_ && ssn_ == other.ssn_ && dept_ == other.dept_ &&
               salary_ == other.salary_;
    }

private:
    std::string name_;      // static properties: the *kind* of thing recorded
    std::string ssn_;       //   (name, social security number, department)
    std::string dept_;
    double salary_;         // dynamic property: a value that changes over time
    long id_;               // identity: unique for the lifetime of the program
    static long serial_;
};
long Employee::serial_ = 100;

/* Operations come in kinds. This tiny collection shows all five:
   constructor, destructor, selector, modifier, iterator. */
class Team {
public:
    Team() = default;                                   // constructor
    ~Team() = default;                                  // destructor
    void add(const Employee& e) { members_.push_back(e); }   // modifier
    std::size_t size() const { return members_.size(); }     // selector
    using const_iterator = std::vector<Employee>::const_iterator;
    const_iterator begin() const { return members_.begin(); }  // iterator
    const_iterator end() const { return members_.end(); }

private:
    std::vector<Employee> members_;
};

/* =====================================================================
   3.2  Aggregation and object lifetimes
   ---------------------------------------------------------------------
   Figure 3-6 / 3-12: a TemperatureController is the whole; a Heater and a
   TemperatureRamp are parts. Containment by value couples the lifetimes;
   containment by reference (composition) lets them vary independently.
   ===================================================================== */

struct LifetimeStats {
    static int heatersAlive;
    static int heatersMade;
};

int LifetimeStats::heatersAlive = 0;
int LifetimeStats::heatersMade = 0;

class Heater {
public:
    explicit Heater(std::string name) : name_(std::move(name)) {
        ++LifetimeStats::heatersMade;
        ++LifetimeStats::heatersAlive;
    }
    ~Heater() { --LifetimeStats::heatersAlive; }
    Heater(const Heater&) = delete;             // a part belongs to one whole
    Heater& operator=(const Heater&) = delete;

    void on() { on_ = true; }
    void off() { on_ = false; }
    bool isOn() const { return on_; }
    const std::string& name() const { return name_; }

private:
    std::string name_;
    bool on_ = false;
};

/* The server the controller talks to: it knows how to interpolate a ramp. */
class TemperatureRamp {
public:
    explicit TemperatureRamp(double target) : target_(target) {}
    double interpolate(double t) const { return target_ * t; }
    double target() const { return target_; }

private:
    double target_;
};

/* Whole by value: creating the controller creates its heater; destroying the
   controller destroys it. The part cannot outlive the whole. */
class TemperatureController {
public:
    TemperatureController() : heater_("heater of the controller"), ramp_(21.0) {}
    void regulate(double reading) {
        if (reading < ramp_.target()) heater_.on(); else heater_.off();
    }
    const Heater& heater() const { return heater_; }

private:
    Heater heater_;             // aggregation: containment by value
    TemperatureRamp ramp_;      // a link to a server object
};

/* Whole by reference: the heater is created outside and may outlive the
   controller. Lifetimes are decoupled, as with composition in the book. */
class RefTemperatureController {
public:
    explicit RefTemperatureController(std::shared_ptr<Heater> h) : heater_(std::move(h)) {}
    void regulate(double reading) {
        if (reading < 21.0) heater_->on(); else heater_->off();
    }

private:
    std::shared_ptr<Heater> heater_;
};

/* A guarded object: its invariant survives several threads of control.
   A sequential object needs no guard because there is only one thread. */
class GuardedThermometer {
public:
    void record(double celsius) {
        std::lock_guard<std::mutex> lock(mutex_);
        if (celsius > max_) max_ = celsius;
        ++samples_;
    }
    std::size_t samples() const { return samples_; }
    double maximum() const { return max_; }

private:
    mutable std::mutex mutex_;
    double max_ = -1000.0;
    std::size_t samples_ = 0;
};

/* =====================================================================
   3.4  Polymorphism: the DisplayItem hierarchy of Figure 3-10
   ---------------------------------------------------------------------
   draw() and move() are redefined by every subclass, so they are virtual;
   location() is common and is not. Dispatch happens at run time, through
   the object's vtable.
   ===================================================================== */

class DisplayItem {
public:
    explicit DisplayItem(double x, double y) : x_(x), y_(y) {}
    virtual ~DisplayItem() = default;

    virtual void draw() const = 0;                       // late binding
    virtual void move(double dx, double dy) { x_ += dx; y_ += dy; }
    void location() const {                             // early binding is fine
        std::cout << "      location " << x_ << "," << y_ << "\n";
    }
    virtual const char* kind() const = 0;

protected:
    double x_;
    double y_;
};

class Circle : public DisplayItem {
public:
    Circle(double x, double y, double r) : DisplayItem(x, y), r_(r) {}
    void draw() const override {
        std::cout << "      Circle::draw    r=" << r_ << " at " << x_ << "," << y_ << "\n";
    }
    const char* kind() const override { return "Circle"; }

private:
    double r_;
};

class Triangle : public DisplayItem {
public:
    Triangle(double x, double y, double base) : DisplayItem(x, y), base_(base) {}
    void draw() const override {
        std::cout << "      Triangle::draw  base=" << base_ << " at " << x_ << "," << y_ << "\n";
    }
    const char* kind() const override { return "Triangle"; }

private:
    double base_;
};

class Rectangle : public DisplayItem {
public:
    Rectangle(double x, double y, double h, double w) : DisplayItem(x, y), h_(h), w_(w) {}
    void draw() const override {
        std::cout << "      Rectangle::draw " << h_ << "x" << w_ << " at " << x_ << "," << y_ << "\n";
    }
    const char* kind() const override { return "Rectangle"; }

protected:
    double h_;
    double w_;
};

/* Redefines draw, then calls draw as defined in Rectangle - the "super" case. */
class SolidRectangle : public Rectangle {
public:
    SolidRectangle(double x, double y, double h, double w) : Rectangle(x, y, h, w) {}
    void draw() const override {
        Rectangle::draw();
        std::cout << "      SolidRectangle::draw fills that rectangle\n";
    }
    const char* kind() const override { return "SolidRectangle"; }
};

/* Early versus late binding, side by side. */
struct EarlyBound {
    void who() const { std::cout << "    EarlyBound::who  (chosen by the compiler)\n"; }
};
struct LateBound {
    virtual ~LateBound() = default;
    virtual void who() const { std::cout << "    LateBound::who   (chosen at run time)\n"; }
};
struct LateBoundChild : LateBound {
    void who() const override { std::cout << "    LateBoundChild::who\n"; }
};

/* =====================================================================
   3.3 + 3.4  Visibility, friendship, and multiple inheritance with mixins
   ---------------------------------------------------------------------
   Figure 3-3 uses protected attributes with a public interface; Figure 3-11
   mixes orthogonal behaviour into a class with multiple inheritance.
   ===================================================================== */

/* The mixins: never instantiated on their own, they only add behaviour.
   Both declare presentValue(), which is exactly the name collision that
   multiple inheritance forces us to resolve. */
class Asset {
public:
    virtual ~Asset() = default;
    /* Defined, not pure: a mixin may legitimately have no value of its own. */
    virtual double presentValue() const { return 0.0; }
    virtual const char* assetKind() const = 0;
};

class InsurableItem {                       // mixin
public:
    virtual ~InsurableItem() = default;
    virtual double coverage() const { return 250000.0; }
    double presentValue() const { return 0.0; }   // collides with Asset's
};

class InterestBearingItem {                 // mixin
public:
    virtual ~InterestBearingItem() = default;
    virtual double rate() const = 0;
};

/* Virtual inheritance of Asset: one shared Asset subobject, not two. */
class BankAccount : public virtual Asset, public InsurableItem, public InterestBearingItem {
public:
    BankAccount(std::string number, double balance, double rate)
        : number_(std::move(number)), balance_(balance), rate_(rate) {}

    double presentValue() const override { return balance_; }
    double rate() const override { return rate_; }
    const char* assetKind() const override { return "BankAccount"; }

    /* Name collision made visible: both spellings still reachable. */
    void reportAmbiguity() const {
        std::cout << "      Asset::presentValue()            = " << Asset::presentValue() << "\n";
        std::cout << "      InsurableItem::presentValue()    = " << InsurableItem::presentValue()
                  << "  (the mixin's own default)\n";
    }

    /* A friend may look at the representation; clients may not. */
    friend void audit(const BankAccount&);

protected:
    std::string number_;

private:
    double balance_;
    double rate_;
};

void audit(const BankAccount& account) {
    std::cout << "      audit() (friend) sees private balance_ = " << account.balance_ << "\n";
}

/* Repeated inheritance, twice: without virtual bases the class holds two
   copies of Base; with virtual bases it holds one. */
struct Base {
    int tag = 7;
};
struct LeftNoVirt : Base {};
struct RightNoVirt : Base {};
struct DiamondNoVirt : LeftNoVirt, RightNoVirt {};

struct LeftVirt : virtual Base {};
struct RightVirt : virtual Base {};
struct DiamondVirt : LeftVirt, RightVirt {};

/* =====================================================================
   3.5  Classes are static; objects come and go
   ===================================================================== */

class FlightPlan {
public:
    FlightPlan(std::string id, int altitude) : id_(std::move(id)), altitude_(altitude) {
        ++live_;
    }
    FlightPlan(const FlightPlan&) = delete;             // identity is not copyable
    FlightPlan(FlightPlan&& other) noexcept                // moving still makes an object
        : id_(std::move(other.id_)), altitude_(other.altitude_) {
        ++live_;
    }
    ~FlightPlan() { --live_; }
    static int live() { return live_; }

private:
    std::string id_;
    int altitude_;
    static int live_;
};
int FlightPlan::live_ = 0;

/* =====================================================================
   3.6  Quality measures: sufficiency, completeness, primitiveness
   ===================================================================== */

/* Sufficient and primitive: Add and Remove are the two operations that
   cannot be built without seeing the representation. */
class Set {
public:
    void add(int v) { if (!contains(v)) items_.push_back(v); }        // primitive
    void remove(int v) {                                              // primitive
        items_.erase(std::remove(items_.begin(), items_.end(), v), items_.end());
    }
    bool contains(int v) const {
        return std::find(items_.begin(), items_.end(), v) != items_.end();
    }
    std::size_t size() const { return items_.size(); }

    /* Not primitive: built on top of the two primitives, and a client could
       build it just as efficiently. Convenience only. */
    void addAll(std::initializer_list<int> values) {
        for (int v : values) add(v);
    }

private:
    std::vector<int> items_;
};

/* Law of Demeter: ask the object, do not reach through it. */
class Engine {
public:
    explicit Engine(int hp) : hp_(hp) {}
    int horsepower() const { return hp_; }

private:
    int hp_;
};

class Car {
public:
    explicit Car(int hp) : engine_(hp) {}
    int power() const { return engine_.horsepower(); }   // one message, one friend

private:
    Engine engine_;                                      // has-a, not is-a
};

}  // namespace

int main() {
    std::cout << "Chapter 3 - Classes and Objects: a companion program\n";
    std::cout << rule << "\n";

    /* ---------------------------------------------------------------- 3.1 */
    heading("3.1  State, behaviour, identity");

    Employee tom("Tom", "555-01-0001", "Engineering", 6200.0);
    Employee kaitlyn("Kaitlyn", "555-01-0002", "Sales", 5900.0);
    Employee tomTwin("Tom", "555-01-0001", "Engineering", 6200.0);   // same state

    std::cout << "  object #" << tom.id() << "  " << tom.name() << "  "
              << tom.department() << "  salary " << tom.salary() << "\n";
    std::cout << "  object #" << tomTwin.id() << "  " << tomTwin.name() << "  "
              << tomTwin.department() << "  salary " << tomTwin.salary() << "\n";
    std::cout << "  object #" << kaitlyn.id() << "  " << kaitlyn.name() << "  "
              << kaitlyn.department() << "  salary " << kaitlyn.salary() << "\n";
    std::cout << "  tom and tomTwin hold the same state: "
              << (tom.sameStateAs(tomTwin) ? "yes" : "no") << "\n";
    std::cout << "  ... but they are different objects: identity #" << tom.id()
              << " vs #" << tomTwin.id() << "\n";
    std::cout << "  address of tom       = " << static_cast<const void*>(&tom) << "\n";
    std::cout << "  address of tomTwin   = " << static_cast<const void*>(&tomTwin) << "\n";

    tom.promote(400.0);      // a modifier changes state; identity is unchanged
    std::cout << "  after promote(400):  salary " << tom.salary()
              << ", state-equal to tomTwin now: "
              << (tom.sameStateAs(tomTwin) ? "yes" : "no") << "\n";

    Employee copyOfTom = tom;                      // a copy is a new object
    std::cout << "  copy of tom:         identity #" << copyOfTom.id()
              << ", same state: " << (copyOfTom.sameStateAs(tom) ? "yes" : "no") << "\n";

    Team team;
    team.add(tom); team.add(kaitlyn); team.add(tomTwin);
    std::cout << "  Team: " << team.size() << " members, iterated by selector:";
    for (const auto& e : team) std::cout << " " << e.name();
    std::cout << "\n  (the team holds copies; every copy is a distinct object)\n";

    /* ---------------------------------------------------------------- 3.2 */
    heading("3.2  Links, aggregation, lifetimes, guarded objects");

    std::cout << "  before: heaters alive = " << LifetimeStats::heatersAlive
              << ", ever made = " << LifetimeStats::heatersMade << "\n";
    {
        TemperatureController whole;             // containment by value
        std::cout << "  TemperatureController constructed: heaters alive = "
                  << LifetimeStats::heatersAlive << "\n";
        whole.regulate(18.5);
        std::cout << "  regulate(18.5) -> " << whole.heater().name() << " on = "
                  << (whole.heater().isOn() ? "yes" : "no") << "\n";
        whole.regulate(23.0);
        std::cout << "  regulate(23.0) -> on = "
                  << (whole.heater().isOn() ? "yes" : "no") << "\n";
        std::cout << "  leaving the block destroys the whole and its part\n";
    }
    std::cout << "  after:  heaters alive = " << LifetimeStats::heatersAlive << "\n";

    auto shared = std::make_shared<Heater>("independent heater");
    {
        RefTemperatureController ref(shared);     // containment by reference
        ref.regulate(19.0);
        std::cout << "  by reference: heater alive while the whole lives = "
                  << LifetimeStats::heatersAlive << "\n";
    }
    std::cout << "  whole destroyed, part still alive = " << LifetimeStats::heatersAlive
              << " (" << shared->name() << ")\n";
    shared.reset();
    std::cout << "  part released last: heaters alive = " << LifetimeStats::heatersAlive
              << "\n";

    std::cout << "  ramp server: interpolate(0.0, 0.5, 1.0) of 21.0 = ";
    TemperatureRamp ramp(21.0);
    std::cout << ramp.interpolate(0.0) << " " << ramp.interpolate(0.5) << " "
              << ramp.interpolate(1.0) << "\n";

    GuardedThermometer guarded;
    {
        std::vector<std::thread> threads;
        for (int t = 0; t < 4; ++t) {
            threads.emplace_back([&guarded, t] {
                for (int i = 0; i < 5000; ++i) guarded.record(20.0 + t + i * 0.0001);
            });
        }
        for (auto& th : threads) th.join();
    }
    std::cout << "  guarded object: " << guarded.samples()
              << " concurrent samples recorded, invariant held (maximum "
              << guarded.maximum() << ")\n";
    std::cout << "  a sequential object would need no lock: one thread, one\n"
                 "  message at a time, so its invariant cannot be raced.\n";

    /* ---------------------------------------------------------------- 3.3 */
    heading("3.3  Interface and implementation");

    BankAccount account("SE-4411", 12500.0, 1.15);
    std::cout << "  outside view: presentValue=" << account.presentValue()
              << " rate=" << account.rate() << " kind=" << account.assetKind()
              << " coverage=" << account.coverage() << "\n";
    std::cout << "  inside view is private; only a friend may look:\n";
    audit(account);
    account.reportAmbiguity();

    /* ---------------------------------------------------------------- 3.4 */
    heading("3.4  Association, inheritance, polymorphism");

    std::vector<std::unique_ptr<DisplayItem>> display;
    display.push_back(std::make_unique<Circle>(10, 20, 5));
    display.push_back(std::make_unique<Triangle>(30, 40, 8));
    display.push_back(std::make_unique<Rectangle>(50, 60, 12, 24));
    display.push_back(std::make_unique<SolidRectangle>(70, 80, 4, 9));

    std::cout << "  one message, four behaviours - dispatched through the vtable:\n";
    for (const auto& item : display) {
        std::cout << "    " << std::setw(15) << std::left << item->kind();
        item->draw();
    }
    std::cout << "  move(1,1) on every item, then location() (not virtual):\n";
    for (const auto& item : display) {
        item->move(1, 1);
        std::cout << "    " << std::setw(15) << std::left << item->kind();
        std::cout << "  "; item->location();
    }
    std::cout << "  virtual destructor: deleting through a base pointer destroys\n"
                 "  the whole object (sizes: DisplayItem-derived Circle = "
              << sizeof(Circle) << " bytes, two doubles + a vptr)\n";

    LateBoundChild child;
    LateBound& asBase = child;
    EarlyBound early;
    std::cout << "  early binding:  ";
    early.who();
    std::cout << "  late binding:   ";
    asBase.who();

    std::cout << "  single inheritance, Figure 3-8: ElectricalData is a TelemetryData\n";
    struct TelemetryData {
        virtual ~TelemetryData() = default;
        virtual void transmit() const { std::cout << "      transmit()\n"; }
    };
    struct ElectricalData : TelemetryData {
        double fuelCell1Voltage = 12.4;
        void transmit() const override {
            std::cout << "      ElectricalData::transmit(), fuel cell 1 at "
                      << fuelCell1Voltage << " V\n";
        }
    };
    ElectricalData electrical;
    TelemetryData& telemetry = electrical;
    telemetry.transmit();

    std::cout << "  multiple inheritance (Figure 3-11): BankAccount mixes in\n"
                 "  Insurable and InterestBearing behaviour\n";
    std::cout << "    sizeof(BankAccount) = " << sizeof(BankAccount) << " bytes\n";
    BankAccount* asAsset = &account;
    std::cout << "    through Asset*: " << asAsset->assetKind() << " worth "
              << asAsset->presentValue() << "\n";

    DiamondNoVirt noVirt;
    DiamondVirt virt;
    const void* nvLeft = &noVirt.LeftNoVirt::tag;
    const void* nvRight = &noVirt.RightNoVirt::tag;
    const void* vLeft = &virt.LeftVirt::tag;
    const void* vRight = &virt.RightVirt::tag;
    std::cout << "  repeated inheritance without virtual bases: two copies of Base\n";
    std::cout << "    &Left::tag  = " << nvLeft << "   &Right::tag = " << nvRight
              << "   equal: " << (nvLeft == nvRight ? "yes" : "no") << "\n";
    std::cout << "  with virtual bases: one shared copy\n";
    std::cout << "    &Left::tag  = " << vLeft << "   &Right::tag = " << vRight
              << "   equal: " << (vLeft == vRight ? "yes" : "no") << "\n";

    std::cout << "  aggregation instead of inheritance: Car has-a Engine, and is\n"
                 "  not an Engine; power() asks once, it does not reach through.\n";
    Car car(204);
    std::cout << "    car.power() = " << car.power() << " hp\n";

    /* ---------------------------------------------------------------- 3.5 */
    heading("3.5  Classes are static, objects are dynamic");

    std::cout << "  live FlightPlan objects at start: " << FlightPlan::live() << "\n";
    {
        std::vector<FlightPlan> plans;
        plans.reserve(5);
        for (int i = 0; i < 5; ++i) plans.emplace_back("SK" + std::to_string(900 + i), 9000 + i * 500);
        std::cout << "  five plans filed: live = " << FlightPlan::live() << "\n";
    }
    std::cout << "  block ends, all five destroyed: live = " << FlightPlan::live() << "\n";
    std::cout << "  the class FlightPlan is unchanged by all of it.\n";

    /* ---------------------------------------------------------------- 3.6 */
    heading("3.6  Coupling, cohesion, sufficiency, completeness, primitiveness");

    Set set;
    set.add(3); set.add(1); set.add(3);        // duplicates ignored
    std::cout << "  Set after add 3, 1, 3: size = " << set.size()
              << ", contains(3) = " << (set.contains(3) ? "yes" : "no") << "\n";
    set.remove(1);
    std::cout << "  after remove(1):      size = " << set.size()
              << ", contains(1) = " << (set.contains(1) ? "yes" : "no") << "\n";
    set.addAll({5, 7, 9});
    std::cout << "  addAll({5,7,9}) - a convenience, not a primitive: size = "
              << set.size() << "\n";

    std::cout << "\n  quality of this chapter's examples, judged by the book's five measures:\n";
    std::cout << "    coupling      Car -> Engine only; no client touches Engine\n";
    std::cout << "    cohesion      Set speaks only of set membership\n";
    std::cout << "    sufficiency   Set can add, remove and test - it is usable\n";
    std::cout << "    completeness  Set is not a full container; that is deliberate\n";
    std::cout << "    primitiveness  add and remove need the representation; addAll does not\n";

    std::cout << "\n" << rule << "\n";
    std::cout << "Objects were created and destroyed at a furious rate; the classes\n"
                 "that gave them shape existed, unchanged, before the program ran.\n";
    return 0;
}
