// pragmatics.cpp — companion program for Chapter 7 ("Pragmatics") of
// Grady Booch, Object-Oriented Analysis and Design with Applications, 3rd ed.
//
// The chapter contains no listings. This program makes four of its arguments
// executable:
//
//   1. schedule calibration — best-case quotes versus observed delivery (§7.1)
//   2. the defect-discovery curve and defect density by class        (§7.5)
//   3. Chidamber–Kemerer product metrics with outlier flags           (§7.5)
//   4. Hantos's mapping of object-oriented concepts to Boehm's risks  (§7.9)
//
// Build:  g++ -std=c++17 -O2 -Wall -Wextra -o demo/pragmatics demo/pragmatics.cpp

#include <algorithm>
#include <cmath>
#include <iomanip>
#include <iostream>
#include <map>
#include <numeric>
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

// ---------------------------------------------------------------- §7.1
// Six developers quote a task. Each has a delivery record: the factor by
// which their quotes have historically been multiplied in reality.

struct Developer {
  std::string name;
  double quoted_weeks;    // what they said
  double observed_factor; // what actually happened, per quoted week
};

void schedule_calibration() {
  heading("7.1  Task planning — calibrating a schedule");

  const std::vector<Developer> team = {
      {"Okonkwo (senior, new domain)", 2.0, 1.9},
      {"Fischer (senior, known domain)", 2.0, 1.1},
      {"Adeyemi (mid, new tooling)", 3.0, 1.6},
      {"Marchetti (mid, steady)", 3.0, 1.2},
      {"Novak (junior, mentored)", 5.0, 1.5},
      {"Sato (junior, first project)", 4.0, 2.4},
  };

  std::cout << "The naive plan adds up the quotations.\n";
  std::cout << "The calibrated plan multiplies each by the developer's observed factor.\n\n";
  std::cout << pad("developer", 34) << padLeft("quoted", 8) << padLeft("factor", 8)
            << padLeft("real", 8) << "\n";
  rule();

  double naive = 0.0, real = 0.0, worst = 0.0, best = 1e9;
  for (const auto& d : team) {
    const double actual = d.quoted_weeks * d.observed_factor;
    naive += d.quoted_weeks;
    real += actual;
    worst = std::max(worst, d.observed_factor);
    best = std::min(best, d.observed_factor);
    std::cout << pad(d.name, 34) << padLeft(std::to_string(static_cast<int>(d.quoted_weeks)) + "w", 8)
              << padLeft(std::to_string(d.observed_factor).substr(0, 4) + "x", 8)
              << padLeft(std::to_string(static_cast<int>(std::lround(actual))) + "w", 8) << "\n";
  }
  rule();

  const double slip = real - naive;
  std::cout << pad("naive plan (sum of quotations)", 34) << padLeft(std::to_string(static_cast<int>(naive)) + "w", 8) << "\n";
  std::cout << pad("calibrated plan", 34) << padLeft(std::to_string(static_cast<int>(std::lround(real))) + "w", 8) << "\n";
  std::cout << pad("slip if nothing is calibrated", 34) << padLeft(std::to_string(static_cast<int>(std::lround(slip))) + "w", 8) << "\n";
  std::cout << pad("spread of factors", 34) << padLeft(std::to_string(best).substr(0, 4) + "-" +
                                                     std::to_string(worst).substr(0, 4) + "x", 8) << "\n\n";

  std::cout << "Nothing about the work changed; only the assumption did.\n";
  std::cout << "One developer quotes one week and another one month for the same task, and\n";
  std::cout << "both may take three weeks — the first underestimated, the second already\n";
  std::cout << "knew the difference between work time and calendar time.\n";

  const double implied_weeks_per_dev = real / static_cast<double>(team.size());
  std::cout << "\nMean calibrated load per developer: " << std::fixed << std::setprecision(1)
            << implied_weeks_per_dev << " weeks.\n";
  std::cout << "A schedule built on " << static_cast<int>(naive)
            << " weeks is one nobody on the team believes.\n";
  std::cout.unsetf(std::ios::fixed);
}

// ---------------------------------------------------------------- §7.5
// Weekly defect discoveries across a system test. Healthy projects peak near
// the midpoint and fall away; out-of-control projects keep a long tail.
// Release boundaries mark where a fresh incremental release enters test.

