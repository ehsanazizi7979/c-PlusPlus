#include <charconv>
#include <iostream>
#include <optional>
#include <string_view>
std::optional<int> parse_int(std::string_view s){int value{};auto [end,ec]=std::from_chars(s.data(),s.data()+s.size(),value);if(ec!=std::errc{}||end!=s.data()+s.size())return std::nullopt;return value;}
std::optional<int> safe_sum(std::optional<int> a,std::optional<int> b){if(a&&b)return *a+*b;return std::nullopt;}
int main(){auto a=parse_int("40"),b=parse_int("2"),bad=parse_int("oops");if(auto total=safe_sum(a,b))std::cout<<*total<<'\n';std::cout<<"bad input? "<<std::boolalpha<<!bad<<"; missing sum? "<<!safe_sum(a,bad)<<'\n';}
