#include <iostream>
#include <numeric>
#include <utility>
#include <vector>
class zip_range {
    const std::vector<double>& a_;
    const std::vector<double>& b_;
public:
    struct iterator {
        std::vector<double>::const_iterator a,b;
        auto operator*()const{return std::pair<double,double>{*a,*b};}
        iterator& operator++(){++a;++b;return *this;}
        bool operator!=(const iterator& other)const{return a!=other.a && b!=other.b;}
    };
    zip_range(const std::vector<double>&a,const std::vector<double>&b):a_(a),b_(b){}
    iterator begin()const{return {a_.begin(),b_.begin()};}
    iterator end()const{return {a_.end(),b_.end()};}
};
int main(){
    std::vector<double> x{1,2,3}, y{4,5,6};
    double dot=0;
    for(auto [a,b]:zip_range{x,y}){std::cout<<a<<':'<<b<<' ';dot+=a*b;}
    std::cout<<"\ndot="<<dot<<'\n';
}
