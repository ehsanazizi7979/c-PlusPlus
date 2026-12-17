#include <algorithm>
#include <iostream>
#include <vector>
int main(){
    std::vector<char> letters{'b','a','c'};
    std::sort(letters.begin(),letters.end());
    std::size_t count=0;
    do {for(char c:letters)std::cout<<c;std::cout<<' ';++count;}
    while(std::next_permutation(letters.begin(),letters.end()));
    std::cout<<"\ncount="<<count<<'\n';
}
