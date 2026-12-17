#include <iostream>
#include <memory>
#include <string>
struct Item{std::string name;explicit Item(std::string s):name(std::move(s)){std::cout<<"create "<<name<<'\n';}~Item(){std::cout<<"destroy "<<name<<'\n';}};
int main(){auto first=std::make_shared<Item>("shared");{auto second=first;std::cout<<"owners="<<first.use_count()<<" / "<<second->name<<'\n';}std::cout<<"owners="<<first.use_count()<<'\n';}
