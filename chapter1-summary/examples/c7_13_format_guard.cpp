#include <iomanip>
#include <iostream>
#include <sstream>
struct format_guard{
    std::ostream& os;std::ios::fmtflags flags;std::streamsize precision;char fill;
    explicit format_guard(std::ostream& o):os(o),flags(o.flags()),precision(o.precision()),fill(o.fill()){}
    ~format_guard(){os.flags(flags);os.precision(precision);os.fill(fill);}
};
template<class T>struct scientific{T value;};
template<class T>std::ostream& operator<<(std::ostream& os,scientific<T> x){format_guard restore{os};os<<std::scientific<<std::showpos<<std::uppercase<<std::setprecision(2)<<x.value;return os;}
int main(){double x=12345.678;std::cout<<"normal "<<x<<"; special "<<scientific<double>{x}<<"; normal again "<<x<<'\n';}
