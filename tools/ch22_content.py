"""Chapter 22: Date and Time Utilities
Book pages 913-930 (book's printed 861-878). Source of truth: work/ch22/ (prose.txt, code_blocks.json).
Same structure as previous chapters: (level, title, summary_html, [callouts]).
Tables: duration member functions, clocks+epochs, time_point arithmetic, calendrical classes.
"""

INTRO = """
<p>This chapter discusses the time-related functionality of the C++ Standard Library, known
collectively as the <em>chrono library</em> &mdash; a collection of classes and functions to work
with time and dates. Everything is defined in <code>&lt;chrono&gt;</code> in the
<code>std::chrono</code> namespace. The library consists of <strong>durations</strong>,
<strong>clocks</strong>, <strong>time points</strong>, <strong>dates</strong>, and
<strong>time zones</strong>. Before discussing each component, the chapter digresses into the
compile-time rational number support (<code>&lt;ratio&gt;</code>), which the chrono library uses
heavily.</p>
<ul class="chapter-bullets">
  <li><strong>Ratios</strong> &mdash; exact compile-time rational numbers
  (<code>ratio&lt;n, d&gt;</code>), their normalization, arithmetic
  (<code>ratio_add</code>, &hellip;) and comparison (<code>ratio_less</code>, &hellip;) templates,
  and the SI type aliases (<code>milli</code>, <code>kilo</code>, &hellip;).</li>
  <li><strong>Time</strong> &mdash; <code>duration</code> (ticks + tick period, conversions with
  <code>duration_cast()</code>, predefined types, literals like <code>42min</code>,
  <code>hh_mm_ss</code>), clocks (<code>system_clock</code>, <code>steady_clock</code>, UTC/TAI/GPS
  clocks), and <code>time_point</code> (arithmetic, conversions with
  <code>time_point_cast()</code>).</li>
  <li><strong>Dates and time zones</strong> &mdash; the Gregorian calendrical classes
  (<code>year</code>/<code>month</code>/<code>day</code>, <code>year_month_day</code>, weekday
  types, the <code>2020y / June / 22d</code> syntax), serial vs field-based types and date
  arithmetic, localized printing, and the IANA time zone database with
  <code>zoned_time</code>.</li>
</ul>
"""

