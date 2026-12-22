// architecture.cpp — companion program for Chapter 8 ("System Architecture:
// Satellite-Based Navigation") of Grady Booch, Object-Oriented Analysis and
// Design with Applications, 3rd ed. (pp. 333-373).
//
// The chapter contains no listings. This program makes five of its arguments
// executable:
//
//   1. the context boundary and what each actor costs you            (§8.1)
//   2. allocating system use cases to segments, white-box            (§8.1-8.2)
//   3. the 168-hour budget and the critical path that fits in 48    (§8.2)
//   4. four redundancy strategies and what they buy                 (§8.2)
//   5. five change requests and where each one stops                (§8.3-8.4)
//
// Build:  g++ -std=c++17 -O2 -Wall -Wextra -o demo/architecture demo/architecture.cpp

#include <algorithm>
#include <cmath>
#include <iomanip>
#include <iostream>
#include <map>
#include <numeric>
#include <set>
#include <sstream>
#include <string>
#include <vector>

namespace {

constexpr int kWidth = 78;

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

std::string hhmm(int minutes) {
  std::ostringstream os;
  os << (minutes / 60) << "h" << std::setw(2) << std::setfill('0') << (minutes % 60) << "m";
  return os.str();
}

// ---------------------------------------------------------------- §8.1
// The context diagram puts six actors outside the boundary. Moving one inside
// means you have agreed to build it. This is the scope of the contract.

struct Actor {
  std::string name;
  std::string why_outside;
  std::string cost_inside;
  bool book_inside;  // false for all six
};

void context_boundary() {
  heading("8.1  Context — who is inside the SatelliteNavigationSystem?");

  const std::vector<Actor> actors = {
      {"User", "depends on the SNS for navigation information",
       "you are now building receivers as well as the system that feeds them", false},
      {"Operator", "the customer's focus is navigation service, not the enterprise running it",
       "you are in the operations business: staffing, shifts, procedures, training", false},
      {"Maintainer", "maintenance is a separate contract in the book's scenario",
       "you own spares, depot-level repair and the maintenance organization", false},
      {"ExternalPower", "primary power is supplied by an external system",
       "you are building power generation and distribution", false},
      {"ExternalCommunications", "some communications are purchased services",
       "you are a telecom operator, with the licenses and tariffs that implies", false},
      {"Atmosphere/Space", "it is the transmission medium, and it is regulated",
       "you would be building gravity and weather, and negotiating with physics", false},
  };

  std::cout << "The book's boundary (Figure 8-1): all six actors are OUTSIDE.\n\n";
  std::cout << pad("actor", 24) << pad("why it is an actor", 34) << "inside?\n";
  rule();
  int inside = 0;
  for (const auto& a : actors) {
    if (a.book_inside) ++inside;
    std::cout << pad(a.name, 24) << pad(a.why_outside.substr(0, 32), 34)
              << (a.book_inside ? "yes" : "no") << "\n";
  }
  rule();
  std::cout << inside << " of " << actors.size() << " actors are inside the boundary.\n\n";

  std::cout << "If you move an actor inside, you have agreed to build it:\n";
  for (const auto& a : actors) std::cout << "  " << pad(a.name, 24) << "-> " << a.cost_inside << "\n";

  std::cout << "\nThe same diagram would be correct with Operator and Maintainer inside,\n";
  std::cout << "for a turnkey contract that includes operations and maintenance.\n";
  std::cout << "Both are right; what is not right is a boundary nobody wrote down.\n";
}

// ---------------------------------------------------------------- §8.1-8.2
// Eight system use cases, and the segment that actually performs each one.
// Derived from the white-box activity diagram of Figure 8-7.

struct SystemUseCase {
  std::string name;
  std::string at_system_level;
  std::string performed_by;     // the segment that executes
  std::string commanded_by;     // who orders it
};

void allocation() {
  heading("8.1  Allocating the eight system use cases to segments");

  const std::vector<SystemUseCase> cases = {
      {"Launch Satellite", "Prepare for Launch + Launch", "LaunchSegment", "GroundSegment"},
      {"Fly to Separation Point", "Fly to Separation Point", "LaunchSegment", "GroundSegment"},
      {"Activate Satellite", "Activate Satellite", "SatelliteSegment", "GroundSegment"},
      {"Separate Satellite", "Separate Satellite", "LaunchSegment", "GroundSegment"},
      {"Move Satellite into Orbit", "Move into Orbit", "SatelliteSegment", "GroundSegment"},
      {"Perform Satellite Checkout", "Perform Checkout", "SatelliteSegment", "GroundSegment"},
      {"Prepare for Operations", "Perform Operation Preparations", "SatelliteSegment", "GroundSegment"},
      {"Transmit Initial Position Information", "Transmit Initial Position Information",
       "SatelliteSegment", "GroundSegment"},
  };

  std::cout << pad("system use case", 40) << pad("performed by", 18) << "commanded by\n";
  rule();

  std::map<std::string, int> performs, commands;
  for (const auto& c : cases) {
    ++performs[c.performed_by];
    ++commands[c.commanded_by];
    std::cout << pad(c.name, 40) << pad(c.performed_by, 18) << c.commanded_by << "\n";
  }
  rule();

  std::cout << "\nload per segment (use cases performed):\n";
  for (const char* seg : {"GroundSegment", "LaunchSegment", "SatelliteSegment", "UserSegment"}) {
    std::cout << "  " << pad(seg, 20) << padLeft(std::to_string(performs[seg]), 2)
              << " performed";
    if (commands.count(seg)) std::cout << ", " << commands[seg] << " commanded";
    if (performs[seg] == 0) std::cout << "   <- commands everything, performs nothing";
    std::cout << "\n";
  }

  std::cout << "\nThe UserSegment appears in none of the eight: Initialize Operations\n";
  std::cout << "brings the system into service, it does not yet serve anyone. The\n";
  std::cout << "UserSegment only starts working when position information flows.\n";
  std::cout << "Cohesion check: every performing segment holds closely related\n";
  std::cout << "capabilities (one launches, one operates in orbit), and the two\n";
  std::cout << "segments are coupled through a single command interface.\n";
}

// ---------------------------------------------------------------- §8.2
// Table 8-3's allocations with a precedence graph drawn for this page. The
// clock time is the longest path through the graph; the sum is the work.

struct Task {
  std::string id;
  std::string segment;
  std::string use_case;
  int minutes;
  std::vector<std::string> after;
};

void schedule_128_hours() {
  heading("8.2  The 168-hour requirement — 80 hours of work, 48 hours of clock");

  const std::vector<Task> tasks = {
      {"G_CL", "Ground", "Control Launch", 682, {}},
      {"L_L", "Launch", "Launch", 690, {}},           // launcher prep runs in parallel
      {"L_FLY", "Launch", "Fly to Separation Point", 17, {"L_L"}},
      {"G_CF", "Ground", "Control Flight", 17, {"L_FLY"}},
      {"L_CSA", "Launch", "Command Satellite Activation", 1, {"L_FLY"}},
      {"G_CSA", "Ground", "Command Satellite Activation", 1, {"L_CSA"}},
      {"S_ACT", "Satellite", "Activate Satellite", 3, {"L_CSA"}},
      {"L_SEP", "Launch", "Separate Satellite", 4, {"S_ACT"}},
      {"G_CSS", "Ground", "Command Satellite Separation", 1, {"L_SEP"}},
      {"S_MO", "Satellite", "Maneuver to Orbit", 825, {"L_SEP"}},
      {"G_COP", "Ground", "Control Orbit Positioning", 5, {"S_MO"}},
      {"G_CSC", "Ground", "Command Satellite Checkout", 990, {"S_MO"}},
      {"S_PFO", "Satellite", "Prepare for Operations", 1289, {"S_MO"}},
      {"G_CON", "Ground", "Conduct Operation Preparations", 270, {"G_CSC"}},
      {"G_CO", "Ground", "Command Operation", 1, {"G_CON", "S_PFO"}},
      {"S_TRN", "Satellite", "Transmit Initial Position Information", 3, {"G_CO"}},
  };

  std::map<std::string, int> start, finish, total;
  std::map<std::string, std::string> critical_from;
  int longest = 0;

  for (const auto& t : tasks) total[t.id] = t.minutes;

  // Relax repeatedly; the graph is a DAG and small.
  for (std::size_t pass = 0; pass < tasks.size() + 1; ++pass) {
    for (const auto& t : tasks) {
      int best = 0;
      std::string from;
      for (const auto& p : t.after) {
        if (total[p] > best) { best = total[p]; from = p; }
      }
      start[t.id] = best;
      finish[t.id] = best + t.minutes;
      total[t.id] = finish[t.id];
      critical_from[t.id] = from;
    }
  }

  std::string last_id;
  for (const auto& t : tasks) {
    if (finish[t.id] > longest) { longest = finish[t.id]; last_id = t.id; }
  }

  const int work = std::accumulate(tasks.begin(), tasks.end(), 0,
                                   [](int acc, const Task& t) { return acc + t.minutes; });

  std::cout << pad("task", 8) << pad("use case", 34) << padLeft("start", 10)
            << padLeft("end", 10) << padLeft("dur", 9) << "\n";
  rule();
  for (const auto& t : tasks) {
    std::cout << pad(t.id, 8) << pad(t.use_case.substr(0, 32), 34)
              << padLeft(hhmm(start[t.id]), 10) << padLeft(hhmm(finish[t.id]), 10)
              << padLeft(hhmm(t.minutes), 9) << "\n";
  }
  rule();

  std::cout << "sum of all allocations : " << padLeft(hhmm(work), 9) << "\n";
  std::cout << "clock time (longest path): " << padLeft(hhmm(longest), 9) << "\n";
  std::cout << "requirement            : " << padLeft("48h00m", 9) << "\n";
  std::cout << "slack                  : " << padLeft(hhmm(2880 - longest), 9) << "\n";

  std::cout << "\ncritical path: ";
  std::vector<std::string> path;
  for (std::string id = last_id; !id.empty(); id = critical_from[id]) path.push_back(id);
  std::reverse(path.begin(), path.end());
  for (std::size_t i = 0; i < path.size(); ++i) {
    std::cout << (i ? " -> " : "") << path[i];
    if (i == 3) { std::cout << "\n               "; }
  }
  std::cout << "\n\n" << (longest <= 2880 ? "The 7-day requirement is met" : "The requirement is NOT met")
            << " with " << hhmm(longest) << " of clock time.\n";
  std::cout << "The " << hhmm(work) << " of allocated work fits only because the actions\n";
  std::cout << "overlap: ground preparation and launcher preparation start together, and\n";
  std::cout << "the ground's commanding activities run inside the satellite's long\n";
  std::cout << "checkout-and-prepare window.\n";
}

// ---------------------------------------------------------------- §8.2
// Redundancy, priced. p is the probability that one instance survives a year.

struct Strategy {
  std::string name;
  double availability;
  int spares;
  bool survives_site_loss;
  std::string comment;
};

void redundancy() {
  heading("8.2  Functional redundancy — one strategy per segment");

  const double p = 0.90;

  const std::vector<Strategy> options = {
      {"none", p, 0, false, "single point of failure; cheapest and indefensible here"},
      {"hot-swap pair", 1.0 - (1.0 - p) * (1.0 - p), 1, false,
       "both active, backup takes over: strong, but one site"},
      {"two dispersed sites", 1.0 - std::pow(1.0 - (1.0 - (1.0 - p) * (1.0 - p)), 2.0), 3, true,
       "each site is itself redundant; survives losing a site"},
      {"constellation spares", 1.0 - std::pow(1.0 - p, 3), 2, true,
       "redundancy across the constellation, plus spares on orbit or ready"},
      {"replace the unit", p, 1, false, "the whole segment is a consumable"},
  };

  std::cout << pad("strategy", 24) << padLeft("availability", 14) << padLeft("spares", 8)
            << "  survives a site loss\n";
  rule();
  for (const auto& s : options) {
    std::cout << pad(s.name, 24) << padLeft(std::to_string(s.availability).substr(0, 5), 14)
              << padLeft(std::to_string(s.spares), 8) << "  " << (s.survives_site_loss ? "yes" : "no")
              << "\n";
  }
  rule();
  std::cout << "\nThe book's choices:\n";
  std::cout << "  GroundSegment  two dispersed sites, each with hot-swappable equipment\n";
  std::cout << "  LaunchSegment  two dispersed sites, same equipment approach\n";
  std::cout << "  SatelliteSegment  redundancy across the constellation + spares\n";
  std::cout << "  UserSegment    replace the whole segment; internal redundancy is\n";
  std::cout << "                 the segment designer's problem\n";
  std::cout << "\nNote the revision: the first decision was hot-swap inside one site.\n";
  std::cout << "The deployment diagram (Figure 8-9) made the site-loss failure mode\n";
  std::cout << "visible, and the architecture changed before any code existed.\n";
}

// ---------------------------------------------------------------- §8.3-8.4
// Change requests, and the subsystems each one reaches.

struct Change {
  std::string name;
  std::string request;
  std::vector<std::string> must_change;   // red
  std::vector<std::string> touched;       // amber
  std::string verdict;
};

void change_impact() {
  heading("8.4  Post-transition changes and their blast radius");

  const std::vector<Change> changes = {
      {"use other constellations",
       "Also use position transmissions from GPS, GLONASS and Galileo",
       {"UserSegment.Receiver"},
       {"UserSegment.Processor"},
       "Isolated to the User segment, and an upgrade rather than a redesign."},
      {"search and rescue",
       "Receive distress beacons and relay them to civil authorities",
       {"SatelliteSegment.NavigationPayload"},
       {"GroundSegment.ControlCenter", "GroundSegment.TT&C"},
       "Largest impact on Satellite; had it been anticipated, operational only."},
      {"new ControlCenter hardware",
       "Replace the ControlCenter subsystem after years of service",
       {"GroundSegment.ControlCenter"},
       {},
       "The abstraction firewall: no client depends on the old workstation."},
      {"new telecom standard",
       "A fundamental change in networking standards",
       {"LaunchSegment.Gateway", "GroundSegment.Gateway"},
       {},
       "Only the Gateway subsystems know about networks."},
      {"new launcher",
       "Switch to a different launch vehicle",
       {"LaunchSegment.Launcher", "LaunchSegment.LaunchCenter"},
       {"GroundSegment.ControlCenter"},
       "Contained in the Launch segment; the command interface is unchanged."},
  };

  for (const auto& c : changes) {
    std::cout << "\n" << c.name << " — " << c.request << "\n";
    rule('.');
    std::cout << "  must change : ";
    for (std::size_t i = 0; i < c.must_change.size(); ++i)
      std::cout << (i ? ", " : "") << c.must_change[i];
    std::cout << "\n  touched     : ";
    if (c.touched.empty()) std::cout << "(nothing else)";
    for (std::size_t i = 0; i < c.touched.size(); ++i)
      std::cout << (i ? ", " : "") << c.touched[i];
    std::cout << "\n  " << c.verdict << "\n";
  }

  int red = 0, amber = 0;
  for (const auto& c : changes) { red += static_cast<int>(c.must_change.size());
                                  amber += static_cast<int>(c.touched.size()); }
  std::cout << "\n";
  rule('=');
  std::cout << red << " subsystems must change across five requests, " << amber
            << " are touched.\n";
  std::cout << "Out of thirteen subsystems in the architecture, no request reaches more\n";
  std::cout << "than two. That is what \"none of the changes rends the fabric of our\n";
  std::cout << "existing architecture\" means in numbers.\n";
}

}  // namespace

int main() {
  std::cout << "Chapter 8 — System architecture: companion program\n";
  std::cout << "Booch, Object-Oriented Analysis and Design with Applications, 3rd ed., pp. 333-373\n";

  context_boundary();
  allocation();
  schedule_128_hours();
  redundancy();
  change_impact();

  std::cout << "\n";
  rule('=');
  std::cout << "Four segments, thirteen subsystems, one boundary somebody wrote down.\n";
  rule('=');
  return 0;
}