struct Curve {
  std::string label;
  std::vector<int> weekly;
  std::vector<int> release_weeks;
};

void print_curve(const Curve& c) {
  const int peak = *std::max_element(c.weekly.begin(), c.weekly.end());
  const int n = static_cast<int>(c.weekly.size());
  const int last_three = (c.weekly[n - 1] + c.weekly[n - 2] + c.weekly[n - 3]) / 3;

  std::cout << "\n" << c.label << "\n";
  rule();
  for (int w = 0; w < n; ++w) {
    const int rate = c.weekly[w];
    const int len = peak == 0 ? 0 : static_cast<int>(std::lround(38.0 * rate / peak));
    const bool is_release =
        std::find(c.release_weeks.begin(), c.release_weeks.end(), w) != c.release_weeks.end();
    std::cout << "week " << padLeft(std::to_string(w + 1), 2) << (is_release ? " *" : "  ")
              << padLeft(std::to_string(rate), 3) << "  " << std::string(len, '#') << "\n";
  }
  rule();

  const auto it = std::max_element(c.weekly.begin(), c.weekly.end());
  const int peak_week = static_cast<int>(std::distance(c.weekly.begin(), it)) + 1;
  std::cout << "peak: " << peak << " defects in week " << peak_week << " of " << n << "\n";
  std::cout << "mean of last three weeks / peak: " << std::fixed << std::setprecision(2)
            << (peak == 0 ? 0.0 : static_cast<double>(last_three) / peak) << "\n";
  std::cout.unsetf(std::ios::fixed);
}

void defect_discovery() {
  heading("7.5  Software quality — the defect-discovery rate");

  Curve healthy{"A project under control (bell-shaped, tail closes)",
                {2, 9, 21, 34, 46, 52, 49, 38, 24, 13, 6, 2},
                {3, 6, 9}};
  Curve wild{"A project out of control (the tail never closes)",
             {3, 10, 19, 27, 31, 29, 27, 24, 22, 19, 17, 15},
             {3, 6, 9}};

  print_curve(healthy);
  print_curve(wild);

  std::cout << "\n* marks a release boundary: each incremental release gets its own\n";
  std::cout << "  system test, so even a thin early release should show a bell.\n";
  std::cout << "\"The actual number of errors is less important than the slope of the line.\"\n";

  // Defect density by class: twenty classes, four of them pathological.
  std::vector<std::pair<std::string, int>> by_class = {
      {"ScheduleTimer", 20}, {"WateringController", 16}, {"ValveDriver", 12}, {"PlanParser", 9},
      {"Crop", 3},           {"TankSensor", 2},           {"CropEntry", 2},    {"Zone", 1},
      {"ReportPrinter", 1},  {"Report", 1},               {"Season", 1},       {"SensorBus", 1},
      {"Alert", 0},          {"AlertQueue", 0},           {"Heater", 0},       {"TemperatureSetpoint", 0},
      {"NutritionPlan", 0},  {"Valve", 0},                {"Clock", 0},        {"Logger", 0},
  };
  std::sort(by_class.begin(), by_class.end(),
            [](const auto& a, const auto& b) { return a.second > b.second; });

  const int total = std::accumulate(
      by_class.begin(), by_class.end(), 0,
      [](int acc, const auto& p) { return acc + p.second; });

  std::cout << "\nDefect density by class (" << by_class.size() << " classes, " << total
            << " defects)\n";
  rule();
  int running = 0;
  std::size_t classes_to_80 = 0;
  for (std::size_t i = 0; i < by_class.size(); ++i) {
    running += by_class[i].second;
    if (classes_to_80 == 0 && running * 100 >= total * 80) classes_to_80 = i + 1;
    const double scale = by_class.empty() ? 1.0 : static_cast<double>(by_class.front().second);
    const int len = static_cast<int>(std::lround(28.0 * by_class[i].second / scale));
    std::cout << pad(by_class[i].first, 22) << padLeft(std::to_string(by_class[i].second), 3)
              << "  " << std::string(len, '=') << "\n";
  }
  rule();
  std::cout << classes_to_80 << " of " << by_class.size() << " classes ("
            << (100 * classes_to_80 / by_class.size()) << "%) hold 80% of the defects.\n";
  std::cout << "Density itself stabilises after roughly 10,000 inspected lines; the\n";
  std::cout << "per-class view is what tells you where to look.\n";
}

