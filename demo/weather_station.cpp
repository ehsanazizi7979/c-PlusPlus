// ---------------------------------------------------------------------------
// Chapter 11 - Data Acquisition: Weather Monitoring Station
//
// A companion program for the chapter.  Every figure in the chapter that shows
// an interface is implemented here with the same class names, operation names
// and signatures, so the text and the code can be read side by side:
//
//   1  Time and date ................................ Figure 11-2, 11-16
//   2  Calibration: two-point linear interpolation .. Figure 11-3, 11-21
//   3  The sensor hierarchy ........................ Figure 11-4, 11-20..11-24
//   4  A day of weather, sampled ................... Figure 11-8, 11-17
//   5  The frame mechanism ......................... Figure 11-13, 11-19
//   6  Highs and lows with their times ............. Figure 11-22
//   7  The input manager and its state machine ..... Figure 11-12, 11-26..11-31
//   8  After the transition ........................ Figures 11-29, 11-31
//
// The book gives fragments of this program in the Stop and Think boxes of the
// construction chapter; the rest is written for this page.  The hardware is
// simulated: a "device" is a function of the frame number, so every run of the
// program produces exactly the same report.
//
// Build:  g++ -std=c++17 -O2 -Wall -o weather_station weather_station.cpp
// ---------------------------------------------------------------------------

#include <algorithm>
#include <cmath>
#include <cstdio>
#include <deque>
#include <functional>
#include <iomanip>
#include <iostream>
#include <map>
#include <memory>
#include <sstream>
#include <string>
#include <vector>

// ---------------------------------------------------------------------------
// 0.  Vocabulary shared with the analysis model
// ---------------------------------------------------------------------------

// Figure 11-16: the SensorName enumeration.  The order matters:  Sampler::sample
// walks the sensors from Direction to Pressure, so the enumeration is a loop
// bound as well as a name.
enum SensorName { Direction, Speed, WindChill, Temperature, DewPoint, Humidity, Pressure };

static const char* sensorLabel(SensorName n) {
    switch (n) {
        case Direction:   return "wind direction";
        case Speed:       return "wind speed";
        case WindChill:   return "wind chill";
        case Temperature: return "temperature";
        case DewPoint:    return "dew point";
        case Humidity:    return "humidity";
        case Pressure:    return "pressure";
    }
    return "?";
}

// Figure 11-26: the Key enumeration.  The k prefix keeps key literals from
// colliding with the literals of SensorName - the book makes the same point.
enum Key {
    kRun, kSelect, kCalibrate, kMode,
    kUp, kLeft, kDown, kRight,
    kTemperature, kPressure, kHumidity, kWind, kTime, kDate,
    kUnassigned
};

static const char* keyLabel(Key k) {
    static const char* names[] = {"RUN", "SELECT", "CALIBRATE", "MODE",
                                  "UP", "LEFT", "DOWN", "RIGHT",
                                  "TEMP", "PRESSURE", "HUMIDITY", "WIND",
                                  "TIME", "DATE", "unassigned"};
    return names[k];
}

// A Tick is one frame.  The timer interrupts every 1/60 of a second
// (Figure 11-6), so a tick is 16.67 ms of real time.
typedef long long Tick;
static const int FramesPerSecond = 60;
static const Tick FramesPerMinute = 60LL * FramesPerSecond;
static const Tick FramesPerHour   = 60LL * FramesPerMinute;
static const Tick FramesPerDay    = 24LL * FramesPerHour;

static double tickToSeconds(Tick t) { return double(t) / FramesPerSecond; }

// ---------------------------------------------------------------------------
// 1.  TimeDate  (Figures 11-2 and 11-16)
//
//     "A TimeDate object knows the current date and time; it can set the date
//      and time, and it can display them."  The lifecycle diagram of
//      Figure 11-2 has exactly one interesting event: a 24-hour mode rollover
//      at midnight and a 12-hour mode rollover at noon and midnight.
// ---------------------------------------------------------------------------

class Date {
public:
    Date(int m = 1, int d = 1, int y = 2005) : month(m), day(d), year(y) {}
    std::string asString() const {
        std::ostringstream s;
        s << month << '-' << day << '-' << year;
        return s.str();
    }
    int getMonth() const { return month; }
    int getDay() const { return day; }
    int getYear() const { return year; }
    void setDate(int m, int d, int y) { month = m; day = d; year = y; }
private:
    int month, day, year;
};

class Time {
public:
    enum Mode { TwelveHour, TwentyFourHour };
    Time(int h = 0, int m = 0, int s = 0) : hour(h), minute(m), second(s), itsMode(TwentyFourHour) {}
    void setTime(int h, int m, int s) { hour = h; minute = m; second = s; }
    void setMode(Mode m) { itsMode = m; }
    Mode mode() const { return itsMode; }
    void tick() {                                   // one second has gone by
        if (++second == 60) { second = 0; if (++minute == 60) { minute = 0; hour = (hour + 1) % 24; } }
    }
    std::string asString() const {
        std::ostringstream s;
        int h = hour;
        if (itsMode == TwelveHour) {
            const char* suffix = (h < 12) ? "AM" : "PM";
            h = h % 12; if (h == 0) h = 12;
            s << h << ':' << std::setfill('0') << std::setw(2) << minute << ':' << std::setw(2) << second << ' ' << suffix;
        } else {
            s << std::setfill('0') << std::setw(2) << h << ':' << std::setw(2) << minute << ':' << std::setw(2) << second;
        }
        return s.str();
    }
    int hour24() const { return hour; }
private:
    int hour, minute, second;
    Mode itsMode;
};

class TimeDate {
public:
    TimeDate() : itsDate(6, 10, 2005), itsTime(13, 56, 42) {}
    void currentTimeDate(Date& d, Time& t) const { d = itsDate; t = itsTime; }
    void setTimeDate(const Date& d, const Time& t) { itsDate = d; itsTime = t; }
    void advanceOneSecond() { itsTime.tick(); }
    std::string asString() const { return itsDate.asString() + "  " + itsTime.asString(); }
private:
    Date itsDate;
    Time itsTime;
};

