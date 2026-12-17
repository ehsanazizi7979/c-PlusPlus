#include <algorithm>
#include <cctype>
#include <iostream>
#include <string>
int main(){
    std::string text="  remove   repeated  spaces\t and   tabs  ";
    auto is_space=[](unsigned char c){return std::isspace(c)!=0;};
    auto new_end=std::unique(text.begin(),text.end(),[&](unsigned char a,unsigned char b){return is_space(a)&&is_space(b);});
    text.erase(new_end,text.end());
    auto first=std::find_if_not(text.begin(),text.end(),is_space);
    if(first==text.end()) text.clear();
    else {
        text.erase(text.begin(),first);
        auto last=std::find_if_not(text.rbegin(),text.rend(),is_space).base();
        text.erase(last,text.end());
    }
    std::cout<<text<<'\n';
}