// ---------------------------------------------------------------- §7.5
// Chidamber–Kemerer product metrics for a thirteen-class control system.

struct Klass {
  std::string name;
  int wmc;   // weighted methods per class
  int dit;   // depth of inheritance tree
  int noc;   // number of children
  int cbo;   // coupling between object classes
  int rfc;   // response for a class
  double lcom; // lack of cohesion in methods, 0..1
};

void ck_metrics() {
  heading("7.5  Product metrics — flagging out-lying classes");

  const std::vector<Klass> model = {
      {"Controller",        26, 1, 3, 9,  48, 0.62},
      {"WateringController",31, 2, 0, 12, 57, 0.81},
      {"TemperatureController", 19, 2, 0, 8, 34, 0.44},
      {"Valve",              5, 3, 0, 2,  7, 0.12},
      {"ValveDriver",       17, 4, 0, 7, 29, 0.73},
      {"TankSensor",        11, 3, 1, 6, 21, 0.35},
      {"SensorBus",          9, 5, 3, 5, 18, 0.28},
      {"Heater",             6, 3, 0, 3, 10, 0.19},
      {"Crop",               8, 1, 4, 3, 16, 0.31},
      {"CropEntry",          6, 5, 0, 4, 13, 0.22},
      {"ScheduleTimer",     23, 2, 0, 10, 44, 0.77},
      {"Zone",               7, 1, 2, 4, 14, 0.26},
      {"ReportPrinter",     13, 3, 0, 8, 26, 0.68},
  };

  const std::map<std::string, double> threshold = {
      {"WMC", 20}, {"DIT", 4}, {"NOC", 6}, {"CBO", 8}, {"RFC", 40}, {"LCOM", 0.8}};

  std::cout << pad("class", 24) << padLeft("WMC", 5) << padLeft("DIT", 5) << padLeft("NOC", 5)
            << padLeft("CBO", 5) << padLeft("RFC", 5) << padLeft("LCOM", 7) << "  flags\n";
  rule();

  int flagged = 0;
  std::map<std::string, int> flag_counts;
  for (const auto& k : model) {
    std::vector<std::string> flags;
    if (k.wmc > threshold.at("WMC")) { flags.push_back("WMC"); ++flag_counts["WMC"]; }
    if (k.dit > threshold.at("DIT")) { flags.push_back("DIT"); ++flag_counts["DIT"]; }
    if (k.noc > threshold.at("NOC")) { flags.push_back("NOC"); ++flag_counts["NOC"]; }
    if (k.cbo > threshold.at("CBO")) { flags.push_back("CBO"); ++flag_counts["CBO"]; }
    if (k.rfc > threshold.at("RFC")) { flags.push_back("RFC"); ++flag_counts["RFC"]; }
    if (k.lcom > threshold.at("LCOM")) { flags.push_back("LCOM"); ++flag_counts["LCOM"]; }
    if (!flags.empty()) ++flagged;

    std::string joined;
    for (const auto& f : flags) joined += (joined.empty() ? "" : ",") + f;
    std::cout << pad(k.name, 24) << padLeft(std::to_string(k.wmc), 5)
              << padLeft(std::to_string(k.dit), 5) << padLeft(std::to_string(k.noc), 5)
              << padLeft(std::to_string(k.cbo), 5) << padLeft(std::to_string(k.rfc), 5)
              << padLeft(std::to_string(k.lcom).substr(0, 4), 7) << "  " << joined << "\n";
  }
  rule();
  std::cout << flagged << " of " << model.size() << " classes trip at least one threshold.\n";
  std::cout << "by metric:";
  for (const auto& [metric, count] : flag_counts) std::cout << "  " << metric << "=" << count;
  std::cout << "\n\n";

  std::cout << "Readings the chapter gives:\n";
  std::cout << "  WMC  a class with far more methods than its peers is more complex, more\n";
  std::cout << "       application-specific, and often hosts more defects.\n";
  std::cout << "  DIT  deeper trees import more inherited functionality, hence more\n";
  std::cout << "       complexity; well-structured systems are forests, not one tall tree.\n";
  std::cout << "  NOC  more children means greater impact on the design, through reuse.\n";
  std::cout << "  CBO  loosely coupled classes have greater reuse potential.\n";
  std::cout << "  RFC  a class whose instances answer far more messages is more complex.\n";
  std::cout << "  LCOM low cohesion suggests an accidental abstraction: reabstract, or\n";
  std::cout << "       delegate the responsibilities.\n\n";
  std::cout << "Chidamber and Kemerer said thresholds should be derived per development\n";
  std::cout << "site; Kan found the practical use is to flag outliers for attention.\n";
}

