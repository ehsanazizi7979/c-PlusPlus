#include <iostream>
#include <random>
int main(){std::mt19937 mersenne{123};std::minstd_rand linear{123};std::uniform_int_distribution<int> dice{1,6};std::cout<<"mt19937: ";for(int i=0;i<8;++i)std::cout<<dice(mersenne)<<' ';std::cout<<"\nminstd:  ";for(int i=0;i<8;++i)std::cout<<dice(linear)<<' ';std::cout<<'\n';}
