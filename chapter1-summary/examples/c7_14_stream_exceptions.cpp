#include <iostream>
#include <sstream>
int main(){
    std::istringstream input{"oops"};input.exceptions(std::ios::failbit|std::ios::badbit);
    try{int value{};input>>value;std::cout<<value<<'\n';}
    catch(const std::ios_base::failure&){std::cout<<"Readable input error: expected an integer token\n";}
}
