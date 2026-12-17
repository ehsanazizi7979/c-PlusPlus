#include <algorithm>
#include <iostream>
#include <vector>
int main(){
    std::vector<int> v{9,2,7,2,5,1,8,3};
    std::stable_sort(v.begin(),v.end());
    std::cout<<"sorted:"; for(int x:v) std::cout<<' '<<x;
    std::cout<<"\nmedian="<<v[v.size()/2]<<" sorted? "<<std::boolalpha<<std::is_sorted(v.begin(),v.end())<<'\n';
    std::vector<int> scores{7,2,9,1,6,3};
    std::nth_element(scores.begin(),scores.begin()+2,scores.end());
    std::cout<<"third-smallest="<<scores[2]<<'\n';
}
