#include <algorithm>
#include <iostream>
#include <iterator>
#include <string>
#include <vector>
template<class It,class Out,class T,class Make>
Out split(It first,It last,const T& delimiter,Out out,Make make){
    while(first!=last){auto next=std::find(first,last,delimiter);*out++=make(first,next);if(next==last)break;first=std::next(next);}
    return out;
}
int main(){
    const std::string text="alpha-beta-gamma";std::vector<std::string> parts;
    split(text.begin(),text.end(),'-',std::back_inserter(parts),[](auto a,auto b){return std::string(a,b);});
    for(const auto& part:parts) std::cout<<'['<<part<<"] ";
    std::cout<<'\n';
}
