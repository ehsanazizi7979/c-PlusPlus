#include <algorithm>
#include <iostream>
#include <vector>
int main(){
    const std::vector<int> raw{-20,0,5,250,300,800,900,321};
    std::vector<int> bounded;
    for(int x:raw) bounded.push_back(std::clamp(x,0,255));
    for(int x:bounded)std::cout<<x<<' ';
    std::cout<<'\n';
}
