#include <algorithm>
#include <iostream>
#include <vector>
template<class It,class Pred>
auto gather(It first,It pivot,It last,Pred pred){
    auto left=std::stable_partition(first,pivot,[&](const auto& x){return !pred(x);});
    auto right=std::stable_partition(pivot,last,pred);
    return std::pair{left,right};
}
int main(){
    std::vector<int> values{1,2,3,4,5,6,7,8,9};
    auto [first,last]=gather(values.begin(),values.begin()+4,values.end(),[](int x){return x%2==0;});
    for(int x:values) std::cout<<x<<' ';
    std::cout<<"\nselected: ";
    for(auto it=first;it!=last;++it)std::cout<<*it<<' ';
    std::cout<<'\n';
}
