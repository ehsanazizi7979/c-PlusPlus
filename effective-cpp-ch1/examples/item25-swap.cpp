// Item 25 - Consider support for a non-throwing swap.
#include <iostream>
#include <utility>

struct Counters { static int copies, assigns; };
int Counters::copies = 0; int Counters::assigns = 0;

class WidgetImpl {                   // the real, expensive-to-copy data
public:
    WidgetImpl() = default;
    WidgetImpl(const WidgetImpl&) { ++Counters::copies; }
    WidgetImpl& operator=(const WidgetImpl&) { ++Counters::assigns; return *this; }
    int a = 1, b = 2, c = 3;
};

class Widget {                       // pimpl idiom
public:
    Widget() : pImpl(new WidgetImpl) {}
    Widget(const Widget& rhs) : pImpl(new WidgetImpl(*rhs.pImpl)) { ++Counters::copies; }
    Widget& operator=(const Widget& rhs) {
        ++Counters::assigns;
        *pImpl = *rhs.pImpl;
        return *this;
    }
    ~Widget() { delete pImpl; }
    void swap(Widget& other) noexcept { std::swap(pImpl, other.pImpl); }  // efficient + nothrow
    int sum() const { return pImpl->a + pImpl->b + pImpl->c; }
private:
    WidgetImpl* pImpl;
};

namespace std {                      // total specialization for our type: allowed
template<>
void swap<Widget>(Widget& a, Widget& b) { a.swap(b); }
}

int main() {
    Widget w1, w2;
    Counters::copies = Counters::assigns = 0;
    std::swap(w1, w2);               // specialization -> member swap -> pointer swap only
    std::cout << "custom swap   : " << Counters::copies << " copies, "
              << Counters::assigns << " assigns\n";

    Counters::copies = Counters::assigns = 0;
    { Widget temp(w1); w1 = w2; w2 = temp; }   // what default std::swap would do
    std::cout << "default swap  : " << Counters::copies << " copies, "
              << Counters::assigns << " assigns (3 full object copies!)\n";

    std::cout << "in templates: 'using std::swap;' then call swap(a, b) unqualified;\n"
                 "never std::swap(a, b), and never add new things to namespace std.\n";
}