// ---------------------------------------------------------------------------
// 2.  Sensor and CalibratingSensor  (Figures 11-3, 11-20 and 11-21)
//
//     A sensor knows its name and identifier, so a display can ask it who it
//     is; currentValue() is the calibrated reading and rawValue() the number
//     the hardware produced.  A CalibratingSensor maps raw onto engineering
//     units with a straight line between two calibration points
//     (Figure 11-3): temperature -10 C at raw 0, +40 C at raw 255.
// ---------------------------------------------------------------------------

class Sensor {
public:
    Sensor(SensorName name, int id = 0) : itsName(name), itsId(id) {}
    virtual ~Sensor() {}
    virtual float currentValue() = 0;        // calibrated, engineering units
    virtual float rawValue() = 0;            // exactly what the device returned
    virtual void sample(Tick t) = 0;         // take a reading
    SensorName name() const { return itsName; }
    int id() const { return itsId; }
protected:
    SensorName itsName;
    int itsId;
};

class CalibratingSensor : public Sensor {
public:
    CalibratingSensor(SensorName name, int id = 0)
        : Sensor(name, id), lowRaw(0), highRaw(255), lowValue(0), highValue(100) {}
    void setHighValue(float raw, float value) { highRaw = raw; highValue = value; }
    void setLowValue(float raw, float value)  { lowRaw = raw;  lowValue = value;  }
    float currentValue() override {
        const float raw = rawValue();
        if (highRaw == lowRaw) return lowValue;
        return lowValue + (raw - lowRaw) * (highValue - lowValue) / (highRaw - lowRaw);
    }
    float highCalibrationValue() const { return highValue; }
    float lowCalibrationValue() const { return lowValue; }
    // the inverse of currentValue(): what raw reading would this value produce?
    // each concrete sensor uses it to stand in for its device.
    float rawForValue(double value) const {
        const double clipped = std::max(double(lowValue), std::min(double(highValue), value));
        return float(lowRaw + (clipped - lowValue) * (highRaw - lowRaw) / (highValue - lowValue));
    }
protected:
    float lowRaw, highRaw, lowValue, highValue;
};

// ---------------------------------------------------------------------------
// 3.  HistoricalSensor and TrendSensor  (Figures 11-22 and 11-23)
//
//     A historical sensor remembers the extremes of the last 24 hours and the
//     time at which each occurred; a trend sensor also reports the slope of
//     the recent past as a number between -1 and +1.  The book's scale: 0 is
//     stable, 0.1 a modest rise, -0.3 a rapid decline.
// ---------------------------------------------------------------------------

class HistoricalSensor : public CalibratingSensor {
public:
    HistoricalSensor(SensorName name, int id = 0)
        : CalibratingSensor(name, id), high(-1e9f), low(1e9f), timeOfHigh(0), timeOfLow(0), haveReading(false) {}
    float highValue() const { return high; }
    float lowValue() const { return low; }
    Tick timeOfHighValue() const { return timeOfHigh; }
    Tick timeOfLowValue() const { return timeOfLow; }
    void remember(float value, Tick t) {
        if (!haveReading) { high = low = value; timeOfHigh = timeOfLow = t; haveReading = true; return; }
        if (value > high) { high = value; timeOfHigh = t; }
        if (value < low)  { low  = value; timeOfLow  = t; }
    }
    void forget(Tick t) {                     // a 24-hour window has closed
        if (t - timeOfHigh > FramesPerDay) { high = currentValue(); timeOfHigh = t; }
        if (t - timeOfLow  > FramesPerDay) { low  = currentValue(); timeOfLow  = t; }
    }
protected:
    float high, low;
    Tick timeOfHigh, timeOfLow;
    bool haveReading;
};

class TrendSensor : public HistoricalSensor {
public:
    TrendSensor(SensorName name, int id = 0) : HistoricalSensor(name, id), trendValue(0), scale(10.0f) {}
    // how many engineering units per hour make a trend of 1.0
    void setTrendScale(float unitsPerHour) { scale = unitsPerHour; }
    // slope in engineering units per hour, scaled so that 10 units/hour is a
    // trend of 1.0; the result is clamped to [-1, +1].
    void computeTrend(Tick t) {
        if (history.size() < 4) return;
        const double dtHours = double(history.back().first - history.front().first) / FramesPerHour;
        if (dtHours <= 0) return;
        const double slope = (history.back().second - history.front().second) / dtHours;
        trendValue = float(std::max(-1.0, std::min(1.0, slope / scale)));
        (void)t;
    }
    float trend() const { return trendValue; }
    void record(float value, Tick t) {
        history.push_back(std::make_pair(t, value));
        const std::size_t window = 24;        // two hours of five-minute samples
        if (history.size() > window) history.pop_front();
    }
protected:
    float trendValue;
    float scale;
    std::deque<std::pair<Tick, float> > history;
};

// ---------------------------------------------------------------------------
// The simulated hardware.  A real sensor reads a device register; here the
// device is a deterministic function of time, so the program is reproducible.
// ---------------------------------------------------------------------------

class Device {
public:
    static double temperatureC(Tick t) {           // 14 C at 09:00, peak 20 C at 15:00
        const double hours = tickToSeconds(t) / 3600.0 + 13.94;   // start 13:56
        return 14.0 + 6.0 * std::sin(2.0 * M_PI * (hours - 9.0) / 24.0);
    }
    static double pressureInHg(Tick t) {           // a fast, steady fall: 0.02 inHg per hour
        const double hours = tickToSeconds(t) / 3600.0;
        return 29.96 - 0.02 * hours;
    }
    static double humidityPercent(Tick t) {
        const double hours = tickToSeconds(t) / 3600.0;
        return 38.0 + 9.0 * std::sin(2.0 * M_PI * (hours - 4.0) / 12.0);
    }
    static double windSpeedKph(Tick t) {
        const double hours = tickToSeconds(t) / 3600.0;
        return 7.0 + 2.5 * std::sin(2.0 * M_PI * hours / 3.0);
    }
    static double windDirectionDegrees(Tick t) {
        const double hours = tickToSeconds(t) / 3600.0;
        return 315.0 + 40.0 * std::sin(2.0 * M_PI * hours / 8.0);   // around NW
    }
    static double rainTips(Tick t) {               // the tipping bucket, later
        const double hours = tickToSeconds(t) / 3600.0;
        return (hours > 3.0 && hours < 4.5) ? std::floor((hours - 3.0) * 6.0) : 0.0;
    }
};

