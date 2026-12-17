#include <cctype>
#include <iostream>
#include <string>
struct ci_traits:std::char_traits<char>{
    static char lower(char c){return static_cast<char>(std::tolower(static_cast<unsigned char>(c)));}
    static bool eq(char a,char b){return lower(a)==lower(b);}
    static bool lt(char a,char b){return lower(a)<lower(b);}
    static int compare(const char* a,const char* b,std::size_t n){for(std::size_t i=0;i<n;++i){if(!eq(a[i],b[i]))return lt(a[i],b[i])?-1:1;}return 0;}
    static const char* find(const char* p,std::size_t n,const char& ch){for(std::size_t i=0;i<n;++i)if(eq(p[i],ch))return p+i;return nullptr;}
};
using ci_string=std::basic_string<char,ci_traits>;
int main(){ci_string a{"MaGiC"},b{"magic"};std::cout<<std::boolalpha<<(a==b)<<' '<<(a<b)<<'\n';}
