#include <iostream>
#include <string>
#include <tuple>
template<class... Ts>void print_tuple(const std::tuple<Ts...>& t){std::apply([](const auto&... xs){((std::cout<<xs<<' '),...);},t);std::cout<<'\n';}
int main(){auto person=std::make_tuple(std::string{"Lin"},42);auto location=std::make_tuple(std::string{"Frankfurt"},50.11);auto record=std::tuple_cat(person,location);print_tuple(record);}
