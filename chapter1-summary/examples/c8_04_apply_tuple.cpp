#include <iostream>
#include <string>
#include <tuple>
void print_student(int id,const std::string& name,double grade){std::cout<<id<<": "<<name<<" ("<<grade<<")\n";}
int main(){const auto student=std::make_tuple(17,std::string{"Ada"},98.5);std::apply(print_student,student);}
