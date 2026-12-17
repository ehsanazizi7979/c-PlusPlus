#include <iostream>
#include <sstream>
#include <string>
#include <vector>
struct Person{std::string first,last;int age;};
int main(){
    std::istringstream input{"Ada Lovelace 36\nGrace Hopper 85\n"};
    std::vector<Person> people;Person p;
    while(input>>p.first>>p.last>>p.age)people.push_back(p);
    for(const auto& x:people)std::cout<<x.first<<' '<<x.last<<" ("<<x.age<<")\n";
}
