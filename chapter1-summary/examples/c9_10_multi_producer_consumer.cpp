#include <condition_variable>
#include <iostream>
#include <mutex>
#include <queue>
#include <thread>
#include <vector>
int main(){std::mutex m,out;std::condition_variable cv;std::queue<int> q;bool done=false;int consumed=0;
    auto consume=[&]{for(;;){std::unique_lock lock{m};cv.wait(lock,[&]{return !q.empty()||done;});if(q.empty()&&done)break;int x=q.front();q.pop();++consumed;lock.unlock();std::lock_guard log{out};std::cout<<x<<' ';}};
    std::vector<std::thread> consumers;for(int i=0;i<2;++i)consumers.emplace_back(consume);
    std::vector<std::thread> producers;for(int p=0;p<3;++p)producers.emplace_back([&,p]{for(int i=0;i<4;++i){{std::lock_guard lock{m};q.push(p*10+i);}cv.notify_one();}});
    for(auto& t:producers) t.join();
    { std::lock_guard lock{m}; done=true; }
    cv.notify_all();
    for(auto& t:consumers) t.join();
    std::cout<<"\nitems="<<consumed<<'\n';
}
