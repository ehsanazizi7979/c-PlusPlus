#include <cmath>
#include <complex>
#include <iostream>
#include <numeric>
#include <vector>
constexpr double pi=3.14159265358979323846;
std::vector<std::complex<double>> dft(const std::vector<double>& signal){
    const auto n=signal.size();std::vector<std::complex<double>> result(n);
    for(std::size_t k=0;k<n;++k){
        result[k]=std::accumulate(signal.begin(),signal.end(),std::complex<double>{},
            [&,k,idx=std::size_t{0}](auto sum,double sample) mutable {
                const double angle=-2*pi*static_cast<double>(idx++)*static_cast<double>(k)/static_cast<double>(n);
                return sum+sample*std::polar(1.0,angle);
            });
    }
    return result;
}
int main(){
    const std::vector<double> signal{1,0,-1,0,1,0,-1,0};
    const auto spectrum=dft(signal);
    for(const auto& x:spectrum)std::cout<<'('<<std::round(x.real()*100)/100<<','<<std::round(x.imag()*100)/100<<") ";
    std::cout<<'\n';
}
