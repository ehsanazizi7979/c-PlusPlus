// Demo 40: Chapter 33 — Applying Design Patterns.
// Strategy, abstract factory, factory method, adapter, proxy,
// observer (variadic Event), decorator, chain of responsibility, singleton.
#include <iostream>
#include <map>
#include <memory>
#include <stdexcept>
#include <string>
#include <string_view>
#include <functional>
#include <utility>
#include <vector>
using namespace std;

// ---------------------------------------------------------- strategy
class ILogger {
public:
    virtual ~ILogger() = default;
    virtual void log(string_view message) = 0;
};

class ConsoleLogger final : public ILogger {
public:
    void log(string_view message) override { cout << "  [log] " << message << '\n'; }
};

class QuietLogger final : public ILogger {
public:
    void log(string_view) override { cout << "  [log] (quiet)\n"; }
};

class Greeter final {
public:
    explicit Greeter(ILogger* logger) : m_logger { logger }
    {
        if (!m_logger) { throw invalid_argument { "ILogger cannot be null." }; }
    }
    void greet(string_view name) { m_logger->log("Hello, " + string { name } + "!"); }
private:
    ILogger* m_logger;
};

// ----------------------------------------------------- abstract factory
class ICar {
public:
    virtual ~ICar() = default;
    virtual string info() const = 0;
};
class FordSedan : public ICar { public: string info() const override { return "Ford Sedan"; } };
class FordSuv   : public ICar { public: string info() const override { return "Ford SUV"; } };
class ToyotaSedan : public ICar { public: string info() const override { return "Toyota Sedan"; } };
class ToyotaSuv   : public ICar { public: string info() const override { return "Toyota SUV"; } };

class ICarFactory {
public:
    virtual ~ICarFactory() = default;
    virtual unique_ptr<ICar> makeSuv() = 0;
    virtual unique_ptr<ICar> makeSedan() = 0;
};
class FordFactory final : public ICarFactory {
public:
    unique_ptr<ICar> makeSuv() override { return make_unique<FordSuv>(); }
    unique_ptr<ICar> makeSedan() override { return make_unique<FordSedan>(); }
};
class ToyotaFactory final : public ICarFactory {
public:
    unique_ptr<ICar> makeSuv() override { return make_unique<ToyotaSuv>(); }
    unique_ptr<ICar> makeSedan() override { return make_unique<ToyotaSedan>(); }
};

// ------------------------------------------------------ factory method
class IProduct {
public:
    virtual ~IProduct() = default;
    virtual string name() const = 0;
};
class WidgetA final : public IProduct { public: string name() const override { return "WidgetA"; } };
class WidgetB final : public IProduct { public: string name() const override { return "WidgetB"; } };

class ProductFactory {
public:
    virtual ~ProductFactory() = default;
    unsigned getNumberOfProductsProduced() const { return m_count; }
    unique_ptr<IProduct> requestProduct()
    {
        ++m_count;
        return createProduct();
    }
private:
    virtual unique_ptr<IProduct> createProduct() = 0;
    unsigned m_count { 0 };
};
class WidgetAFactory final : public ProductFactory {
private:
    unique_ptr<IProduct> createProduct() override { return make_unique<WidgetA>(); }
};
class WidgetBFactory final : public ProductFactory {
private:
    unique_ptr<IProduct> createProduct() override { return make_unique<WidgetB>(); }
};

// ------------------------------------------------------------ adapter
class OldLogger final {
public:
    void logAll(int level, const string& message)
    {
        cout << "  [old, level " << level << "] " << message << '\n';
    }
};
class LoggerAdapter final {
public:
    void log(string_view message) { m_old.logAll(2, string { message }); }
private:
    OldLogger m_old;
};

