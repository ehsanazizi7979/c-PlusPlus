#include <algorithm>
#include <iostream>
#include <iterator>
#include <string>
#include <utility>
#include <vector>
using Entry=std::pair<std::string,std::string>;
int main(){
    const std::vector<Entry> base{{"apple","Apfel"},{"dog","Hund"},{"table","Tisch"}};
    const std::vector<Entry> additions{{"bird","Vogel"},{"fish","Fisch"},{"tree","Baum"}};
    std::vector<Entry> merged; merged.reserve(base.size()+additions.size());
    std::merge(base.begin(),base.end(),additions.begin(),additions.end(),std::back_inserter(merged),
               [](const Entry& a,const Entry& b){return a.first<b.first;});
    for(const auto& [word,translation]:merged)std::cout<<word<<" = "<<translation<<'\n';
}
