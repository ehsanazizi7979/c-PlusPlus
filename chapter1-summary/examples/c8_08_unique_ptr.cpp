#include <iostream>
#include <memory>
#include <string>
struct Widget{std::string name;explicit Widget(std::string n):name(std::move(n)){std::cout<<"create "<<name<<'\n';}~Widget(){std::cout<<"destroy "<<name<<'\n';}};
int main(){auto widget=std::make_unique<Widget>("unique owner");std::unique_ptr<int[]> numbers=std::make_unique<int[]>(3);numbers[0]=10;numbers[1]=20;numbers[2]=30;for(int x=0;x<3;++x)std::cout<<numbers[x]<<' ';std::cout<<'\n';}
