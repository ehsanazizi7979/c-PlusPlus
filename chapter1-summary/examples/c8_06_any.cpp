#include <any>
#include <iostream>
#include <string>
#include <vector>
int main(){
    std::vector<std::any> values{42,std::string{"answer"},3.5};
    for(const auto& v:values){if(const auto* p=std::any_cast<int>(&v))std::cout<<"int "<<*p<<'\n';else if(const auto* p=std::any_cast<std::string>(&v))std::cout<<"string "<<*p<<'\n';else if(const auto* p=std::any_cast<double>(&v))std::cout<<"double "<<*p<<'\n';}
}
