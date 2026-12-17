#include <algorithm>
#include <iostream>
#include <numeric>
#include <random>
#include <vector>
int main(){
    std::vector<int> population(30); std::iota(population.begin(),population.end(),1);
    std::vector<int> sample; sample.reserve(6);
    std::mt19937 rng{12345};
    std::sample(population.begin(),population.end(),std::back_inserter(sample),6,rng);
    for(int x:sample)std::cout<<x<<' ';
    std::cout<<'\n';
}
