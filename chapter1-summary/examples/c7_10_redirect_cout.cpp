#include <fstream>
#include <iostream>
#include <streambuf>
#include <stdexcept>
class redirect_cout{
    std::ofstream file_;std::streambuf* old_;
public:
    explicit redirect_cout(const char* path):file_(path),old_(nullptr){if(!file_)throw std::runtime_error("cannot open output file");old_=std::cout.rdbuf(file_.rdbuf());}
    redirect_cout(const redirect_cout&)=delete;redirect_cout& operator=(const redirect_cout&)=delete;
    ~redirect_cout(){std::cout.rdbuf(old_);}
};
int main(){std::cout<<"console before\n";{redirect_cout redirect{"chapter7-output.txt"};std::cout<<"redirected to a file\n";}std::cout<<"console restored\n";}
