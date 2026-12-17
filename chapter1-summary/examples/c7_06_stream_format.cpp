#include <iomanip>
#include <iostream>
int main(){
    std::cout<<std::boolalpha<<"ready="<<true<<'\n';
    std::cout<<std::hex<<std::showbase<<"id="<<255<<std::dec<<'\n';
    std::cout<<std::fixed<<std::setprecision(2)<<"price="<<12.345<<'\n';
    std::cout<<std::left<<std::setw(10)<<"name"<<std::right<<std::setw(5)<<"score"<<'\n';
}
