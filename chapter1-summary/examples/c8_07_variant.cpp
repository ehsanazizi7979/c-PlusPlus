#include <iostream>
#include <string>
#include <variant>
#include <vector>
using Value=std::variant<int,double,std::string>;
int main(){std::vector<Value> values{42,3.14,std::string{"hello"}};for(const auto& v:values)std::visit([](const auto& x){std::cout<<x<<" (index="<<Value{x}.index()<<")\n";},v);}