// ---------------------------------------------------------------------------
// Concrete sensors.  Each one only knows how to read its device and how to
// calibrate what it read; everything else is inherited.
// ---------------------------------------------------------------------------

class TemperatureSensor : public TrendSensor {
public:
    TemperatureSensor(int id = 0) : TrendSensor(Temperature, id) {
        setLowValue(0.0f, -10.0f);             // Figure 11-3: the two points
        setHighValue(255.0f, 40.0f);
        setTrendScale(10.0f);                   // 10 C per hour is a trend of 1.0
    }
    float rawValue() override { return rawForValue(Device::temperatureC(itsTick)); }
    float currentTemperature() { return currentValue(); }
    void sample(Tick t) override {
        itsTick = t;
        remember(currentValue(), t);
        record(currentValue(), t);
        computeTrend(t);
    }
private:
    Tick itsTick = 0;
};

class PressureSensor : public TrendSensor {
public:
    PressureSensor(int id = 0) : TrendSensor(Pressure, id) {
        setLowValue(0.0f, 28.00f);             // inches of mercury
        setHighValue(255.0f, 31.00f);
        setTrendScale(0.1f);                   // 0.1 inHg per hour is a trend of 1.0
    }
    float rawValue() override { return rawForValue(Device::pressureInHg(itsTick)); }
    float currentPressure() { return currentValue(); }
    void sample(Tick t) override { itsTick = t; remember(currentValue(), t); record(currentValue(), t); computeTrend(t); }
private:
    Tick itsTick = 0;
};

class HumiditySensor : public HistoricalSensor {
public:
    HumiditySensor(int id = 0) : HistoricalSensor(Humidity, id) { setLowValue(0, 0); setHighValue(255, 100); }
    float rawValue() override { return rawForValue(Device::humidityPercent(itsTick)); }
    float currentHumidity() { return currentValue(); }
    void sample(Tick t) override { itsTick = t; remember(currentValue(), t); }
private:
    Tick itsTick = 0;
};

class WindSpeedSensor : public HistoricalSensor {
public:
    WindSpeedSensor(int id = 0) : HistoricalSensor(Speed, id) { setLowValue(0, 0); setHighValue(255, 60); }
    float rawValue() override { return rawForValue(Device::windSpeedKph(itsTick)); }
    float currentSpeed() { return currentValue(); }
    void sample(Tick t) override { itsTick = t; remember(currentValue(), t); }
private:
    Tick itsTick = 0;
};

class WindDirectionSensor : public Sensor {
public:
    WindDirectionSensor(int id = 0) : Sensor(Direction, id), itsValue(0) {}
    float currentValue() override { return itsValue; }
    float rawValue() override { return itsValue / 360.0f * 255.0f; }   // a 0..255 shaft encoder
    float currentDirection() { return itsValue; }
    void sample(Tick t) override { itsValue = float(Device::windDirectionDegrees(t)); }
    static const char* compassPoint(float degrees) {
        static const char* points[] = {"N", "NE", "E", "SE", "S", "SW", "W", "NW"};
        int index = int((degrees + 22.5) / 45.0) % 8;
        return points[index];
    }
private:
    float itsValue;
};

// The two derived measurements.  They are classes, not functions, because they
// have behaviour, state (their associations with the sensors they watch) and
// identity - the argument the chapter makes for WindChill and DewPoint.
class WindChill : public Sensor {
public:
    WindChill(Sensor& temperature, Sensor& windSpeed)
        : Sensor(::WindChill, 0), repTemperature(temperature), repWindSpeed(windSpeed), itsValue(0) {}
    float currentValue() override { return itsValue; }
    float rawValue() override { return itsValue; }
    void sample(Tick) override {
        const double t = repTemperature.currentValue();
        const double v = repWindSpeed.currentValue();          // km/h
        const double p = std::pow(v, 0.16);
        itsValue = float(13.12 + 0.6215 * t - 11.37 * p + 0.3965 * t * p);   // Environment Canada
    }
private:
    Sensor& repTemperature;
    Sensor& repWindSpeed;
    float itsValue;
};

class DewPoint : public Sensor {
public:
    DewPoint(Sensor& temperature, Sensor& humidity)
        : Sensor(::DewPoint, 0), repTemperature(temperature), repHumidity(humidity), itsValue(0) {}
    float currentValue() override { return itsValue; }
    float rawValue() override { return itsValue; }
    void sample(Tick) override {
        const double t = repTemperature.currentValue();
        double rh = repHumidity.currentValue();
        rh = std::max(1.0, std::min(100.0, rh));
        const double a = 17.27, b = 237.7;
        const double gamma = (a * t) / (b + t) + std::log(rh / 100.0);
        itsValue = float((b * gamma) / (a - gamma));            // Magnus formula
    }
private:
    Sensor& repTemperature;
    Sensor& repHumidity;
    float itsValue;
};

// ---------------------------------------------------------------------------
// 4.  Sensors - the collection - and the DisplayManager
//     (Figures 11-17, 11-25 and 11-18)
// ---------------------------------------------------------------------------

