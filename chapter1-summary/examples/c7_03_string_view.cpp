#include <iostream>
#include <string>
#include <string_view>
void print(std::string_view text){std::cout<<"length="<<text.size()<<" ["<<text<<"]\n";}
int main(){
    std::string owned{"owning string"};
    const char buffer[]={'n','o','\0','t','e','r','m','i','n','a','t','e','d'};
    print(owned); print("literal view"); print(std::string_view{buffer,sizeof(buffer)});
    // A string_view borrows storage; do not outlive its source object.
}
