#include <algorithm>
#include <future>
#include <iostream>
#include <iterator>
#include <numeric>
#include <vector>
template<class It,class F>auto async_transform(It first,It last,F f){using T=typename std::iterator_traits<It>::value_type;std::vector<T> input(first,last);const auto mid=input.size()/2;
    auto left=std::async(std::launch::async,[&,f]{std::vector<T> out(input.begin(),input.begin()+static_cast<std::ptrdiff_t>(mid));std::transform(out.begin(),out.end(),out.begin(),f);return out;});
    auto right=std::async(std::launch::async,[&,f]{std::vector<T> out(input.begin()+static_cast<std::ptrdiff_t>(mid),input.end());std::transform(out.begin(),out.end(),out.begin(),f);return out;});
    auto a=left.get(),b=right.get();a.insert(a.end(),b.begin(),b.end());return a;
}
int main(){std::vector<int> values(10);std::iota(values.begin(),values.end(),1);auto squares=async_transform(values.begin(),values.end(),[](int x){return x*x;});for(int x:squares)std::cout<<x<<' ';std::cout<<'\n';}
