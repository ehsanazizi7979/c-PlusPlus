#include <array>
#include <iostream>
#include <thread>
int main(){std::array<int,3> results{};std::array<std::thread,3> workers;
    for(int i=0;i<3;++i)workers[static_cast<std::size_t>(i)]=std::thread([&,i]{results[static_cast<std::size_t>(i)]=(i+1)*(i+1);});
    for(auto& t:workers)t.join();
    for(int x:results) std::cout<<x<<' ';
    std::cout<<'\n';
}
