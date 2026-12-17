#include <algorithm>
#include <iostream>
#include <vector>
int main(){
    const std::vector<int> unsorted{8,2,7,3,1,6};
    auto found=std::find(unsorted.begin(),unsorted.end(),7);
    std::cout<<"linear search index="<<(found-unsorted.begin())<<'\n';
    const std::vector<int> sorted{1,2,3,3,3,4,5,6};
    auto range=std::equal_range(sorted.begin(),sorted.end(),3);
    std::cout<<"3 occurs "<<(range.second-range.first)<<" times; binary_search(8)="
             <<std::binary_search(sorted.begin(),sorted.end(),8)<<'\n';
}