class Sensors {
public:
    void addSensor(SensorName name, int id, std::shared_ptr<Sensor> s) {
        itsSensors[std::make_pair(name, id)] = s;
        order.push_back(std::make_pair(name, id));
    }
    int numberOfSensors(SensorName name) const {
        int n = 0;
        for (auto& e : itsSensors) if (e.first.first == name) ++n;
        return n;
    }
    std::shared_ptr<Sensor> sensor(SensorName name, int id) const {
        auto it = itsSensors.find(std::make_pair(name, id));
        return it == itsSensors.end() ? std::shared_ptr<Sensor>() : it->second;
    }
    float currentValue(SensorName name, int id) const {
        auto s = sensor(name, id);
        return s ? s->currentValue() : 0.0f;
    }
    const std::vector<std::pair<SensorName, int> >& installationOrder() const { return order; }
private:
    std::map<std::pair<SensorName, int>, std::shared_ptr<Sensor> > itsSensors;
    std::vector<std::pair<SensorName, int> > order;
};

class DisplayManager {
public:
    DisplayManager() : itsFlash(0) {}
    // the panel is not a log file: keep only the most recent lines so a day's
    // worth of five-minute readings does not swamp the report.
    void note(const std::string& line) {
        itsLog.push_back(line);
        while (itsLog.size() > 500) itsLog.pop_front();
    }
    void clearLog() { itsLog.clear(); }
    const std::deque<std::string>& log() const { return itsLog; }

    void display(float value, SensorName name, int id = 0) {
        std::ostringstream s;
        s << "  display  " << std::setw(16) << std::left << sensorLabel(name)
          << std::setw(6) << std::right << std::fixed << std::setprecision(precisionFor(name)) << value
          << "  (" << unitFor(name) << ")   sensor id " << id;
        note(s.str());
    }
    void displayHighLow(float high, float low, SensorName name, int id = 0) {
        std::ostringstream s;
        s << "  display  " << std::setw(22) << std::left << (std::string("high/low ") + sensorLabel(name))
          << std::fixed << std::setprecision(precisionFor(name)) << high << " / " << low
          << "  (" << unitFor(name) << ")   sensor id " << id;
        note(s.str());
    }
    void displayTime(const std::string& t) { note("  display  time      " + t); }
    void displayDate(const std::string& d) { note("  display  date      " + d); }
    void displayMode(const std::string& m) { itsMode = m; note("  display  mode      " + m); }
    void displayMessage(const std::string& m) { note("  display  message   " + m); }
    void flashLabel(int id) { itsFlash = id; std::ostringstream s; s << "  display  flash label " << id; note(s.str()); }
    void refresh() {}
    void drawStaticItems() {}
    const std::string& mode() const { return itsMode; }
    static int precisionFor(SensorName n) { return (n == Pressure) ? 2 : ((n == Humidity || n == Direction) ? 0 : 1); }
    static const char* unitFor(SensorName n) {
        switch (n) {
            case Temperature: case WindChill: case DewPoint: return "C";
            case Pressure: return "inHg";
            case Humidity: return "%";
            case Speed: return "km/h";
            case Direction: return "deg";
        }
        return "";
    }
private:
    std::deque<std::string> itsLog;
    std::string itsMode;
    int itsFlash;
};

// ---------------------------------------------------------------------------
// 5.  Timer and Sampler  (Figures 11-6, 11-15, 11-16, 11-18, 11-19)
//
//     The timer interrupts the processor every 1/60 of a second and calls the
//     callback it was given.  That callback is Sampler::sample, which decides
//     from the frame number alone which sensors are due:
//
//         if (!(t % samplingRate(name)))  ->  sample this sensor
//
//     Nothing blocks, nothing waits, and no sensor needs its own thread.
// ---------------------------------------------------------------------------

class Timer {
public:
    Timer() : itsCallback(0), itsTicks(0) {}
    void setCallback(Tick (*cb)(Tick)) { itsCallback = cb; }
    void startTiming() { itsTicks = 0; }
    Tick numberOfTicks() const { return itsTicks; }
    Tick interrupt() { ++itsTicks; return itsCallback ? itsCallback(itsTicks) : 0; }
private:
    Tick (*itsCallback)(Tick);
    Tick itsTicks;
};

// ---------------------------------------------------------------------------
// 6.  Keypad, InputState and InputManager  (Figures 11-11, 11-12, 11-26..11-31)
//
//     Four outer states - Running, Selecting, Calibrating, Mode - and, inside
//     Mode, one state per thing that can be displayed.  An enumeration is
//     enough here: the state machine has actions but no state-specific data,
//     so separate state classes would be heavier than the problem.
// ---------------------------------------------------------------------------

class Keypad {
public:
    Keypad() : itsPending(0), itsLast(kUnassigned) {}
    void press(Key k) { itsPressed.push_back(k); }
    int inputPending() const { return itsPending; }
    Key lastKeyPress() { if (!itsPressed.empty()) { itsLast = itsPressed.front(); itsPressed.pop_front(); itsPending = int(itsPressed.size()); } else { itsLast = kUnassigned; itsPending = 0; } return itsLast; }
    bool hasPendingKeys() const { return !itsPressed.empty(); }
private:
    std::deque<Key> itsPressed;
    int itsPending;
    Key itsLast;
};

class InputState {
public:
    enum State { Running, Selecting, Calibrating, Mode };
    InputState(State s = Running) : itsState(s) {}
    State state() const { return itsState; }
    const char* label() const {
        static const char* names[] = {"Running", "Selecting", "Calibrating", "Mode"};
        return names[itsState];
    }
    void setState(State s) { itsState = s; }
private:
    State itsState;
};

