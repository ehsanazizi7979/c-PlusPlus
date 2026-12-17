#include <iostream>
#include <random>
int main(){std::mt19937 rng{2026};std::uniform_int_distribution<int> die{1,6};std::bernoulli_distribution coin{0.75};std::normal_distribution<double> gaussian{0.0,1.0};std::cout<<"dice: ";for(int i=0;i<8;++i)std::cout<<die(rng)<<' ';std::cout<<"\ncoin: ";for(int i=0;i<8;++i)std::cout<<(coin(rng)?'H':'T');std::cout<<"\nnormal: ";for(int i=0;i<5;++i)std::cout<<gaussian(rng)<<' ';std::cout<<'\n';}
