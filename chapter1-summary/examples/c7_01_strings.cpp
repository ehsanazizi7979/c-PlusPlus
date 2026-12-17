#include <algorithm>
#include <cctype>
#include <iostream>
#include <sstream>
#include <string>
#include <string_view>
int main(){
    using namespace std::literals;
    std::string owned{"C++17"}; std::string_view borrowed{" STL"sv};
    std::ostringstream out; out<<owned<<borrowed<<" Cookbook";
    std::string title=out.str();
    std::transform(title.begin(),title.end(),title.begin(),[](unsigned char c){return static_cast<char>(std::toupper(c));});
    std::cout<<title<<'\n';
}
