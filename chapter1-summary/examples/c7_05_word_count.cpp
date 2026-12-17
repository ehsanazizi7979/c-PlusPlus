#include <iostream>
#include <map>
#include <sstream>
#include <string>
int main(){
    std::istringstream file{"one fish two fish red fish blue fish"};
    std::map<std::string,std::size_t> counts;std::string word;
    while(file>>word)++counts[word];
    for(const auto& [w,n]:counts)std::cout<<w<<": "<<n<<'\n';
}
