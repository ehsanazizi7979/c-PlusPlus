#include <iostream>
#include <mutex>
#include <thread>
#include <vector>
int main(){std::mutex output_mutex;std::vector<std::thread> threads;
    for(int id=0;id<4;++id)threads.emplace_back([&,id]{for(int n=0;n<3;++n){std::lock_guard lock{output_mutex};std::cout<<"worker "<<id<<" line "<<n<<'\n';}});
    for(auto& t:threads)t.join();
}
