#include <condition_variable>
#include <iostream>
#include <mutex>
#include <queue>
#include <thread>
int main(){std::mutex m;std::condition_variable cv;std::queue<int> q;bool done=false;
    std::thread consumer([&]{for(;;){std::unique_lock lock{m};cv.wait(lock,[&]{return !q.empty()||done;});if(q.empty()&&done)break;int value=q.front();q.pop();lock.unlock();std::cout<<"consume "<<value<<'\n';}});
    std::thread producer([&]{for(int i=0;i<5;++i){{std::lock_guard lock{m};q.push(i);}cv.notify_one();} {std::lock_guard lock{m};done=true;}cv.notify_one();});
    producer.join();consumer.join();
}
