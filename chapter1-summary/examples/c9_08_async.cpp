#include <future>
#include <iostream>
#include <numeric>
#include <vector>
int main(){std::vector<int> data(10000);std::iota(data.begin(),data.end(),1);
    auto task=std::async(std::launch::async,[&data]{return std::accumulate(data.begin(),data.end(),0LL);});
    std::cout<<"main keeps working; sum="<<task.get()<<'\n';
}
