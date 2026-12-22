// ---------------------------------------------------------------------------
//  Companion program for Chapter 2 ("The Object Model") of
//  Grady Booch, "Object-Oriented Analysis and Design with Applications".
//
//  The chapter defines seven elements of the object model. This program makes
//  each of them executable, in the order the chapter presents them:
//
//     major   1 abstraction   2 encapsulation   3 modularity   4 hierarchy
//     minor   5 typing        6 concurrency     7 persistence
//
//  Build:  g++ -std=c++17 -O2 -pthread -o object_model object_model.cpp
//  Run  :  ./object_model
// ---------------------------------------------------------------------------
#include <atomic>
#include <chrono>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <memory>
#include <mutex>
#include <sstream>
#include <string>
#include <thread>
#include <vector>

namespace {

void rule(const std::string& title) {
  std::cout << "\n=== " << title << " "
            << std::string(title.size() < 58 ? 58 - title.size() : 0, '=') << "\n";
}

// ===========================================================================
//  1. ABSTRACTION — "the essential characteristics of an object that
//     distinguish it from all other kinds of objects ... relative to the
//     perspective of the viewer"
//     The client below can only see Sensor's protocol: reading(), calibrate().
// ===========================================================================
class Sensor {
 public:
  virtual ~Sensor() = default;
  virtual double reading() const = 0;   // contract: current temperature
  virtual void calibrate() = 0;         // contract: re-zero the device
};

class TemperatureSensor : public Sensor {
 public:
  explicit TemperatureSensor(std::string location, double celsius)
      : location_(std::move(location)), celsius_(celsius) {}
  double reading() const override { return celsius_; }
  void calibrate() override { celsius_ += 0.5; }     // a secret of the inside view
  const std::string& location() const { return location_; }
 private:
  std::string location_;
  double celsius_;                                   // hidden behind the abstraction
};

// A client that depends on the abstraction, not on the implementation.
void printReading(const Sensor& sensor) {
  std::cout << "  client asks for reading() -> " << sensor.reading() << " C\n";
}

// ===========================================================================
//  2. ENCAPSULATION — "compartmentalizing the elements of an abstraction ...
//     separating the contractual interface from its implementation"
//     Two different inside views, one unchanged interface.
// ===========================================================================
class Heater {
 public:
  // The interface: turn on, turn off, provide status. Nothing else is promised.
  virtual ~Heater() = default;
  virtual void turnOn() = 0;
  virtual void turnOff() = 0;
  virtual bool running() const = 0;