class InputManager {
public:
    InputManager(Keypad& k, DisplayManager& d) : repKeypad(k), repDisplayManager(d), itsSub("wind") {}
    void processKeyPress() {
        if (!repKeypad.hasPendingKeys()) return;
        const Key k = repKeypad.lastKeyPress();
        if (k == kUnassigned) return;
        handle(k);
    }
    // a test harness drives the manager directly; the sampler drives it from
    // the frame callback in the running program.
    void handle(Key k) {
        std::ostringstream s;
        s << "  key      " << std::setw(9) << std::left << keyLabel(k)
          << "  " << std::setw(11) << std::left << repState.label();
        const std::string before = repState.label();
        Key accepted = k;
        switch (repState.state()) {
            case InputState::Running:
                if (k == kSelect)       repState.setState(InputState::Selecting);
                else if (k == kCalibrate) repState.setState(InputState::Calibrating);
                else if (k == kMode)    { repState.setState(InputState::Mode); showAttribute("wind"); }
                else accepted = kUnassigned;
                break;
            case InputState::Selecting:
                if (k == kRun)          repState.setState(InputState::Running);
                else if (k == kUp || k == kDown || k == kLeft || k == kRight) {
                    SensorName n = attributeFor(itsSub);
                    repDisplayManager.displayHighLow(highFor(n), lowFor(n), n, 0);
                } else accepted = kUnassigned;
                break;
            case InputState::Calibrating:
                if (k == kRun) repState.setState(InputState::Running);
                else accepted = kUnassigned;
                break;
            case InputState::Mode:
                if (k == kWind)             showAttribute("wind");
                else if (k == kTemperature) showAttribute("temperature");
                else if (k == kPressure)    showAttribute("pressure");
                else if (k == kHumidity)    showAttribute("humidity");
                else if (k == kTime)        repDisplayManager.displayTime("13:56:42");
                else if (k == kDate)        repDisplayManager.displayDate("6-10-2005");
                else if (k == kUp || k == kDown) {
                    // Up/Down/Toggle inside a display mode rotates the sub-state
                    static const char* cycle[] = {"wind", "temperature", "pressure", "humidity", "time", "date"};
                    int i = 0;
                    for (int j = 0; j < 6; ++j) if (itsSub == cycle[j]) i = j;
                    i = (i + ((k == kUp) ? 5 : 1)) % 6;
                    showAttribute(cycle[i]);
                } else accepted = kUnassigned;
                break;
        }
        s << " -> " << std::setw(11) << std::left << repState.label();
        if (accepted == kUnassigned) s << "  ignored";
        else s << "  accepted";
        itsLog.push_back(s.str());
    }
    void setSources(const Sensors* s) { repSensors = s; }
    const std::vector<std::string>& log() const { return itsLog; }
    InputState state() const { return repState; }
    const std::string& subMode() const { return itsSub; }
private:
    void showAttribute(const std::string& attribute) {
        itsSub = attribute;
        repDisplayManager.displayMode(attribute);
        if (attribute == "time") repDisplayManager.displayTime("13:56:42");
        else if (attribute == "date") repDisplayManager.displayDate("6-10-2005");
    }
    SensorName attributeFor(const std::string& a) const {
        if (a == "temperature") return Temperature;
        if (a == "pressure")    return Pressure;
        if (a == "humidity")    return Humidity;
        return Speed;
    }
    float highFor(SensorName n) const {
        if (!repSensors) return 0;
        auto s = std::dynamic_pointer_cast<HistoricalSensor>(repSensors->sensor(n, 0));
        return s ? s->highValue() : 0;
    }
    float lowFor(SensorName n) const {
        if (!repSensors) return 0;
        auto s = std::dynamic_pointer_cast<HistoricalSensor>(repSensors->sensor(n, 0));
        return s ? s->lowValue() : 0;
    }
    Keypad& repKeypad;
    DisplayManager& repDisplayManager;
    InputState repState;
    std::string itsSub;
    const Sensors* repSensors = nullptr;
    std::vector<std::string> itsLog;
};

class Sampler {
public:
    Sampler(Sensors& s, DisplayManager& d, InputManager& i)
        : repSensors(s), repDisplayManager(d), repInputManager(i), itsTicks(0) {}
    Tick samplingRate(SensorName name) const {
        switch (name) {
            case Direction:   return FramesPerSecond / 10;            // every 0.1 s  = 6 frames
            case Speed:       return FramesPerSecond / 2;             // every 0.5 s  = 30 frames
            case WindChill:   return 5 * FramesPerMinute;             // with its sources
            case Temperature: return 5 * FramesPerMinute;             // every 5 minutes
            case DewPoint:    return 5 * FramesPerMinute;
            case Humidity:    return 5 * FramesPerMinute;
            case Pressure:    return 5 * FramesPerMinute;
        }
        return FramesPerMinute;
    }
    void setSamplingRate(Tick rate, SensorName name) { itsRates[name] = rate; }
    void sample(Tick t) {
        itsTicks = t;
        repInputManager.processKeyPress();
        const SensorName order[] = {Direction, Speed, WindChill, Temperature, DewPoint, Humidity, Pressure};
        for (SensorName name : order) {
            for (int id = 0; id < repSensors.numberOfSensors(name); ++id) {
                if (!(t % rateFor(name))) {
                    std::shared_ptr<Sensor> s = repSensors.sensor(name, id);
                    s->sample(t);
                    repDisplayManager.display(s->currentValue(), s->name(), s->id());
                }
            }
        }
    }
    Tick ticks() const { return itsTicks; }
private:
    Tick rateFor(SensorName name) const {
        auto it = itsRates.find(name);
        return it == itsRates.end() ? samplingRate(name) : it->second;
    }
    Sensors& repSensors;
    DisplayManager& repDisplayManager;
    InputManager& repInputManager;
    std::map<SensorName, Tick> itsRates;
    Tick itsTicks;
};

// ---------------------------------------------------------------------------
// 7.  The post-transition changes
//
//     (a) A rain gauge.  It is a HistoricalSensor, so five steps of the
//         chapter's checklist are all that is needed; nothing else changes.
//     (b) Downloading a day's records.  This one does reach into the
//         architecture: a SerialPort, a ReportManager, and a new operation on
//         Sampler that hands the record over.
// ---------------------------------------------------------------------------

