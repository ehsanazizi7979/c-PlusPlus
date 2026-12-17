#include <iostream>
#include <string>
struct zero_sentinel {};
class cstr_iterator {
    const char* p_;
public:
    explicit cstr_iterator(const char* p):p_(p){}
    char operator*()const{return *p_;}
    cstr_iterator& operator++(){++p_;return *this;}
    friend bool operator!=(cstr_iterator it,zero_sentinel){return *it!='\0';}
};
struct cstr_range {
    const char* text;
    cstr_iterator begin()const{return cstr_iterator{text};}
    zero_sentinel end()const{return {};}
};
int main(){ for(char c:cstr_range{"C++17 sentinel"}) std::cout<<c; std::cout<<'\n'; }