// ---------------------------------------------------------------- §7.9
// Hantos's mapping, as the chapter summarises it. Columns are Boehm's eight
// risks; rows are a selection of Meyer's object-oriented concepts.

struct Cell { bool mitigates; bool exposes; };

struct RiskRow {
  std::string concept;
  std::vector<Cell> cells; // eight
};

void risk_mapping() {
  heading("7.9  Risks — mapping concepts to Boehm's top risks");

  const std::vector<std::string> risks = {
      "shortfalls: personnel", "shortfalls: schedule/budget/process",
      "shortfalls: COTS/external/legacy", "mismatches: requirements/UI",
      "shortfalls: architecture/performance", "stream of requirements changes",
      "shortfalls: externally performed tasks", "straining computer science"};

  auto N = Cell{false, false};
  auto M = Cell{true, false};
  auto X = Cell{false, true};

  const std::vector<RiskRow> rows = {
      {"architecture and instances",      {N, N, N, N, N, M, M, N}},
      {"abstraction and encapsulation",   {N, N, N, N, N, M, N, N}},
      {"inheritance",                     {N, N, N, N, X, N, N, N}},
      {"polymorphism",                    {N, N, N, N, X, N, N, N}},
      {"specialized analysis and design", {X, N, N, N, N, N, N, N}},
      {"object-oriented languages",       {X, N, N, N, N, N, N, N}},
      {"design by contract",              {N, N, N, N, M, N, N, N}},
      {"distributed objects",             {N, N, X, N, X, N, N, X}},
  };

  std::cout << "legend: M = mitigates, X = exposure, . = neutral\n\n";
  std::cout << pad("concept", 32);
  for (std::size_t i = 0; i < risks.size(); ++i) std::cout << " R" << i + 1;
  std::cout << "\n";
  rule();

  int mitigations = 0, exposures = 0;
  for (const auto& row : rows) {
    std::cout << pad(row.concept, 32);
    for (const auto& c : row.cells) {
      std::cout << "  " << (c.mitigates ? 'M' : (c.exposes ? 'X' : '.'));
      mitigations += c.mitigates ? 1 : 0;
      exposures += c.exposes ? 1 : 0;
    }
    std::cout << "\n";
  }
  rule();

  for (std::size_t i = 0; i < risks.size(); ++i) std::cout << " R" << i + 1 << "  " << risks[i] << "\n";

  std::cout << "\n" << mitigations << " mitigations, " << exposures << " exposures, "
            << (rows.size() * risks.size() - mitigations - exposures) << " neutral cells.\n";
  std::cout << "Boehm's classical risks apply to object-oriented development as they do\n";
  std::cout << "to any other approach. The mitigations cluster where structure and\n";
  std::cout << "encapsulation compartmentalise the ripple of a change.\n";
}

}  // namespace

int main() {
  std::cout << "Chapter 7 — Pragmatics: companion program\n";
  std::cout << "Booch, Object-Oriented Analysis and Design with Applications, 3rd ed., pp. 303-329\n";

  schedule_calibration();
  defect_discovery();
  ck_metrics();
  risk_mapping();

  std::cout << "\n";
  rule('=');
  std::cout << "The chapter's own summary, in its own order: development is more than code;\n";
  std::cout << "many management practices are unchanged; the steady state needs fewer, differently\n";
  std::cout << "deployed people; never integrate in one big bang; reuse must be institutionalized;\n";
  std::cout << "measure defects; documentation must not drive the process; tools differ; the\n";
  std::cout << "transition is a change of mindset; and risk management is how you collect on the\n";
  std::cout << "benefits.\n";
  rule('=');
  return 0;
}