  // The client's view. It never mentions relays, serial lines or memory maps.
  void report() const {
    std::cout << "  Heater reports: " << (running() ? "running" : "idle") << "\n";
  }
};

class SerialRelayHeater : public Heater {          // one plausible implementation
 public:
  void turnOn() override { on_ = true; std::cout << "    (secret) send relay command\\x01 for heater 7 over serial line\n"; }
  void turnOff() override { on_ = false; std::cout << "    (secret) send relay command\\x00 for heater 7 over serial line\n"; }
  bool running() const override { return on_; }
 private:
  bool on_ = false;
};

class MemoryMappedHeater : public Heater {         // a completely different one
 public:
  void turnOn() override { on_ = true; std::cout << "    (secret) store 0x01 to memory-mapped register 0xFF20\n"; }
  void turnOff() override { on_ = false; std::cout << "    (secret) store 0x00 to memory-mapped register 0xFF20\n"; }
  bool running() const override { return on_; }
 private:
  bool on_ = false;
};

void useHeater(Heater& heater) {   // written once, works with either secret
  heater.turnOn();
  heater.report();
  heater.turnOff();
  heater.report();
}

// ===========================================================================
//  3. MODULARITY — "the property of a system that has been decomposed into a
//     set of cohesive and loosely coupled modules"
//     Two modules with narrow interfaces; the class internals stay private.
// ===========================================================================
namespace greenhouse {          // module: the growing-plan abstractions
class GrowingPlan {
 public:
  GrowingPlan(std::string crop, int days) : crop_(std::move(crop)), days_(days) {}
  const std::string& crop() const { return crop_; }
  int days() const { return days_; }
  std::string describe() const { return crop_ + " plan, " + std::to_string(days_) + " days"; }
 private:
  std::string crop_;          // not visible outside this module
  int days_;
};
}  // namespace greenhouse

namespace ui {                  // module: the user interface
// Interface of this module: exactly one function.
std::string render(const greenhouse::GrowingPlan& plan) { return "[ " + plan.describe() + " ]"; }
}  // namespace ui

// ===========================================================================
//  4. HIERARCHY — "a ranking or ordering of abstractions"
//     "is a" (inheritance, including mixins) and "part of" (aggregation).
// ===========================================================================
class Plant {
 public:
  virtual ~Plant() = default;
  virtual std::string name() const { return "plant"; }
};

class FlowerMixin {             // a mixin: no superclass, meant to be mixed in
 public:
  std::string bloomTime() const { return "flowers after 12 weeks"; }
};

class FruitVegetableMixin {
 public:
  std::string harvestTime() const { return "harvest after 16 weeks"; }
};

class Rose : public Plant, public FlowerMixin {};
class Carrot : public Plant, public FruitVegetableMixin {};
class CherryTree : public Plant, public FlowerMixin, public FruitVegetableMixin {};

// Repeated (diamond) inheritance, seen two ways. With virtual inheritance the
// shared superclass exists once; without it the leaf class carries two copies.
namespace shared_base {
struct A { int a = 1; };
struct B : virtual A { int b = 2; };
struct C : virtual A { int c = 3; };
struct D : B, C { int d = 4; };
}  // namespace shared_base

namespace duplicated_base {
struct A { int a = 1; };
struct B : A { int b = 2; };
struct C : A { int c = 3; };
struct D : B, C { int d = 4; };
}  // namespace duplicated_base

// Aggregation ("part of") with ownership: a Garden owns its GrowingPlan.
class Garden {
 public:
  Garden(std::string name, std::string crop)
      : name_(std::move(name)), plan_(std::make_unique<greenhouse::GrowingPlan>(crop, 90)) {}
  const greenhouse::GrowingPlan& plan() const { return *plan_; }
  void addPlant(Plant& plant) { plants_.push_back(&plant); }   // borrowed, not owned
  std::size_t plantCount() const { return plants_.size(); }
 private:
  std::string name_;
  std::unique_ptr<greenhouse::GrowingPlan> plan_;   // owned: dies with the garden
  std::vector<Plant*> plants_;                      // not owned: may be transplanted
};

// ===========================================================================
//  5. TYPING — "enforcement of the class of an object, such that objects of
//     different types may not be interchanged" (or only in restricted ways)
// ===========================================================================
void water(const Plant& plant) { std::cout << "  water(" << plant.name() << ")\n"; }
void water(const Heater&) = delete;   // a heater is not a plant: caught at compile time

// ===========================================================================
//  6. CONCURRENCY — "the property that distinguishes an active object from one
//     that is not active"
// ===========================================================================
class Counter {                 // deliberately unsynchronised: a race condition
 public:
  void bump() {
    const long seen = value_;                 // read
    std::this_thread::yield();                // ...someone else may run here
    value_ = seen + 1;                        // write
  }
  long value() const { return value_; }
 private:
  long value_ = 0;
};

class SafeCounter {             // the same object, with mutual exclusion
 public:
  void bump() {
    std::lock_guard<std::mutex> guard(mutex_);
    ++value_;
  }
  long value() const { return value_; }
 private:
  mutable std::mutex mutex_;
  long value_ = 0;
};

template <typename CounterT>
void hammer(CounterT& counter, int times) {
  for (int i = 0; i < times; ++i) counter.bump();
}

// ===========================================================================
//  7. PERSISTENCE — "the property of an object through which its existence
//     transcends time and/or space"
// ===========================================================================
class PlanRecord {
 public:
  PlanRecord() = default;
  PlanRecord(std::string crop, int days, double setpoint)
      : crop_(std::move(crop)), days_(days), setpoint_(setpoint) {}
  std::string serialize() const {
    std::ostringstream out;
    out << crop_ << "|" << days_ << "|" << setpoint_;
    return out.str();
  }
  static PlanRecord restore(const std::string& text) {
    std::istringstream in(text);
    std::string crop, days, setpoint;
    std::getline(in, crop, '|');
    std::getline(in, days, '|');
    std::getline(in, setpoint, '|');
    return PlanRecord(crop, std::stoi(days), std::stod(setpoint));
  }
  std::string describe() const {
    return crop_ + ", " + std::to_string(days_) + " days, setpoint " + std::to_string(setpoint_) + " C";
  }
 private:
  std::string crop_;
  int days_ = 0;
  double setpoint_ = 0;
};

}  // namespace