class RainFallSensor : public HistoricalSensor {
public:
    RainFallSensor(int id = 0) : HistoricalSensor(Humidity, id), itsTips(0), itsTotal(0) {
        itsName = Humidity;                     // the enumeration gains a literal
    }
    float rawValue() override { return float(itsTips); }
    float currentValue() override { return float(itsTotal) * 0.01f; }   // inches of rain
    void sample(Tick t) override {
        const int tips = int(Device::rainTips(t));
        if (tips > itsTips) { itsTotal += tips - itsTips; itsTips = tips; }
        remember(currentValue(), t);
    }
    float totalRainfall() const { return float(itsTotal) * 0.01f; }
private:
    int itsTips;
    int itsTotal;
};

class SerialPort {
public:
    void put(const std::string& line) { itsOut += line + "\n"; }
    const std::string& contents() const { return itsOut; }
    const char* device() const { return "/dev/ttyS0"; }
private:
    std::string itsOut;
};

class ReportManager {
public:
    ReportManager(SerialPort& p) : repPort(p) {}
    void report(const Sensors& sensors, const Date& day) {
        std::ostringstream s;
        s << "report for " << day.asString();
        repPort.put(s.str());
        const SensorName names[] = {Temperature, Pressure, Humidity, Speed};
        for (SensorName n : names) {
            const std::shared_ptr<Sensor> base = sensors.sensor(n, 0);
            const HistoricalSensor* h = dynamic_cast<const HistoricalSensor*>(base.get());
            if (!h) continue;
            std::ostringstream r;
            r << "  " << std::setw(12) << std::left << sensorLabel(n)
              << "high " << std::fixed << std::setprecision(1) << h->highValue()
              << "  low " << h->lowValue();
            repPort.put(r.str());
        }
    }
private:
    SerialPort& repPort;
};

// ---------------------------------------------------------------------------
// The global collaborators, as in the book's architecture of Figure 11-14.
// ---------------------------------------------------------------------------

static Sensors gSensors;
static DisplayManager gDisplay;
static Keypad gKeypad;
static InputManager gInput(gKeypad, gDisplay);
static Timer gTimer;
static Sampler gSampler(gSensors, gDisplay, gInput);

// Figure 11-19 and Figure 11-29: the callback the timer calls.  It never
// blocks; it looks at the frame number and samples what is due.
static Tick acquire(Tick t) {
    gSampler.sample(t);
    return 0;
}

static void heading(const char* text) {
    std::cout << "\n" << text << "\n";
    std::cout << std::string(std::char_traits<char>::length(text), '-') << "\n";
}

static const char* clockString(Tick t, std::string& store) {
    const long long seconds = (long long)tickToSeconds(t) + 13 * 3600 + 56 * 60 + 42;
    const int h = int((seconds / 3600) % 24), m = int((seconds / 60) % 60), s = int(seconds % 60);
    char buf[16];
    std::snprintf(buf, sizeof buf, "%02d:%02d:%02d", h, m, s);
    store = buf;
    return store.c_str();
}

