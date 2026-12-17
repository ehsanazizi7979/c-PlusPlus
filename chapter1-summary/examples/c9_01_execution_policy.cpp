#include <algorithm>
#include <execution>
#include <iostream>
#include <numeric>
#include <vector>
int main(){
    std::vector<int> values(10000);std::iota(values.begin(),values.end(),1);
    std::vector<int> squares(values.size());
    std::transform(std::execution::par,values.begin(),values.end(),squares.begin(),[](int x){return x*x;});
    std::cout<<"count="<<squares.size()<<" first="<<squares.front()<<" last="<<squares.back()<<'\n';
}
