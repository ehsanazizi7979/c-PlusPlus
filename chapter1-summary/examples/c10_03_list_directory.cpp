#include <algorithm>
#include <filesystem>
#include <iostream>
#include <string>
#include <vector>
int main(int argc,char** argv){namespace fs=std::filesystem;const fs::path dir=argc>1?argv[1]:fs::current_path();std::error_code ec;std::vector<std::string> names;
    for(fs::directory_iterator it(dir,ec),end;!ec&&it!=end;it.increment(ec))names.push_back(it->path().filename().string());
    if(ec){std::cerr<<"cannot list "<<dir<<": "<<ec.message()<<'\n';return 1;}std::sort(names.begin(),names.end());for(const auto& n:names)std::cout<<n<<'\n';
}