SECTIONS = [
    (3, "Compile-Time Rational Numbers", """
<p>The Ratio library (defined in <code>&lt;ratio&gt;</code>, namespace <code>std</code>) exactly
represents any finite rational number usable at compile time. The numerator and denominator are
compile-time constants of type <code>std::intmax_t</code> &mdash; a signed integer type with the
maximum width supported by the compiler. Because of their compile-time nature, you cannot define
a <code>ratio</code> object or call member functions on it: <code>ratio</code> is a class
template, and one instantiation represents one rational number, named with type aliases
(<code>using r1 = ratio&lt;1, 60&gt;;</code> for 1/60). The numerator and denominator are
accessible as the compile-time constants <code>r1::num</code> and <code>r1::den</code>. They must
be known at compile time &mdash; runtime variables are a compilation error, but <code>const</code>
variables work.</p>
<ul class="chapter-bullets">
  <li><strong>Normalization.</strong> For <code>ratio&lt;n, d&gt;</code> the greatest common
  divisor is computed and the fraction is reduced: <code>num = sign(n)*sign(d)*abs(n)/gcd</code>
  and <code>den = abs(d)/gcd</code>.</li>
  <li><strong>Arithmetic.</strong> The standard arithmetic operators can&rsquo;t be used (the
  operations happen on <em>types</em>, at compile time). Instead, the class templates
  <code>ratio_add</code>, <code>ratio_subtract</code>, <code>ratio_multiply</code>, and
  <code>ratio_divide</code> compute addition, subtraction, multiplication, and division; the
  resulting ratio type is their embedded alias <code>type</code>.</li>
  <li><strong>Comparison.</strong> The templates <code>ratio_equal</code>,
  <code>ratio_not_equal</code>, <code>ratio_less</code>, <code>ratio_less_equal</code>,
  <code>ratio_greater</code>, and <code>ratio_greater_equal</code> evaluate at compile time and
  define a new type derived from <code>std::integral_constant</code> &mdash; a
  <code>bool_constant</code> such as <code>bool_constant&lt;true&gt;</code>; the result is read
  from its <code>value</code> data member.</li>
</ul>
<p>Since ratios are types, you cannot print them with <code>println("{}", r1)</code> &mdash; get
the numerator and denominator and print them separately. The final panel combines all of this;
the SI type aliases that follow come in handy as duration tick periods.</p>
""", []),

    (3, "Duration", """
<p>A duration is an interval between two points in time: the <code>duration</code> class template
stores a number of ticks and a tick period &mdash; the time in seconds between two ticks, given
as a compile-time <code>ratio</code> constant (so it can be a fraction of a second). The
template is <code>template &lt;class Rep, class Period = ratio&lt;1&gt;&gt; class duration</code>:
<code>Rep</code> is the arithmetic type storing the tick count (e.g. <code>long</code>,
<code>double</code>); <code>Period</code> is the tick period, defaulting to
<code>ratio&lt;1&gt;</code> (one second). Three constructors exist: default; one taking the
number of ticks; and one taking another duration (for conversion between tick periods).</p>
<p>Durations support <code>+ - * / % ++ -- += -= *= /= %=</code> and <code>==</code> /
<code>&lt;=&gt;</code>, plus <code>floor()</code>, <code>ceil()</code>, <code>round()</code>,
and <code>abs()</code> that behave as with numbers. The panel shows the declarations and
declaration-style examples (a tick of one second, one minute, a sixtieth of a second, and a
millisecond via the SI alias <code>milli</code>).</p>
<table class="booktable">
<tr><th>Member function</th><th>Description</th></tr>
<tr><td><code>count()</code></td><td>Returns the duration value as the number of ticks, with the <code>Rep</code> type.</td></tr>
<tr><td><code>zero()</code></td><td>Returns a duration with a value equivalent to zero.</td></tr>
<tr><td><code>min()</code> / <code>max()</code></td><td>Returns the minimum/maximum duration value representable by the <code>Rep</code> type.</td></tr>
</table>
""", []),

    (4, "Examples and Converting Durations", """
<p>The first panel demonstrates defining durations, arithmetic, printing, and converting between
tick periods. Each tick of <code>d1</code> is 60 seconds, so its value 123 prints as
<code>123min (123)</code>; <code>d2</code> holds the largest possible
<code>duration&lt;double&gt;</code>; <code>d3</code> (10 minutes) and <code>d4</code> (14
seconds, incremented and doubled to 30 seconds) compare across units
(<code>d3 &gt; d4</code>), add to <code>10min + 30s = 10.5min or 630s</code>, and 30 seconds
convert to <code>0.5min</code>.</p>
<ul class="chapter-bullets">
  <li><strong>Automatic conversion.</strong> <code>duration&lt;double, ratio&lt;60&gt;&gt; d5 { d3
  + d4 }</code> stores the sum in (fractional) minutes while
  <code>duration&lt;long, ratio&lt;1&gt;&gt; d6 { d3 + d4 }</code> stores it in seconds &mdash;
  conversion between units happens automatically.</li>
  <li><strong>Floating point when needed.</strong> Converting to a <em>smaller</em> unit-per-tick
  direction can produce a non-integral value: 30 seconds to minutes needs a floating-point
  <code>Rep</code>, otherwise you get cryptic compilation errors (second panel).</li>
  <li><strong><code>duration_cast()</code>.</strong> You can force the truncating conversion
  explicitly &mdash; 30 seconds becomes <em>0 minutes</em> because integer division is used.
  Converting the other way (10 integral minutes to 600 integral seconds) is fine without any
  cast, since an integral source always yields an integral result.</li>
</ul>
""", [
    ('Note', """<p>The second line of the example&rsquo;s output represents the largest possible
duration with type <code>double</code>; the exact value might differ between compilers.</p>"""),
]),

    (4, "Predefined Durations", """
<p>The library provides standard duration types in <code>std::chrono</code>. The exact type of
<em>X</em> depends on your compiler, but the C++ standard requires a signed integer type of at
least the specified size; the aliases use the SI ratio constants from the previous section.</p>
<ul class="chapter-bullets">
  <li>With these types, <code>duration&lt;long, ratio&lt;60&gt;&gt; d9 { 10 }</code> simply
  becomes <code>minutes d9 { 10 }</code>.</li>
  <li>A value like <code>hours { 1 } + minutes { 23 } + seconds { 45 }</code> gets an
  automatically deduced type; converting it with the predefined <code>seconds</code> constructor
  writes <code>5025s</code>.</li>
  <li><strong>Remainder rule.</strong> Since the predefined durations use integer types, any
  conversion that could end up with a non-integral value is a <em>compile-time</em> error &mdash;
  converting 90 seconds to minutes (1.5) fails, and so does 60 seconds to minutes, even though it
  is exactly 1: the compiler rejects any computation that could have a non-zero remainder. The
  reverse (minutes to seconds) always works.</li>
</ul>
""", []),

    (4, "Standard Literals", """
<p>The standard literals <code>h</code>, <code>min</code>, <code>s</code>, <code>ms</code>,
<code>us</code>, and <code>ns</code> create durations. Technically defined in
<code>std::literals::chrono_literals</code>, that namespace is an inline namespace (like the
string literals of Chapter 2), so any of the listed <code>using namespace</code> directives makes
them available; they also live directly in <code>std::chrono</code>. The example creates
<code>42min</code> as a duration of 42 minutes.</p>
""", []),

    (4, "hh_mm_ss", """
<p>The <code>hh_mm_ss</code> class template accepts a <code>Duration</code> and splits it into
hours, minutes, seconds, and subseconds. Getters <code>hours()</code>, <code>minutes()</code>,
<code>seconds()</code>, and <code>subseconds()</code> always return non-negative values;
<code>is_negative()</code> reports whether the original duration was negative. You&rsquo;ll use
this class in one of the exercises.</p>
""", []),

    (3, "Clock", """
<p>A clock is a class consisting of a <code>time_point</code> and a <code>duration</code>. The
epoch of a clock is the time at which it starts counting. The standard clocks:</p>
<table class="booktable">
<tr><th>Clock</th><th>Description</th><th>Epoch</th></tr>
<tr><td><code>system_clock</code></td><td>Represents the UTC wall clock time from the system-wide real-time clock.</td><td>1970-01-01 00:00:00</td></tr>
<tr><td><code>steady_clock</code></td><td>Guarantees its <code>time_point</code> never decreases (not guaranteed for <code>system_clock</code>, which can be adjusted). Not required to relate to wall clock time at all.</td><td>Unspecified</td></tr>
<tr><td><code>high_resolution_clock</code></td><td>Has the shortest possible tick period; may be a synonym for <code>steady_clock</code> or <code>system_clock</code>.</td><td>Unspecified</td></tr>
<tr><td><code>utc_clock</code></td><td>Represents Coordinated Universal Time (UTC) wall clock time.</td><td>1970-01-01 00:00:00</td></tr>
<tr><td><code>tai_clock</code></td><td>Represents International Atomic Time (TAI), from a weighted average of several atomic clocks.</td><td>1958-01-01 00:00:00</td></tr>
<tr><td><code>gps_clock</code></td><td>Represents GPS time (the atomic clocks of GPS satellites).</td><td>1980-01-06 00:00:00</td></tr>
<tr><td><code>file_clock</code></td><td>Represents file time; an alias for <code>std::filesystem::file_time_type</code>.</td><td>Unspecified (typically 1970-01-01 on Unix, 1601-01-01 on Windows)</td></tr>
</table>
<p>The <code>utc_clock</code> is the only clock tracking leap seconds &mdash; seconds
occasionally added to or subtracted from UTC to correct the mismatch between UTC and true solar
time. Every clock has a static <code>now()</code> returning the current time as a
<code>time_point</code>, and <code>is_steady()</code> telling whether the clock never goes
backwards. <code>system_clock</code> additionally offers <code>to_time_t()</code> and
<code>from_time_t()</code> for the C-style <code>time_t</code> representation (defined in
<code>&lt;ctime&gt;</code>).</p>
""", [
    ('Note', """<p>Use of <code>high_resolution_clock</code> is discouraged: its implementation
is inconsistent between compilers (it can go backwards on some). Use
<code>system_clock</code> for wall clock time and <code>steady_clock</code> to measure
durations.</p>"""),
]),

    (4, "Printing Current Time", """
<p>The example prints the current UTC time in a human-readable format. It first sets the global
locale to the user&rsquo;s locale (see Chapter 21) so output follows the user&rsquo;s
preferences; the <code>L</code> format specifier formats the date and time accordingly, and
<code>%c</code> selects the locale&rsquo;s date-and-time representation. Many more format
specifiers exist &mdash; consult a Standard Library reference.</p>
""", []),

    (4, "Execution Timing", """
<p>To time a piece of code, use a clock guaranteed not to go backwards: <code>steady_clock</code>.
<code>start</code> and <code>end</code> are <code>steady_clock::time_point</code>s and
<code>diff</code> is a duration. The loop runs some arithmetic (with <code>sqrt()</code>,
<code>abs()</code>, <code>sin()</code>, <code>cos()</code>) so it doesn&rsquo;t finish too fast;
<em>use the computed result afterwards</em>, or the compiler may optimize the loop away. The
difference prints as fractional milliseconds (<code>duration&lt;double, milli&gt;</code>), as
truncated milliseconds via <code>duration_cast&lt;milliseconds&gt;</code>, and as nanoseconds per
iteration.</p>
<ul class="chapter-bullets">
  <li><strong>Gating error.</strong> On most operating systems timers update infrequently (every
  10&ndash;15 ms): any event shorter than one tick appears to take zero time. On a 15 ms timer, a
  44 ms loop appears to take 30 ms. Make the timed computation span a fairly large number of
  basic timer tick units so these errors are minimized &mdash; increase the iteration count when
  results come out suspiciously small.</li>
</ul>
""", []),

    (3, "Time Point", """
<p>A point in time is represented by the <code>time_point</code> class, stored as a duration
relative to an epoch (the beginning of time for the associated clock). Unix/Linux measures
seconds from January 1, 1970; Windows measures 100-nanosecond units from January 1, 1601; other
systems differ. <code>time_since_epoch()</code> returns the duration between the clock&rsquo;s
epoch and the stored point. Supported arithmetic (tp is a time_point, d a duration; e.g.
<code>tp + tp</code> is <em>not</em> supported):</p>
<table class="booktable">
<tr><th>Operation</th><th>Result</th></tr>
<tr><td><code>tp + d</code>, <code>d + tp</code></td><td>tp</td></tr>
<tr><td><code>tp - d</code></td><td>tp</td></tr>
<tr><td><code>tp - tp</code></td><td>d</td></tr>
<tr><td><code>tp += d</code>, <code>tp -= d</code></td><td>modified tp</td></tr>
</table>
<p>Comparison operators <code>==</code> and <code>&lt;=&gt;</code> compare two time points;
static <code>min()</code>/<code>max()</code> return the smallest/largest representable points.
Three constructors: default (epoch &mdash; <code>duration::zero()</code>), one taking a duration
(epoch + d), and a converting constructor from another <code>time_point</code> (initialized with
<code>t.time_since_epoch()</code>). Each <code>time_point</code> names its clock as template
parameter (<code>time_point&lt;steady_clock&gt;</code>), or you use the clock&rsquo;s own alias
(<code>steady_clock::time_point</code>). Conversions work like duration conversions: implicit
when lossless, otherwise explicit via <code>time_point_cast()</code>. The library also supports
<code>floor()</code>, <code>ceil()</code>, and <code>round()</code> for time points.</p>
""", []),

    (3, "Date", """
<p>The Standard Library supports working with calendar dates. At the moment only the Gregorian
calendar is supported, but you can implement your own calendars (Coptic, Julian, &hellip;) that
interoperate with the rest of <code>&lt;chrono&gt;</code>. The text covers the most important
classes and functions &mdash; consult Appendix B for a complete overview.</p>
""", []),

    (4, "Creating Dates", """
<p>The calendrical classes below (all in <code>std::chrono</code>) create dates. Every class has
an <code>ok()</code> member returning whether the value is in a valid range. Two extra standard
literals in <code>std::literals::chrono_literals</code> create years (<code>y</code>) and days
(<code>d</code>); complete dates are built with <code>operator/</code> in three orders: Y/M/D,
M/D/Y, D/M/Y.</p>
<table class="booktable">
<tr><th>Class</th><th>Description</th></tr>
<tr><td><code>year</code></td><td>A year in [-32767, 32767]; <code>is_leap()</code>, <code>min()</code>/<code>max()</code>.</td></tr>
<tr><td><code>month</code></td><td>A month in [1, 12]; 12 named constants, e.g. <code>std::chrono::June</code>.</td></tr>
<tr><td><code>day</code></td><td>A day in [1, 31].</td></tr>
<tr><td><code>weekday</code></td><td>A day of the week in [0, 6] (0 = Sunday); named constants, e.g. <code>Sunday</code>.</td></tr>
<tr><td><code>weekday_indexed</code></td><td>The nth weekday of a month, e.g. <code>Monday[2]</code>.</td></tr>
<tr><td><code>weekday_last</code></td><td>The last weekday of some month.</td></tr>
<tr><td><code>month_day</code></td><td>A specific month and day.</td></tr>
<tr><td><code>month_day_last</code></td><td>The last day of a specific month.</td></tr>
<tr><td><code>month_weekday</code></td><td>The nth weekday of a specific month.</td></tr>
<tr><td><code>month_weekday_last</code></td><td>The last weekday of a specific month.</td></tr>
<tr><td><code>year_month</code></td><td>A specific year and month.</td></tr>
<tr><td><code>year_month_day</code></td><td>A specific year, month, and day.</td></tr>
<tr><td><code>year_month_day_last</code></td><td>The last day of a specific year and month.</td></tr>
<tr><td><code>year_month_weekday</code></td><td>The nth weekday of a specific year and month.</td></tr>
<tr><td><code>year_month_weekday_last</code></td><td>The last weekday of a specific year and month.</td></tr>
</table>
<p><code>sys_time</code> is an alias for a <code>time_point</code> of <code>system_clock</code>
with a given duration; <code>sys_seconds</code> and <code>sys_days</code> fix the precision to
seconds/days. A <code>sys_days</code> is a <em>serial-based</em> type (a single number: days
since epoch) &mdash; more performant for date arithmetic &mdash; while
<code>year_month_day</code> is <em>field-based</em> (separate year/month/day fields).
Analogous <code>local_time</code>/<code>local_seconds</code>/<code>local_days</code> aliases
work with local time (see Time Zone). <code>floor&lt;days&gt;()</code> truncates a time_point to
day precision (e.g. to get today); <code>sys_days</code> converts a
<code>year_month_day</code> to a time_point and vice versa; and a complete date with time is
built up like <code>sys_days { 2020y / June / 22d } + 9h + 35min + 10s</code>.</p>
""", []),

    (4, "Printing Dates", """
<p>Dates write to streams with the familiar insertion operator; the <code>L</code> format
specifier formats output according to the current global locale. Output can be unexpected: a
<code>year_month_weekday_last</code> like the last Monday of June 2020 prints as
<code>2020/Jun/Mon[last]</code> &mdash; convert it to a <code>year_month_day</code> first to get
the exact date <code>2020-06-29</code>. Invalid dates get an error appended when printed (e.g.
<code>is not a valid date</code>). With <code>L</code>, day and month names localize correctly:
after <code>locale::global(locale { "nl-NL" })</code>, <code>println("Monday in Dutch is
{:L%A}", Monday)</code> prints <code>maandag</code> (<code>%A</code> selects the full name).
Consult a Standard Library reference for all date format specifiers.</p>
""", []),

    (4, "Arithmetic with Dates", """
<p>Date arithmetic works on the calendrical types: adding <code>days { 5 }</code> and
<code>years { 1 }</code> to a complete time works as expected &mdash; but be careful. Adding
<code>years { 1 }</code> to the <em>serial</em> type <code>sys_days</code>/<code>time_point</code>
updates the year but also <em>changes the clock time</em>
(<code>09:35:10</code> becomes <code>15:24:22</code>): a serial time_point plus
<code>years { 1 }</code> does not add 86,400&times;365 seconds but the standard-mandated
<em>average</em> year 86,400&times;((365&times;400)+97)/400 = 31,556,952 seconds (leap years
accounted for). To add exactly one calendar year, use a field-based type instead: split the
time_point into <code>sys_days</code> plus remaining <code>seconds</code>, convert to
<code>year_month_day</code>, add the <code>years { 1 }</code> there, convert back &mdash; the
result keeps <code>09:35:10</code>.</p>
""", []),

    (3, "Time Zone", """
<p>The Standard Library contains a copy of the IANA (Internet Assigned Numbers Authority) time
zone database. <code>std::chrono::get_tzdb()</code> returns a reference-to-const to a single
instance of <code>std::chrono::tzdb</code>; its public <code>zones</code> vector exposes every
known <code>time_zone</code> (with <code>name()</code>, and <code>to_sys()</code> /
<code>to_local()</code> to convert between local and system time). Because of daylight saving
time, converting local to system time can be ambiguous or nonexistent &mdash; those conversions
throw <code>ambiguous_local_time</code> or <code>nonexistent_local_time</code>.
<code>locate_zone()</code> retrieves a zone by name (throwing <code>runtime_error</code> when
missing); <code>current_zone()</code> returns the current zone. A <code>zoned_time</code>
represents a time_point in a specific time zone: the example builds a Brussels local time and
converts it to New York by constructing
<code>zoned_time&lt;hours&gt; { "America/New_York", brusselsTime }</code>.</p>
""", []),

    (3, "Summary", """
<p>This chapter discussed the <code>ratio</code> class template for compile-time rational numbers
and showed how to work with durations, clocks, time points, dates, and time zones from the chrono
library. The next chapter focuses on the Standard Library&rsquo;s random number generation
facilities.</p>
""", []),

    (3, "Exercises", """
<p>By solving the following exercises you can practice the material discussed in this chapter.
Solutions are available with the code download on the book&rsquo;s website
(www.wiley.com/go/proc++6e); if you are stuck, first reread parts of this chapter.</p>
<ul class="chapter-bullets">
  <li><strong>Exercise 22-1.</strong> Create <code>d1</code>, a duration with precision of
  seconds, initialized to 42 seconds, and <code>d2</code>, a duration with precision of minutes,
  initialized to 1.5 minutes. Compute their sum and print it once in seconds, once in
  minutes.</li>
  <li><strong>Exercise 22-2.</strong> Ask the user for a date as <code>yyyy-mm-dd</code> (e.g.
  2020-06-22). Use a regular expression (Chapter 21) to extract year, month, and day, then
  validate the date with <code>year_month_day</code>.</li>
  <li><strong>Exercise 22-3.</strong> Write a <code>getNumberOfDaysBetweenDates()</code>
  function calculating the number of days between two given dates; test it in
  <code>main()</code>.</li>
  <li><strong>Exercise 22-4.</strong> Write a program that prints the day of the week of
  June 22, 2020.</li>
  <li><strong>Exercise 22-5.</strong> Construct a UTC time; convert it to Tokyo local time
  (<code>Asia/Tokyo</code>), then to New York (<code>America/New_York</code>), then to GMT
  (<code>GMT</code>). Verify the original UTC and final GMT times are equal.</li>
  <li><strong>Exercise 22-6.</strong> Write a <code>getDurationSinceMidnight()</code> function
  returning the duration in seconds between midnight and the current local time. Print the
  seconds since midnight, then use <code>hh_mm_ss</code> to print the result as hours, minutes,
  and seconds.</li>
</ul>
""", []),
]

