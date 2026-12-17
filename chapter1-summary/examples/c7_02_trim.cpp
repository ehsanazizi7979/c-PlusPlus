#include <algorithm>
#include <cctype>
#include <iostream>
#include <string>
std::string trim(std::string s){
    auto space=[](unsigned char c){return std::isspace(c)!=0;};
    auto first=std::find_if_not(s.begin(),s.end(),space);
    auto last=std::find_if_not(s.rbegin(),s.rend(),space).base();
    if(first>=last)return {};
    return std::string(first,last);
}
int main(){std::cout<<'['<<trim(" \t hello, streams! \n")<<"]\n";}
