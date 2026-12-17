#include <iostream>
template<class F,class... Ts>
void cartesian_pairs(F f,Ts... xs){
    auto row=[&](auto x){
        ((x<xs ? static_cast<void>(f(x,xs)) : static_cast<void>(0)),...);
    };
    (row(xs),...);
}
int main(){
    cartesian_pairs([](auto a,auto b){std::cout<<'('<<a<<','<<b<<") ";},1,2,3,4);
    std::cout<<'\n';
}
