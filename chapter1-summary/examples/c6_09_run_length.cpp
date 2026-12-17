#include <charconv>
#include <iostream>
#include <string>
#include <system_error>
#include <utility>
#include <vector>
std::string compress(const std::string& in){
    std::string out;
    for(std::size_t i=0;i<in.size();){std::size_t j=i+1;while(j<in.size()&&in[j]==in[i])++j;
        out+=in[i];out+=':';out+=std::to_string(j-i);out+=';';i=j;}
    return out;
}
std::string decompress(const std::string& in){
    std::string out;
    for(std::size_t i=0;i<in.size();){char c=in[i++];if(i==in.size()||in[i++]!=':')throw std::runtime_error("bad encoding");
        const auto end=in.find(';',i);if(end==std::string::npos)throw std::runtime_error("missing separator");
        std::size_t count{};auto [ptr,ec]=std::from_chars(in.data()+i,in.data()+end,count);
        if(ec!=std::errc{}||ptr!=in.data()+end||count>1000000)throw std::runtime_error("bad or excessive run length");
        out.append(count,c);i=end+1;}
    return out;
}
int main(){const std::string text="aaabbbbbccdddddd";const auto packed=compress(text);std::cout<<packed<<'\n'<<decompress(packed)<<'\n';}
