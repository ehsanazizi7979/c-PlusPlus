#include <iostream>
#include <mutex>
#include <thread>
#include <vector>
std::once_flag init_flag;int resource=0;
void initialize(){std::call_once(init_flag,[]{resource=42;std::cout<<"initialized once\n";});}
int main(){std::vector<std::thread> workers;for(int i=0;i<6;++i)workers.emplace_back(initialize);for(auto& t:workers)t.join();std::cout<<"resource="<<resource<<'\n';}