int main() {
  rule("1. Abstraction");
  TemperatureSensor air("greenhouse-north", 24.5);
  printReading(air);                       // client sees only the abstraction
  std::cout << "  the client cannot reach celsius_; it is part of the inside view\n";

  rule("2. Encapsulation");
  SerialRelayHeater serial;
  MemoryMappedHeater mapped;
  std::cout << "  same client code, first implementation:\n";
  useHeater(serial);
  std::cout << "  same client code, second implementation:\n";
  useHeater(mapped);
  std::cout << "  the client code did not change: that is the benefit\n";

  rule("3. Modularity");
  greenhouse::GrowingPlan tomato("tomato", 90);
  std::cout << "  ui::render(plan) -> " << ui::render(tomato) << "\n";
  std::cout << "  module ui exposes 1 function; GrowingPlan's fields stay private\n";

  rule("4. Hierarchy");
  Rose rose;
  CherryTree tree;
  std::cout << "  is a   : Rose is a Plant and a FlowerMixin -> " << rose.bloomTime() << "\n";
  std::cout << "  is a   : CherryTree -> " << tree.bloomTime() << ", " << tree.harvestTime() << "\n";
  Garden garden("kitchen garden", "tomato");
  garden.addPlant(rose);
  garden.addPlant(tree);
  std::cout << "  part of: garden holds " << garden.plantCount() << " plants and owns "
            << garden.plan().describe() << "\n";
  std::cout << "  repeated inheritance, shared base : sizeof(D) = "
            << sizeof(shared_base::D) << " bytes (one A)\n";
  std::cout << "  repeated inheritance, duplicated  : sizeof(D) = "
            << sizeof(duplicated_base::D) << " bytes (two copies of A)\n";
  shared_base::D d;
  d.a = 7;                                  // unambiguous only because A is shared
  std::cout << "  d.a is unambiguous with a virtual base: " << d.a << "\n";

  rule("5. Typing");
  water(rose);
  std::cout << "  water(Heater) does not compile: = delete, so the mistake is caught early\n";
  Sensor* polymorphic = &air;
  if (auto* p = dynamic_cast<TemperatureSensor*>(polymorphic)) {
    std::cout << "  dynamic_cast<TemperatureSensor*> succeeds -> " << p->location() << "\n";
  }
  if (dynamic_cast<Heater*>(polymorphic) == nullptr) {
    std::cout << "  dynamic_cast<Heater*> yields nullptr: this sensor is not a heater\n";
  }

  rule("6. Concurrency");
  const int times = 20000;
  Counter racy;
  {
    std::thread a([&] { hammer(racy, times); });
    std::thread b([&] { hammer(racy, times); });
    a.join();
    b.join();
  }
  std::cout << "  unsynchronised counter : " << racy.value() << " of " << 2 * times
            << " expected, " << (2 * times - racy.value()) << " updates lost\n";
  SafeCounter safe;
  {
    std::thread a([&] { hammer(safe, times); });
    std::thread b([&] { hammer(safe, times); });
    a.join();
    b.join();
  }
  std::cout << "  synchronised counter   : " << safe.value() << " of " << 2 * times
            << " expected, the invariant holds\n";

  rule("7. Persistence");
  const auto path = std::filesystem::temp_directory_path() / "booch_object_model_state.txt";
  {
    PlanRecord before("tomato", 90, 24.5);
    std::ofstream out(path);
    out << before.serialize() << "\n";
    std::cout << "  program A saved: " << before.describe() << "\n";
  }                                     // the creating program now ends
  std::this_thread::sleep_for(std::chrono::milliseconds(5));
  {
    std::ifstream in(path);
    std::string line;
    std::getline(in, line);
    PlanRecord after = PlanRecord::restore(line);
    std::cout << "  program B restored: " << after.describe() << "\n";
    std::cout << "  the object outlived its creator: persistence in time\n";
  }
  std::filesystem::remove(path);

  rule("The object model");
  std::cout << "  four major elements (abstraction, encapsulation, modularity, hierarchy)\n"
               "  plus three minor ones (typing, concurrency, persistence) — none of them new,\n"
               "  all of them working together in one design.\n";
  return 0;
}