// --------------------------------------------------------------- proxy
class IPlayer {
public:
    virtual ~IPlayer() = default;
    virtual string getName() const = 0;
    virtual string sendInstantMessage(string_view message) const = 0;
};
class Player final : public IPlayer {
public:
    explicit Player(string name, bool online) : m_name { move(name) }, m_online { online } {}
    string getName() const override { return m_name; }
    string sendInstantMessage(string_view /*message*/) const override
    {
        if (!m_online) { throw runtime_error { "network down" }; }
        return "yes";
    }
private:
    string m_name;
    bool m_online;
};
class PlayerProxy final : public IPlayer {
public:
    explicit PlayerProxy(unique_ptr<IPlayer> player) : m_player { move(player) } {}
    string getName() const override { return m_player->getName(); }
    string sendInstantMessage(string_view message) const override
    {
        try {
            return m_player->sendInstantMessage(message);
        } catch (const runtime_error&) {
            return "The player has gone offline.";
        }
    }
private:
    unique_ptr<IPlayer> m_player;
};

// ------------------------------------------------------------ observer
using EventHandle = unsigned int;
template <typename... Args>
class Event final {
public:
    EventHandle addObserver(function<void(const Args&...)> observer)
    {
        auto number { ++m_counter };
        m_observers[number] = move(observer);
        return number;
    }
    void removeObserver(EventHandle handle) { m_observers.erase(handle); }
    void raise(const Args&... args)
    {
        for (const auto& [_, callback] : m_observers) { callback(args...); }
    }
private:
    unsigned int m_counter { 0 };
    map<EventHandle, function<void(const Args&...)>> m_observers;
};

// ----------------------------------------------------------- decorator
class IParagraph {
public:
    virtual ~IParagraph() = default;
    virtual string getHTML() const = 0;
};
class Paragraph final : public IParagraph {
public:
    explicit Paragraph(string text) : m_text { move(text) } {}
    string getHTML() const override { return "<p>" + m_text + "</p>"; }
private:
    string m_text;
};
class BoldParagraph final : public IParagraph {
public:
    explicit BoldParagraph(const IParagraph& paragraph) : m_wrapped { paragraph } {}
    string getHTML() const override { return "<b>" + m_wrapped.getHTML() + "</b>"; }
private:
    const IParagraph& m_wrapped;
};
class ItalicParagraph final : public IParagraph {
public:
    explicit ItalicParagraph(const IParagraph& paragraph) : m_wrapped { paragraph } {}
    string getHTML() const override { return "<i>" + m_wrapped.getHTML() + "</i>"; }
private:
    const IParagraph& m_wrapped;
};

// ------------------------------------------------ chain of responsibility
enum class Event2 { LeftMouseButtonDown, LeftMouseButtonUp,
                    RightMouseButtonDown, RightMouseButtonUp };
class Handler {
public:
    explicit Handler(Handler* nextHandler) : m_nextHandler { nextHandler } {}
    virtual ~Handler() = default;
    virtual void handleMessage(Event2 message) = 0;
protected:
    void nextHandler(Event2 message)
    {
        if (m_nextHandler) { m_nextHandler->handleMessage(message); }
    }
private:
    Handler* m_nextHandler { nullptr };
};
class ApplicationHandler final : public Handler {
public:
    explicit ApplicationHandler(Handler* nextHandler) : Handler { nextHandler } {}
    void handleMessage(Event2 message) override
    {
        cout << "Application::handleMessage()\n";
        if (message == Event2::RightMouseButtonDown) {
            cout << "   Handling message RightMouseButtonDown\n";
        } else { nextHandler(message); }
    }
};
class WindowHandler final : public Handler {
public:
    explicit WindowHandler(Handler* nextHandler) : Handler { nextHandler } {}
    void handleMessage(Event2 message) override
    {
        cout << "Window::handleMessage()\n";
        if (message == Event2::LeftMouseButtonUp) {
            cout << "   Handling message LeftMouseButtonUp\n";
        } else { nextHandler(message); }
    }
};
class ShapeHandler final : public Handler {
public:
    explicit ShapeHandler(Handler* nextHandler) : Handler { nextHandler } {}
    void handleMessage(Event2 message) override
    {
        cout << "Shape::handleMessage()\n";
        if (message == Event2::LeftMouseButtonDown) {
            cout << "   Handling message LeftMouseButtonDown\n";
        } else { nextHandler(message); }
    }
};

