#include <filesystem>
#include <iostream>
int main(){namespace fs=std::filesystem;const fs::path input{"docs/../src/./main.cpp"};std::cout<<"original: "<<input<<"\nnormalized: "<<input.lexically_normal()<<'\n';}
