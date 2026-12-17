#include <chrono>
#include <iostream>
#include <thread>
int main(){using namespace std::chrono_literals;auto start=std::chrono::steady_clock::now();std::this_thread::sleep_for(2ms);std::this_thread::sleep_until(std::chrono::steady_clock::now()+2ms);auto elapsed=std::chrono::duration_cast<std::chrono::milliseconds>(std::chrono::steady_clock::now()-start);std::cout<<"slept about "<<elapsed.count()<<" ms\n";}