// ------------------------------------------------------------ singleton
class SingletonLogger final {
public:
    static SingletonLogger& instance()
    {
        static SingletonLogger s_instance;
        return s_instance;
    }
    SingletonLogger(const SingletonLogger&) = delete;
    SingletonLogger& operator=(const SingletonLogger&) = delete;
    void log(string_view message) { cout << "  [singleton] " << message << '\n'; }
private:
    SingletonLogger() = default;
};

// ---------------------------------------------------------------- main
void createSomeCars(ICarFactory& carFactory)
{
    auto sedan { carFactory.makeSedan() };
    auto suv { carFactory.makeSuv() };
    cout << "  Sedan: " << sedan->info() << ", SUV: " << suv->info() << '\n';
}

void modified(int a, double b) { cout << "  modified(" << a << ", " << b << ")\n"; }

int main()
{
    cout << "Strategy pattern:\n";
    ConsoleLogger consoleLogger;
    Greeter greeter { &consoleLogger };
    greeter.greet("patterns");

    cout << "Abstract factory pattern:\n";
    FordFactory fordFactory;
    ToyotaFactory toyotaFactory;
    createSomeCars(fordFactory);
    createSomeCars(toyotaFactory);

    cout << "Factory method pattern:\n";
    WidgetAFactory factoryA;
    WidgetBFactory factoryB;
    for (int i { 0 }; i < 3; ++i) { cout << "  A: " << factoryA.requestProduct()->name() << '\n'; }
    cout << "  B: " << factoryB.requestProduct()->name() << '\n';
    cout << "  A produced " << factoryA.getNumberOfProductsProduced()
         << ", B produced " << factoryB.getNumberOfProductsProduced() << '\n';

    cout << "Adapter pattern:\n";
    LoggerAdapter adaptedLogger;
    adaptedLogger.log("Testing the logger.");

    cout << "Proxy pattern:\n";
    PlayerProxy online { make_unique<Player>("Alice", true) };
    PlayerProxy offline { make_unique<Player>("Bob", false) };
    cout << "  " << online.getName() << " -> " << online.sendInstantMessage("Play again?") << '\n';
    cout << "  " << offline.getName() << " -> " << offline.sendInstantMessage("Play again?") << '\n';

    cout << "Observer pattern:\n";
    Event<int, double> dataModified;
    auto handle { dataModified.addObserver(modified) };
    dataModified.raise(1, 2.3);
    dataModified.removeObserver(handle);
    dataModified.addObserver([](int a, double b) {
        cout << "  lambda observer " << a << ' ' << b << '\n'; });
    dataModified.raise(4, 5.6);

    cout << "Decorator pattern:\n";
    Paragraph text { "A party? For me? Thanks!" };
    cout << "  " << BoldParagraph { text }.getHTML() << '\n';
    cout << "  " << ItalicParagraph { BoldParagraph { text } }.getHTML() << '\n';

    cout << "Chain of responsibility pattern:\n";
    ApplicationHandler application { nullptr };
    WindowHandler window { &application };
    ShapeHandler shape { &window };
    shape.handleMessage(Event2::LeftMouseButtonDown);
    shape.handleMessage(Event2::LeftMouseButtonUp);
    shape.handleMessage(Event2::RightMouseButtonDown);
    shape.handleMessage(Event2::RightMouseButtonUp);

    cout << "Singleton pattern:\n";
    SingletonLogger::instance().log("The one and only.");
    SingletonLogger::instance().log("Same instance.");

    return 0;
}
