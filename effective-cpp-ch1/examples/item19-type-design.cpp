// Item 19 - Treat class design as type design: the checklist, made observable.
#include <iostream>
#include <memory>
#include <stdexcept>
#include <type_traits>

class Temperature {
public:
    explicit Temperature(double kelvin) : k_(kelvin) { validate(); }  // creation + invariants
    double kelvin() const { return k_; }
    void setKelvin(double v) { if (v < 0) throw std::invalid_argument("below absolute zero");
                             k_ = v; }   // validate first: object never invalid
    Temperature operator+(double delta) const { return Temperature(k_ + delta); }
    virtual ~Temperature() = default;                                 // base class: virtual dtor
private:
    void validate() { if (k_ < 0) throw std::invalid_argument("below absolute zero"); }
    double k_;
};
class Celsius : public Temperature {
public:
    explicit Celsius(double c) : Temperature(c + 273.15) {}
};

int main() {
    std::cout << "creation/destruction and value restrictions:\n";
    Temperature t(300);
    try { t.setKelvin(-5); }
    catch (const std::exception& e) { std::cout << "    invariant enforced: " << e.what() << "\n"; }

    std::cout << "pass-by-value meaning and conversions:\n";
    Temperature t2 = t;                       // the copy ctor defines pass-by-value
    std::cout << "    copy ok: " << t2.kelvin() << " K\n";
    // Temperature t3 = 300.0;               // error: ctor is explicit -> conversions controlled
    std::cout << "    implicit conversion from double? " << std::boolalpha
              << std::is_convertible<double, Temperature>::value << "\n";

    std::cout << "inheritance graph: derived object via base pointer:\n";
    std::unique_ptr<Temperature> p(std::make_unique<Celsius>(100));
    std::cout << "    " << p->kelvin() << " K, destroyed safely (virtual dtor)\n";

    std::cout << "operators that make sense: +delta yes, operator< maybe,\n"
                 "operator! no - declare only what the type can mean.\n";
}