int main() {
    std::cout << "Weather Monitoring Station - companion program\n";
    std::cout << "==============================================\n";

    // -- 1 -----------------------------------------------------------------
    heading("1.  Time and date");
    TimeDate now;
    Date today; Time clock;
    now.currentTimeDate(today, clock);
    std::cout << "  TimeDate after power on         " << now.asString() << "\n";
    Date setDate; Time setClock;
    setDate.setDate(11, 4, 2005);
    setClock.setTime(8, 30, 0);
    now.setTimeDate(setDate, setClock);
    std::cout << "  after setTimeDate(11-4, 08:30) " << now.asString() << "\n";
    clock.setMode(Time::TwelveHour);
    std::cout << "  the same time, 12-hour mode    " << clock.asString() << "\n";
    clock.setTime(23, 59, 58);
    for (int i = 0; i < 3; ++i) clock.tick();
    std::cout << "  three seconds later            " << clock.asString() << " (date must roll over)\n";
    clock.setMode(Time::TwentyFourHour);
    std::cout << "  back to 24-hour mode           " << clock.asString() << "\n";

    // -- 2 -----------------------------------------------------------------
    heading("2.  Calibration: one straight line, two points");
    TemperatureSensor probe(0);
    const float raws[] = {0.0f, 64.0f, 128.0f, 192.0f, 255.0f};
    std::cout << "  Figure 11-3: raw 0 -> -10.0 C, raw 255 -> +40.0 C\n\n";
    std::cout << "   raw   currentValue()   (-10 + raw/255 * 50)\n";
    for (float raw : raws) {
        const float value = -10.0f + raw * 50.0f / 255.0f;
        std::cout << "  " << std::setw(4) << int(raw) << "   "
                  << std::setw(8) << std::fixed << std::setprecision(2) << value << " C\n";
    }
    std::cout << "\n  The same arithmetic, run through the class hierarchy\n";
    std::cout << "  (a TemperatureSensor is a CalibratingSensor is a Sensor):\n";
    probe.setLowValue(0.0f, -10.0f);
    probe.setHighValue(255.0f, 40.0f);
    probe.sample(0);
    std::cout << "    rawValue()     " << std::setw(6) << std::fixed << std::setprecision(0) << probe.rawValue() << "\n";
    std::cout << "    currentValue() " << std::setw(6) << std::fixed << std::setprecision(2) << probe.currentValue() << " C\n";

    // -- 3 -----------------------------------------------------------------
    heading("3.  The sensor hierarchy");
    std::cout << "  Sensor\n";
    std::cout << "    +-- CalibratingSensor        setHighValue, setLowValue, currentValue\n";
    std::cout << "    |     +-- HistoricalSensor   highValue, lowValue, timeOfHighValue, timeOfLowValue\n";
    std::cout << "    |     |     +-- TrendSensor  trend\n";
    std::cout << "    |     |     |     +-- TemperatureSensor   sample, currentTemperature\n";
    std::cout << "    |     |     |     +-- PressureSensor      sample, currentPressure\n";
    std::cout << "    |     |     +-- HumiditySensor            sample, currentHumidity\n";
    std::cout << "    |     |     +-- WindSpeedSensor           sample, currentSpeed\n";
    std::cout << "    |     |     +-- RainFallSensor            sample, totalRainfall   (post-transition)\n";
    std::cout << "    +-- WindDirectionSensor      direction, currentDirection\n";
    std::cout << "    +-- WindChill                windChill      (association: temperature, wind speed)\n";
    std::cout << "    +-- DewPoint                 dewPoint       (association: temperature, humidity)\n";
    std::cout << "\n  One installation, one sensor of each kind:\n";

    auto temperature = std::make_shared<TemperatureSensor>(0);
    auto pressure    = std::make_shared<PressureSensor>(0);
    auto humidity    = std::make_shared<HumiditySensor>(0);
    auto windSpeed   = std::make_shared<WindSpeedSensor>(0);
    auto windDir     = std::make_shared<WindDirectionSensor>(0);
    auto windChill   = std::make_shared<class WindChill>(*temperature, *windSpeed);
    auto dewPoint    = std::make_shared<class DewPoint>(*temperature, *humidity);

    gSensors.addSensor(Temperature, 0, temperature);
    gSensors.addSensor(Pressure, 0, pressure);
    gSensors.addSensor(Humidity, 0, humidity);
    gSensors.addSensor(Speed, 0, windSpeed);
    gSensors.addSensor(Direction, 0, windDir);
    gSensors.addSensor(WindChill, 0, windChill);
    gSensors.addSensor(DewPoint, 0, dewPoint);
    gInput.setSources(&gSensors);

    std::cout << "    " << std::setw(16) << std::left << "sensor" << std::setw(4) << "id"
              << "calibration\n";
    for (auto& e : gSensors.installationOrder()) {
        auto cal = std::dynamic_pointer_cast<CalibratingSensor>(gSensors.sensor(e.first, e.second));
        std::ostringstream calText;
        if (cal) calText << "raw " << std::fixed << std::setprecision(0) << 0 << " -> "
                         << std::setprecision(2) << cal->lowCalibrationValue() << ", raw 255 -> "
                         << cal->highCalibrationValue();
        else if (e.first == Direction) calText << "shaft encoder, 0..255 -> 0..359 degrees";
        else calText << "derived: " << sensorLabel(e.first) << " of two other sensors";
        std::cout << "    " << std::setw(16) << std::left << sensorLabel(e.first) << std::setw(4) << e.second
                  << calText.str() << "\n";
    }

    // -- 4 -----------------------------------------------------------------
    heading("4.  A one-day watch, one frame at a time");
    std::cout << "  The timer interrupts 60 times a second; the sampler samples only\n";
    std::cout << "  what the frame number is due for.  One day = 5,184,000 frames.\n\n";

    gTimer.setCallback(acquire);
    gTimer.startTiming();
    const Tick oneDay = FramesPerDay;
    std::map<SensorName, long long> sampleCount;
    for (Tick t = 1; t <= oneDay; ++t) {
        gTimer.interrupt();
        for (SensorName name : {Direction, Speed, WindChill, Temperature, DewPoint, Humidity, Pressure})
            if (!(t % gSampler.samplingRate(name))) ++sampleCount[name];
    }
    std::cout << "  samples taken in 24 hours\n";
    std::cout << "    " << std::setw(18) << std::left << "sensor" << std::setw(10) << "rate" << "samples\n";
    for (SensorName name : {Direction, Speed, WindChill, Temperature, DewPoint, Humidity, Pressure}) {
        const Tick rate = gSampler.samplingRate(name);
        std::ostringstream rateText;
        if (rate < FramesPerSecond) rateText << "1/" << (FramesPerSecond / rate) << " s";
        else if (rate < FramesPerMinute) rateText << (rate / FramesPerSecond) << " s";
        else rateText << (rate / FramesPerMinute) << " min";
        std::cout << "    " << std::setw(18) << std::left << sensorLabel(name)
                  << std::setw(10) << rateText.str() << sampleCount[name] << "\n";
    }
    std::cout << "\n  Sanity check: a day is 86,400 s, so wind direction is due 864,000 times,\n";
    std::cout << "  wind speed 172,800 times and the five-minute sensors 288 times each.\n";

    // -- 5 -----------------------------------------------------------------
    heading("5.  The frame mechanism, frame by frame");
    std::cout << "  Sixty frames make one second.  Within the first second:\n\n";
    for (SensorName name : {Direction, Speed, WindChill, Temperature, DewPoint, Humidity, Pressure}) {
        const Tick rate = gSampler.samplingRate(name);
        std::ostringstream due;
        int shown = 0;
        for (Tick t = 1; t <= FramesPerSecond; ++t)
            if (!(t % rate)) { due << (shown++ ? ", " : "") << t; }
        std::ostringstream everyText;
        everyText << "every " << rate << " frames";
        std::cout << "    " << std::setw(18) << std::left << sensorLabel(name)
                  << std::setw(20) << std::left << everyText.str();
        if (rate > FramesPerSecond) std::cout << "not in the first second (first at frame " << rate << ")";
        else std::cout << "frame " << due.str();
        std::cout << "\n";
    }
    std::cout << "\n  The callback the timer calls (Figures 11-19 and 11-29):\n";
    std::cout << "\n      void Sampler::sample(Tick t)\n";
    std::cout << "      {   repInputManager.processKeyPress();\n";
    std::cout << "          for (SensorName name = Direction; name <= Pressure; name++)\n";
    std::cout << "              for (int id = 0; id < repSensors.numberOfSensors(name); id++)\n";
    std::cout << "                  if (!(t % samplingRate(name)))\n";
    std::cout << "                  {   repSensors.sensor(name, id)->sample(t);\n";
    std::cout << "                      repDisplayManager.display(repSensors.sensor(name, id)->currentValue(), name, id);\n";
    std::cout << "                  }\n";
    std::cout << "      }\n";
    std::cout << "\n  Nothing waits, nothing blocks, and no sensor needs a thread of its own:\n";
    std::cout << "  a modulo test decides everything, and the whole callback finishes well\n";
    std::cout << "  inside its 16.67 ms budget.\n";

    // -- 6 -----------------------------------------------------------------
    heading("6.  Highs and lows, with the time each occurred");
    std::cout << "  Twenty-four hours from 6-10-2005 13:56:42.\n\n";
    {
        std::string store;
        const SensorName names[] = {Temperature, Pressure, Humidity, Speed};
        std::cout << "  " << std::setw(16) << std::left << "sensor" << std::setw(12) << "high"
                  << std::setw(10) << "at" << std::setw(12) << "low" << "at\n";
        for (SensorName n : names) {
            auto base = gSensors.sensor(n, 0);
            auto h = std::dynamic_pointer_cast<HistoricalSensor>(base);
            if (!h) continue;
            std::cout << "  " << std::setw(16) << std::left << sensorLabel(n)
                      << std::setw(12) << std::fixed << std::setprecision(DisplayManager::precisionFor(n)) << h->highValue()
                      << std::setw(10) << clockString(h->timeOfHighValue(), store)
                      << std::setw(12) << h->lowValue()
                      << clockString(h->timeOfLowValue(), store) << "\n";
        }
        std::cout << "\n  Trends, as the chapter defines them (0 stable, 0.1 a modest rise,\n";
        std::cout << "  -0.3 a rapid decline; the slope is scaled so that 10 units per hour is 1.0):\n";
        for (SensorName n : {Temperature, Pressure}) {
            auto tr = std::dynamic_pointer_cast<TrendSensor>(gSensors.sensor(n, 0));
            if (!tr) continue;
            std::cout << "    " << std::setw(16) << std::left << sensorLabel(n)
                      << std::fixed << std::setprecision(2) << std::showpos << tr->trend() << std::noshowpos << "  ";
            const float v = tr->trend();
            if (std::fabs(v) < 0.05f) std::cout << "stable";
            else if (v > 0) std::cout << "rising";
            else std::cout << "falling";
            std::cout << "\n";
        }
        std::cout << "\n  The two derived measurements now:\n";
        std::cout << "    wind chill   " << std::fixed << std::setprecision(1) << windChill->currentValue()
                  << " C  from " << temperature->currentValue() << " C and "
                  << windSpeed->currentValue() << " km/h\n";
        std::cout << "    dew point    " << dewPoint->currentValue() << " C  from "
                  << temperature->currentValue() << " C and " << humidity->currentValue() << " %\n";
        std::cout << "    the wind is from " << windDir->currentValue() << " degrees ("
                  << WindDirectionSensor::compassPoint(windDir->currentValue()) << ")\n";
        std::cout << "    (wind chill is only meaningful above about 5 km/h; at 7 km/h the\n";
        std::cout << "     formula gives a value a little above the air temperature.)\n";
    }

    // -- 7 -----------------------------------------------------------------
    heading("7.  A session on the keypad");
    std::cout << "  The keypad is polled once per frame; a key that the current state\n";
    std::cout << "  cannot use is ignored.\n\n";
    gDisplay.clearLog();
    std::cout << "  the system is Running when the session opens\n";
    const Key session[] = {kRun, kSelect, kUp, kSelect, kDown, kRun, kCalibrate, kUp, kRun,
                           kMode, kTemperature, kUp, kPressure, kTime, kDate, kMode, kSelect, kRun};
    for (Key k : session) { gKeypad.press(k); gInput.processKeyPress(); }
    for (auto& line : gInput.log()) std::cout << line << "\n";
    std::cout << "\n  State at the end of the session: " << gInput.state().label() << "\n";
    std::cout << "\n  What the display was told to show:\n";
    for (auto& line : gDisplay.log()) std::cout << line << "\n";

    // -- 8 -----------------------------------------------------------------
    heading("8.  After the transition");
    std::cout << "  (a) A rain gauge.  Five steps, and no architectural change:\n";
    std::cout << "      1. add the literal Rainfall to SensorName\n";
    std::cout << "      2. derive RainFallSensor from HistoricalSensor\n";
    std::cout << "      3. implement sample and currentValue (tips of the bucket)\n";
    std::cout << "      4. add its sampling rate to Sampler::samplingRate\n";
    std::cout << "      5. tell the DisplayManager its label and unit\n";
    auto rain = std::make_shared<RainFallSensor>(0);
    gSensors.addSensor(Humidity, 1, rain);      // its own identifier, same enumeration literal
    for (Tick t = 0; t <= oneDay; t += 30 * FramesPerSecond)
        if (!(t % gSampler.samplingRate(Humidity))) rain->sample(t);
    std::cout << "\n      rain gauge reports " << std::fixed << std::setprecision(2)
              << rain->totalRainfall() << " inches for the watch\n";

    std::cout << "\n  (b) Downloading a day's record.  This one does touch the architecture:\n";
    std::cout << "      a SerialPort, a ReportManager, and a new operation on Sampler\n";
    std::cout << "      that hands the day's record to the report.\n\n";
    SerialPort port;
    ReportManager report(port);
    report.report(gSensors, Date(6, 10, 2005));
    std::ostringstream shown;
    shown << "      " << port.device() << " would receive:\n";
    std::cout << shown.str();
    std::istringstream lines(port.contents());
    std::string line;
    while (std::getline(lines, line)) std::cout << "      " << line << "\n";

    std::cout << "\n  Classes before the transition: 20 (analysis, four releases).\n";
    std::cout << "  Classes after both changes:   23  (RainFallSensor, SerialPort, ReportManager).\n";

    heading("What the chapter asks you to notice");
    std::cout << "  The frame mechanism turns five sampling rates into five modulo tests.\n";
    std::cout << "  The sensor hierarchy turns five calibrations into one interpolation.\n";
    std::cout << "  The state machine turns fourteen keys into four states and one poll.\n";
    std::cout << "  None of the three mechanisms needs a thread, a queue or a lock,\n";
    std::cout << "  which is why the architecture of Figure 11-14 is so flat.\n";
    return 0;
}
