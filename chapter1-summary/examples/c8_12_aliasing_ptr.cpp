#include <iostream>
#include <memory>
#include <string>
struct Person{std::string name;int age;};
int main(){auto person=std::make_shared<Person>(Person{"Ada",36});std::shared_ptr<std::string> name{person,&person->name};person.reset();std::cout<<*name<<" still alive; owners="<<name.use_count()<<'\n';}
