#include <algorithm>
#include <functional>
#include <iostream>
#include <string>
int main(){
    const std::string text="A fast search can skip ahead when characters do not match.";
    const std::string needle="search";
    auto naive=std::search(text.begin(),text.end(),needle.begin(),needle.end());
    auto horspool=std::search(text.begin(),text.end(),std::boyer_moore_horspool_searcher(needle.begin(),needle.end()));
    std::cout<<"found at "<<(naive-text.begin())<<" and "<<(horspool-text.begin())<<'\n';
}
