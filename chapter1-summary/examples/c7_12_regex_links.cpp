#include <iomanip>
#include <iostream>
#include <regex>
#include <string>
int main(){
    const std::string page=R"(<a href="https://example.com/docs">Docs</a><a href='/about'>About</a>)";
    const std::regex link{R"(<a\s+href=["']([^"']+)["'][^>]*>([^<]*)</a>)",std::regex::icase};
    for(std::sregex_iterator it(page.begin(),page.end(),link),end;it!=end;++it)
        std::cout<<std::left<<std::setw(8)<<(*it)[2].str()<<" : "<<(*it)[1].str()<<'\n';
}
