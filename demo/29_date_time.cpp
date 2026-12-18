// Demo 29 for Chapter 22 - Date and Time Utilities
// Interactive chrono tour. g++ 12 compatible (no <format>, no tzdb), deterministic output.

#include <chrono>
#include <iostream>
#include <regex>
#include <string>

using namespace std;
using namespace std::chrono;

static const char* weekdayName(unsigned idx)
{
    static const char* names[] { "Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday" };
    return names[idx % 7];
}

static void printTime(const char* label, seconds sinceEpoch)
{
    auto s { sinceEpoch.count() };
    cout << "  " << label << ": " << (s / 3600) % 24 << "h" << (s / 60) % 60 << "m" << s % 60 << "s\n";
}

int main()
{
    cout << "=== Chrono Tour ===\n\n";

    // --- 1. Compile-time rational numbers ---
    cout << "-- 1. ratio: compile-time rational numbers --\n";
    using r1 = ratio<1, 60>;
    using r2 = ratio<1, 30>;
    using result = ratio_add<r1, r2>::type;
    using res = ratio_less<r2, r1>;
    cout << "  r1 = " << r1::num << "/" << r1::den << '\n'
         << "  r2 = " << r2::num << "/" << r2::den << '\n'
         << "  r1 + r2 = " << result::num << "/" << result::den << '\n'
         << "  r2 < r1: " << res::value << " (0 = false)\n"
         << "  milli = " << milli::num << "/" << milli::den << '\n'
         << '\n';

    // --- 2. Durations: definition, arithmetic, conversion ---
    cout << "-- 2. durations --\n";
    duration<long, ratio<60>> d1 { 123 }; // tick = 60 seconds
    cout << "  d1 = " << d1.count() << " ticks of 60s = " << duration_cast<seconds>(d1).count() << "s\n";
    duration<double> d2 { duration<double>::max() };
    cout << "  d2 is the max double duration (value machine-dependent)\n";
    duration<long, ratio<60>> d3 { 10 };  // 10 minutes
    duration<long, ratio<1>> d4 { 14 };   // 14 seconds
    if (d3 > d4) { cout << "  10min > 14s: d3 > d4\n"; }
    ++d4;   // 15 seconds
    d4 *= 2; // 30 seconds
    duration<double, ratio<60>> d5 { d3 + d4 }; // minutes
    duration<long, ratio<1>> d6 { d3 + d4 };    // seconds
    cout << "  10min + 30s = " << d5.count() << "min or " << d6.count() << "s\n";
    duration<long> d7 { 30 }; // 30 seconds
    duration<double, ratio<60>> d8 { d7 }; // implicit -> 0.5 minutes (floating point needed)
    cout << "  " << d7.count() << "s = " << d8.count() << "min (implicit, floating-point rep)\n";
    cout << "  duration_cast<minutes>(30s) = " << duration_cast<minutes>(d7).count()
         << "min (explicit cast truncates!)\n";
    duration<long, ratio<60>> d9 { 10 };  // minutes
    duration<long> d10 { d9 };            // seconds (integral widening is fine)
    cout << "  " << d9.count() << "min = " << d10.count() << "s (implicit widening)\n"
         << '\n';

    // --- 3. Predefined durations and literals ---
    cout << "-- 3. predefined durations and literals --\n";
    auto t { hours { 1 } + minutes { 23 } + seconds { 45 } };
    cout << "  1h + 23min + 45s = " << seconds { t }.count() << "s\n";
    auto myDuration { 42min };
    cout << "  literal 42min = " << myDuration.count() << " ticks of 60s\n";
    // seconds s { 90 }; minutes m { s };   // Error! 1.5min has a remainder
    // seconds s2 { 60 }; minutes m2 { s2 }; // Also error: any potential remainder fails
    minutes m3 { 2 }; seconds s3 { m3 };     // fine: always integral
    cout << "  2min = " << s3.count() << "s; remainder-prone conversions do not compile\n"
         << '\n';

    // --- 4. hh_mm_ss ---
    cout << "-- 4. hh_mm_ss --\n";
    hh_mm_ss hms { 5025s };
    cout << "  5025s -> " << hms.hours().count() << "h " << hms.minutes().count()
         << "m " << hms.seconds().count() << "s (negative: " << hms.is_negative() << ")\n";
    hh_mm_ss hms2 { -5025s };
    cout << "  -5025s -> getters " << hms2.hours().count() << "h " << hms2.minutes().count()
         << "m " << hms2.seconds().count() << "s (negative: " << hms2.is_negative() << ")\n"
         << '\n';

    // --- 5. Clocks and timing ---
    cout << "-- 5. clocks --\n";
    cout << "  steady_clock::is_steady: " << steady_clock::is_steady << '\n'
         << "  system_clock::is_steady: " << system_clock::is_steady << '\n';
    auto start { steady_clock::now() };
    double acc { 0 };
    for (int i { 0 }; i < 100'000; ++i) { acc += i * 0.5; }
    auto end { steady_clock::now() };
    auto diff { end - start };
    // Elapsed value intentionally not printed: timer readings are machine-dependent.
    (void)diff; // use the result so the compiler cannot optimize the loop away
    cout << "  timed 100000 iterations (elapsed ticks kept internal); acc used: "
         << (acc > 0) << '\n'
         << '\n';

    // --- 6. Time points ---
    cout << "-- 6. time points --\n";
    time_point<steady_clock> tp1;
    tp1 += minutes { 10 };
    duration<double> dtp { tp1.time_since_epoch() };
    cout << "  epoch + 10min = " << dtp.count() << "s\n";
    time_point<steady_clock, seconds> tpSeconds { 42s };
    time_point<steady_clock, milliseconds> tpMilliseconds { tpSeconds }; // implicit
    cout << "  42s as milliseconds: " << tpMilliseconds.time_since_epoch().count() << "ms\n";
    time_point<steady_clock, milliseconds> tpMs2 { 42'424ms };
    time_point<steady_clock, seconds> tpSec2 { time_point_cast<seconds>(tpMs2) };
    milliseconds back { tpSec2.time_since_epoch() };
    cout << "  time_point_cast 42424ms -> " << tpSec2.time_since_epoch().count()
         << "s -> " << back.count() << "ms (truncated!)\n"
         << '\n';

    // --- 7. Creating dates ---
    cout << "-- 7. creating dates --\n";
    year y1 { 2020 };
    auto y2 { 2020y };
    month m1 { 6 };
    auto m2 { June };
    day dd1 { 22 };
    auto dd2 { 22d };
    year_month_day fulldate1 { 2020y, June, 22d };
    auto fulldate2 { 2020y / June / 22d };
    auto fulldate3 { 22d / June / 2020y };
    year_month_weekday nthMonday { Monday[3] / June / 2020 };
    auto june22 { June / 22d };
    year_month_day_last lastOfJune { 2020y / June / last };
    cout << "  2020y/June/22d ok: " << fulldate2.ok()
         << "; 22d/June/2020y ok: " << fulldate3.ok()
         << "; 3rd Monday of June 2020 ok: " << nthMonday.ok() << '\n'
         << "  June/last (2020) = day " << unsigned(lastOfJune.day()) << '\n';
    year_month_day invalid { 2020y / February / 30d };
    cout << "  2020y/February/30d ok: " << invalid.ok() << " (0 = invalid)\n";
    year_month_day june22_2020 { 2020y / June / 22d };
    weekday wd { sys_days { june22_2020 } };
    cout << "  weekday of 2020-06-22: " << wd.c_encoding() << " = " << weekdayName(wd.c_encoding()) << '\n'
         << '\n';

    // --- 8. Date arithmetic: serial vs field-based ---
    cout << "-- 8. date arithmetic --\n";
    auto t5 { sys_days { 2020y / June / 22d } + 9h + 35min + 10s };
    auto t6 { t5 + years { 1 } }; // adds an AVERAGE year (31,556,952s) to a serial type!
    printTime("t5            (2020-06-22 09:35:10)", duration_cast<seconds>(t5.time_since_epoch()));
    printTime("t5 + years{1} (surprise!)          ", duration_cast<seconds>(t6.time_since_epoch()));
    sys_days t5_days { time_point_cast<days>(t5) };
    seconds t5_seconds { t5 - t5_days };
    year_month_day t5_ymd { t5_days };
    year_month_day t7_ymd { t5_ymd + years { 1 } }; // exact calendar year on field type
    auto t7 { sys_days { t7_ymd } + t5_seconds };
    printTime("field-based +1y (exact)            ", duration_cast<seconds>(t7.time_since_epoch()));
    cout << '\n';

    // --- 9. Interactive: validate a date (Exercise 22-2 style) ---
    cout << "-- 9. validate a date --\n";
    const regex datePattern { R"((\d{4})-(\d{1,2})-(\d{1,2}))" };
    cout << "Enter a date (yyyy-mm-dd, 2020-06-22): " << flush;
    string input;
    getline(cin, input);
    cout << input << '\n'; // echo as a terminal would
    smatch m;
    if (regex_match(input, m, datePattern)) {
        year_month_day ymd { year { stoi(m[1]) } / month { static_cast<unsigned>(stoul(m[2])) } / day { static_cast<unsigned>(stoul(m[3])) } };
        if (ymd.ok()) {
            weekday w { sys_days { ymd } };
            cout << "  valid date; weekday: " << weekdayName(w.c_encoding()) << '\n';
        } else {
            cout << "  '" << input << "' is not a valid calendar date!\n";
        }
    } else {
        cout << "  '" << input << "' is not in yyyy-mm-dd format!\n";
    }

    // --- 10. Time zones ---
    cout << "\n-- 10. time zones --\n";
    cout << "  This libstdc++ has no tzdb support (_GLIBCXX_USE_TZDB off), so\n"
         << "  locate_zone()/zoned_time cannot run here; see the book panels for\n"
         << "  get_tzdb(), to_local(), and zoned_time<America/New_York> examples.\n";

    return 0;
}
