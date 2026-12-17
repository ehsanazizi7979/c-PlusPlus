#include <iostream>
#include <string>
template<class T,class... Fs>
void broadcast(const T& value,Fs&&... receivers){
    (static_cast<void>(receivers(value)),...);
}
int main(){
    auto parens=[](int x){std::cout<<'('<<x<<')';};
    auto braces=[](int x){std::cout<<'{'<<x<<'}';};
    auto tagged=[](int x){std::cout<<"<value="<<x<<'>';};
    broadcast(42,parens,braces,tagged);
    std::cout<<'\n';
    auto print=[](const auto& x){std::cout<<x<<' ';};
    broadcast(std::string{"hello"},print,print);
}
