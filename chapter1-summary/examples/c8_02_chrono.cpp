#include <chrono>
#include <ctime>
#include <iostream>
int main(){
    using namespace std::chrono;
    const auto start=steady_clock::now();const auto deadline=start+2s;
    const auto remain=deadline-steady_clock::now();
    const auto now=system_clock::now();const auto tomorrow=now+24h;
    const auto t=system_clock::to_time_t(tomorrow);
    std::cout<<"time left: "<<duration_cast<milliseconds>(remain).count()<<" ms\n";
    std::cout<<"tomorrow timestamp: "<<static_cast<long long>(t)<<'\n';
}
