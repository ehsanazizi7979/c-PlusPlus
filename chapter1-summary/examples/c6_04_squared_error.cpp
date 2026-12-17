#include <functional>
#include <iostream>
#include <numeric>
#include <vector>
int main(){
    const std::vector<double> actual{1,2,3,4};
    const std::vector<double> predicted{1.2,1.8,2.5,4.5};
    const double squared_error=std::inner_product(actual.begin(),actual.end(),predicted.begin(),0.0,
        std::plus<>{},[](double a,double b){const double d=a-b;return d*d;});
    std::cout<<"sum of squared errors="<<squared_error<<'\n';
}
