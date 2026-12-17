#include <deque>
#include <iostream>
#include <iterator>
#include <numeric>
#include <sstream>
#include <vector>
int main(){
    std::istringstream input{"3 1 4 1 5 9"};
    std::vector<int> values{std::istream_iterator<int>{input},{}};
    std::deque<int> copy(values.begin(),values.end());
    std::cout<<"count="<<copy.size()<<" sum="<<std::accumulate(copy.begin(),copy.end(),0)<<'\n';
}
