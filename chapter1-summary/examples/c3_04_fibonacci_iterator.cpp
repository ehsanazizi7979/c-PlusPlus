#include <iostream>
#include <iterator>
#include <numeric>
#include <vector>
class fib_iterator {
    unsigned long long a_, b_;
public:
    using iterator_category=std::input_iterator_tag;
    using value_type=unsigned long long;
    using difference_type=std::ptrdiff_t;
    using pointer=const value_type*;
    using reference=value_type;
    explicit fib_iterator(unsigned long long index=0):a_(0),b_(1){while(index--)++*this;}
    value_type operator*()const{return a_;}
    fib_iterator& operator++(){auto next=a_+b_;a_=b_;b_=next;return *this;}
    bool operator!=(const fib_iterator& other)const{return a_!=other.a_ || b_!=other.b_;}
};
struct fib_range {
    fib_iterator begin()const{return fib_iterator{0};}
    fib_iterator end()const{return fib_iterator{10};}
};
int main(){
    for(auto x:fib_range{}) std::cout<<x<<' ';
    std::cout<<'\n';
}
