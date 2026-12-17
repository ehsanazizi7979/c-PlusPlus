#include <algorithm>
#include <iostream>
#include <list>
#include <vector>
template<class C> void print(const C& c){for(auto x:c)std::cout<<x<<' ';std::cout<<'\n';}
int main(){
    std::vector<int> v{1,2,3,2,5,2,6};
    v.erase(std::remove(v.begin(),v.end(),2),v.end()); print(v);
    v.erase(std::remove_if(v.begin(),v.end(),[](int x){return x%2!=0;}),v.end()); print(v);
    std::list<int> l{1,2,3,2,5}; l.remove(2); print(l); // list has a member erase/removal operation
}
