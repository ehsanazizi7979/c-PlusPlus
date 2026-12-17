#include <iostream>
#include <limits>
#include <sstream>
#include <string>
int main(){
    std::istringstream input{"not-a-number\n42\nAda Lovelace\n"};
    int value{};
    if(!(input>>value)){
        std::cout<<"bad numeric token; recover and continue\n";
        input.clear();input.ignore(std::numeric_limits<std::streamsize>::max(),'\n');
    }
    if(input>>value){std::string name;std::getline(input>>std::ws,name);std::cout<<name<<" -> "<<value<<'\n';}
}
