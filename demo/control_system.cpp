// control_system.cpp — companion program for Chapter 9 ("Control System:
// Traffic Management") of Grady Booch, Object-Oriented Analysis and Design
// with Applications, 3rd ed. (pp. 375-412).
//
// The chapter contains no listings. This program makes five of its arguments
// executable:
//
//   1. allocating functions to hardware, software or human operations  (§9.2)
//   2. the message-passing mechanism, with noise and retransmission    (§9.3)
//   3. train plan copies, broadcast updates and record locking        (§9.3)
//   4. periodic sensor acquisition and three-band alarm logic         (§9.3)
//   5. a risk-ordered release plan and its interface coverage         (§9.3)
//
// Build:  g++ -std=c++17 -O2 -Wall -Wextra -o demo/control_system demo/control_system.cpp

#include <algorithm>
#include <iomanip>
#include <iostream>
#include <map>
#include <numeric>
#include <set>
#include <sstream>
#include <string>
#include <vector>

namespace {

constexpr int kWidth = 76;

void rule(char c = '-') { std::cout << std::string(kWidth, c) << "\n"; }

void heading(const std::string& text) {
  std::cout << "\n";
  rule('=');
  std::cout << text << "\n";
  rule('=');
}

std::string pad(const std::string& s, std::size_t n) {
  return s.size() >= n ? s : s + std::string(n - s.size(), ' ');
}

std::string padLeft(const std::string& s, std::size_t n) {
  return s.size() >= n ? s : std::string(n - s.size(), ' ') + s;
}

// ---------------------------------------------------------------- §9.2
// "We must allocate the system requirements to hardware, software, and even
// operational elements."  Not everything should be automated: some
// functionality, especially in safety-critical areas, must keep a human in
// the loop — by law in some cases.

struct Allocation {
  std::string function;
  std::string vehicle;   // hardware, software, or human
  std::string why;
};

void allocation() {
  heading("9.2  Allocating functionality: hardware, software, or human");

  const std::vector<Allocation> alloc = {
      {"Describe and store train schedules", "software",
       "schedule logic changes with the business; software is the right vehicle"},
      {"Sampling an oil-temperature sensor", "hardware",
       "performance is vital; the sensor itself is the sampling device"},
      {"Evaluating a sensor value against limits", "software",
       "thresholds, hysteresis and client notification will change"},
      {"Rendering the onboard display", "software",
       "off-the-shelf workstations and graphics libraries, wrapped in utilities"},
      {"Emergency stop of a train", "human",
       "dispatchers or the engineer must retain direct authority over a safety action"},
      {"Detecting overheated wheel bearings", "hardware",
       "the infrared sensor is a COTS device; its design decision belongs to the vendor"},
      {"Assigning a unique ID to a train plan", "software",
       "regulation-driven attributes and operations, but no physics"},
      {"Setting a wayside switch", "hardware",
       "the actuator is real; software commands it and manual control can override"},
  };

  std::cout << pad("function", 44) << pad("vehicle", 10) << "\n";
  rule();
  std::map<std::string, int> count;
  for (const auto& a : alloc) {
    ++count[a.vehicle];
    std::cout << pad(a.function, 44) << pad(a.vehicle, 10) << "\n";
  }
  rule();
  std::cout << "software " << count["software"] << "   hardware " << count["hardware"]
            << "   human " << count["human"] << "\n\n";

  std::cout << "Why each one:\n";
  for (const auto& a : alloc) std::cout << "  " << pad(a.vehicle, 9) << a.why << "\n";

  std::cout << "\nWe lean toward software where we need flexibility and choose hardware\n";
  std::cout << "where performance is vital. The human allocations are not a failure of\n";
  std::cout << "ambition: in a control system, a human-in-the-loop is sometimes the only\n";
  std::cout << "requirement that satisfies the safety case.\n";
}

// ---------------------------------------------------------------- §9.3
// Message passing: asynchronous send, canonical form, noise, retransmission.

struct Message {
  std::string id;
  std::string kind;
  std::string body;
};

class Link {
 public:
  explicit Link(double loss) : loss_(loss), sent_(0), retransmits_(0) {}

  bool transmit(const Message& m) {
    ++sent_;
    // deterministic pseudo-noise: longer frames are likelier to be corrupted,
    // and every seventh attempt loses one
    const bool lost = loss_ > 0 && ((sent_ + m.body.size()) % 7 == 0);
    if (lost) {
      ++retransmits_;
      return false;
    }
    return true;
  }

  int attempts() const { return sent_; }
  int retransmits() const { return retransmits_; }

