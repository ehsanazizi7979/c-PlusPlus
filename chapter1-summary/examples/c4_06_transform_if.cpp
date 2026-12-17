#include <iostream>
#include <numeric>
#include <vector>
template<class Range,class Pred,class Transform>
auto transform_if(const Range& input,Pred pred,Transform transform){
    using Result=decltype(transform(*input.begin()));
    return std::accumulate(input.begin(),input.end(),std::vector<Result>{},
        [&](auto out,const auto& value){
            if(pred(value)) out.push_back(transform(value));
            return out;
        });
}
int main(){
    const std::vector<int> values{1,2,3,4,5,6};
    auto result=transform_if(values,[](int x){return x%2==0;},[](int x){return x*2;});
    for(int x:result) std::cout<<x<<' ';
    std::cout<<'\n';
}