FIGURES = {}

SUMMARY = (
    "The chrono library in <chrono>: compile-time rational numbers (ratio<n,d>, normalization, "
    "ratio_add/subtract/multiply/divide, ratio comparison templates, SI aliases); durations "
    "(ticks + tick period, count/zero/min/max, automatic unit conversion, duration_cast for "
    "truncating explicit conversions, predefined nanoseconds..months types, the remainder "
    "compile-error rule, h/min/s/ms/us/ns literals, hh_mm_ss); clocks (system_clock, "
    "steady_clock, high_resolution_clock, utc/tai/gps/file clocks with epochs, now(), "
    "to_time_t/from_time_t, timing with steady_clock and gating error); time points "
    "(time_since_epoch, arithmetic with durations, time_point conversions and time_point_cast, "
    "floor/ceil/round); dates (Gregorian calendrical classes, y/d literals and operator/ date "
    "syntax, sys_time/sys_days serial vs year_month_day field types, localized printing with "
    "the L specifier, calendar-safe date arithmetic vs the average-year gotcha); and time zones "
    "(the IANA tzdb, locate_zone/current_zone, to_local/to_sys, zoned_time)."
)

EXERCISES = [
    "22-1: Add 42s and 1.5min durations; print the sum in seconds and minutes.",
    "22-2: Regex-parse yyyy-mm-dd and validate with year_month_day.",
    "22-3: getNumberOfDaysBetweenDates() for two dates.",
    "22-4: Print the weekday of June 22, 2020.",
    "22-5: UTC -> Tokyo -> New York -> GMT; verify equality.",
    "22-6: Seconds since midnight, formatted with hh_mm_ss.",
]