 private:
  double loss_;
  int sent_;
  int retransmits_;
};

void message_passing() {
  heading("9.3  Message passing — queues, canonical form, retransmission");

  const std::vector<Message> outbox = {
      {"M-01", "TrainStatusMessage", "locomotive 4012, milepost 168.3, speed 42"},
      {"M-02", "WaysideDeviceMessage", "switch 88 set to diverging"},
      {"M-03", "TrainPlanMessage", "plan 7F31 revision 3, authority to Denver"},
      {"M-04", "TrainStatusMessage", "locomotive 4012, oil pressure 38 psi"},
  };

  std::cout << "Client -> messageMgr :Queue -> Transporter -> (radio) -> Listener\n";
  std::cout << "       -> messageMgr' :Queue -> Receiver\n\n";

  Link link(0.15);
  int delivered = 0, attempts = 0;
  for (const auto& m : outbox) {
    std::cout << "[" << m.id << "] " << pad(m.kind, 24) << "queued (asynchronous)\n";
    bool ok = false;
    int tries = 0;
    while (!ok) {
      ++tries;
      ok = link.transmit(m);
      ++attempts;
      if (!ok) {
        std::cout << "        frame corrupted in the radio link — retransmitting\n";
      }
      if (tries > 3) break;
    }
    if (ok) {
      ++delivered;
      std::cout << "        delivered after " << tries << " attempt(s); listener -> queue -> Receiver\n";
    }
  }
  rule();
  std::cout << delivered << " of " << outbox.size() << " messages delivered in " << attempts
            << " attempts (" << link.retransmits() << " retransmission"
            << (link.retransmits() == 1 ? "" : "s") << ").\n";
  std::cout << "\nThe send is asynchronous (open-headed arrow): the client does not wait for\n";
  std::cout << "encoding, transmission and possible retransmission across a radio link.\n";
  std::cout << "The receive is synchronous: a receiver blocks at the head of its queue\n";
  std::cout << "until nextMessage() hands it the next message.\n";
  std::cout << "The manager sits at the application layer of the OSI model, so every\n";
  std::cout << "client works in application messages, not frames.\n";
}

// ---------------------------------------------------------------- §9.3
// One primary train plan in a dispatch-centre database, copies elsewhere.
// A change anywhere must reach the primary and every copy before commit.

struct PlanCopy {
  std::string site;
  int version;
  bool locked;
};

void distributed_plans() {
  heading("9.3  Train schedule planning — one plan, many copies");

  std::vector<PlanCopy> copies = {
      {"dispatch centre (primary)", 3, false},
      {"train 4012", 3, false},
      {"train 4027", 3, false},
      {"wayside computer 12", 3, false},
  };

  auto show = [&copies]() {
    for (const auto& c : copies) {
      std::cout << "  " << pad(c.site, 28) << "version " << c.version
                << (c.locked ? "  [locked]" : "") << "\n";
    }
  };

  std::cout << "Initial state (get() hands out a clone and records its location):\n";
  show();

  // A train engineer changes a plan. The client modifies its copy, then the
  // mechanism updates the primary and broadcasts to the other copies.
  std::cout << "\nThe engineer on train 4012 modifies its copy (modify()):\n";
  for (auto& c : copies) c.locked = true;
  copies[1].version = 4;
  std::cout << "  copies locked so no one commits half an update\n";
  show();

  std::cout << "\nbroadcast to the primary and the remaining copies:\n";
  for (auto& c : copies) c.version = 4;
  for (auto& c : copies) c.locked = false;
  show();

  const bool consistent = std::all_of(copies.begin(), copies.end(),
                                      [&](const PlanCopy& c) { return c.version == copies[0].version; });
  std::cout << "\nall copies agree: " << (consistent ? "yes" : "NO") << "\n";

  // Now the failure the locking mechanism exists to prevent.
  std::cout << "\nWithout the lock, two clients could commit different updates:\n";
  std::vector<PlanCopy> racy = {{"dispatch centre (primary)", 4, false}, {"train 4012", 5, false}};
  for (const auto& c : racy) std::cout << "  " << pad(c.site, 28) << "version " << c.version << "\n";
  std::cout << "  -> the primary and the copy disagree: a plan nobody can trust\n";

  std::cout << "\nOnboard queries read the local copy with negligible delay, which is the\n";
  std::cout << "only way to meet the real-time requirement; the central database is\n";
  std::cout << "where backup, recovery, audit trails and security come from COTS.\n";
}

// ---------------------------------------------------------------- §9.3
// Periodic sampling, three bands, three different clients.

struct Sensor {
  std::string name;
  double low_alarm;
  double low_warn;
  double high_warn;
  double high_alarm;
  double value;
};

void sensor_acquisition() {
  heading("9.3  Sensor data acquisition — one mechanism, many sensors");

  const std::vector<Sensor> sensors = {
      {"oil pressure (psi)", 20, 30, 70, 90, 38},
      {"oil temperature (C)", 0, 40, 110, 130, 132},
      {"fuel quantity (gal)", 40, 120, 1e9, 1e9, 96},
      {"drawbar force (klb)", -1e9, -1e9, 300, 360, 327},
  };

  std::cout << pad("sensor", 24) << padLeft("value", 8) << "   band          notified\n";
  rule();
  for (const auto& s : sensors) {
    std::string band;
    std::string notified;
    if (s.value <= s.low_alarm || s.value >= s.high_alarm) {
      band = "ALARM";
      notified = "engineer, dispatcher, maintainer";
    } else if (s.value <= s.low_warn || s.value >= s.high_warn) {
      band = "warning";
      notified = "engineer, maintainer";
    } else {
      band = "normal";
      notified = "engineer (display only)";
    }
    std::cout << pad(s.name, 24) << padLeft(std::to_string(static_cast<int>(s.value)), 8)
              << "   " << pad(band, 14) << notified << "\n";
  }
  rule();
  std::cout << "\nFour different devices, one mechanism: sample periodically, compare with\n";
  std::cout << "preset limits, notify the client that owns that band. Without a common\n";
  std::cout << "mechanism every developer invents a slightly different one, and the\n";
  std::cout << "system becomes more difficult to maintain.\n";
}

// ---------------------------------------------------------------- §9.3
// Release planning: a vertical slice first, then risk-ordered releases.

struct Scenario {
  std::string name;
  std::vector<std::string> interfaces;  // critical architectural interfaces touched
  int risk;                             // 1 = highest
};

void release_plan() {
  heading("9.3  Release management — a vertical slice, then risk first");

  const std::vector<Scenario> scenarios = {
      {"Route Train (primary)", {"Displays", "TrainPlanDatabase", "Messages", "DispatcherApplications"}, 2},
      {"Monitor Train Systems (primary)", {"Displays", "Messages", "EngineerApplications"}, 2},
      {"Monitor Traffic (primary)", {"Displays", "TrackDatabase", "Messages", "DispatcherApplications"}, 1},
      {"create a plan from an existing one; modify a plan",
       {"TrainPlanDatabase", "Displays", "DispatcherApplications"}, 1},
      {"detailed monitoring; failure prediction; maintainer review",
       {"EngineerApplications", "Displays", "Messages"}, 2},
      {"manual and automatic collision avoidance; track via TTMS or GPS",
       {"TrackDatabase", "Messages", "Devices", "DispatcherApplications"}, 3},
  };

  const std::set<std::string> all = {"Devices", "Messages", "TrainPlanDatabase",
                                     "TrackDatabase", "Displays", "EngineerApplications",
                                     "DispatcherApplications"};

  std::cout << "The vertical slice — the primary scenarios of three use cases:\n";
  const std::vector<int> slice = {0, 1, 2};
  for (int i : slice) std::cout << "  - " << scenarios[i].name << "\n";
  std::set<std::string> touched;
  for (int i : slice)
    for (const auto& f : scenarios[i].interfaces) touched.insert(f);
  std::cout << "  interfaces touched: " << touched.size() << " of " << all.size() << " —";
  for (const auto& f : all)
    if (!touched.count(f)) std::cout << " not yet: " << f;
  std::cout << "\n  only the device layer waits; that is the point of a slice, not an accident\n\n";

  std::cout << "If that executable product runs the three scenarios, the strategic\n";
  std::cout << "assumptions hold. Then a stream of releases, highest risk first:\n";
  const std::vector<std::vector<int>> releases = {{3}, {4}, {5}};
  int n = 1;
  for (const auto& r : releases) {
    std::cout << "\nrelease " << n++ << " (about 3 months later)\n";
    int worst = 4;
    for (int i : r) {
      worst = std::min(worst, scenarios[i].risk);
      std::cout << "  - " << scenarios[i].name << "\n";
    }
    std::cout << "  highest risk in this release: " << worst << " (1 = highest)\n";
  }

  std::set<std::string> covered;
  for (const auto& r : releases)
    for (int i : r)
      for (const auto& f : scenarios[i].interfaces) covered.insert(f);
  std::cout << "\nAfter three releases, " << covered.size() << " of " << all.size()
            << " interfaces have been exercised by scenario tests.\n";
  std::cout << "For a 12- to 18-month cycle that is a stable release every three months,\n";
  std::cout << "each one attacking the highest remaining risk. For a control system this\n";
  std::cout << "means testing positive control early, so control holes surface while they\n";
  std::cout << "are still cheap.\n";
}

}  // namespace

int main() {
  std::cout << "Chapter 9 — Control system: companion program\n";
  std::cout << "Booch, Object-Oriented Analysis and Design with Applications, 3rd ed., pp. 375-412\n";

  allocation();
  message_passing();
  distributed_plans();
  sensor_acquisition();
  release_plan();

  std::cout << "\n";
  rule('=');
  std::cout << "Three key abstractions — trains, tracks, plans.\n";
  std::cout << "Four mechanisms — message passing, train schedule planning, displaying\n";
  std::cout << "information, sensor data acquisition. \"These four mechanisms form the\n";
  std::cout << "soul of our system.\"\n";
  rule('=');
  return 0;
}
