#include <algorithm>
#include <iostream>
#include <iterator>
#include <string>
#include <vector>
int main(){
    std::vector<int> values{1,2,3,4,5};
    std::transform(values.begin(),values.end(),std::ostream_iterator<int>{std::cout,", "},[](int x){return x*x;});
    std::cout<<'\n';
    std::vector<std::string> labels;
    std::transform(values.begin(),values.end(),std::back_inserter(labels),[](int x){return "n="+std::to_string(x);});
    for(const auto& s:labels) std::cout<<s<<' ';
    std::cout<<'\n';
}
