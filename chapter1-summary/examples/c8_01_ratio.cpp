#include <iostream>
#include <ratio>
using third=std::ratio<1,3>;using quarter=std::ratio<1,4>;
using sum=std::ratio_add<third,quarter>;using product=std::ratio_multiply<third,quarter>;
int main(){std::cout<<"1/3 + 1/4 = "<<sum::num<<'/'<<sum::den<<'\n';std::cout<<"1/3 * 1/4 = "<<product::num<<'/'<<product::den<<'\n';}
