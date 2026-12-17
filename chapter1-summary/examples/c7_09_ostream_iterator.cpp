#include <algorithm>
#include <iostream>
#include <iterator>
#include <string>
#include <vector>
template<class It> void print_range(It first,It last){std::copy(first,last,std::ostream_iterator<typename std::iterator_traits<It>::value_type>{std::cout," | "});std::cout<<'\n';}
int main(){std::vector<int> nums{2,4,6};std::vector<std::string> words{"stream","iterator"};print_range(nums.begin(),nums.end());print_range(words.begin(),words.end());}
