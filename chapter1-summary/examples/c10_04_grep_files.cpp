#include <filesystem>
#include <fstream>
#include <iostream>
#include <string>
int main(int argc,char** argv){namespace fs=std::filesystem;if(argc<3){std::cerr<<"usage: grep <directory> <text>\n";return 2;}const std::string needle=argv[2];std::error_code ec;
    for(fs::recursive_directory_iterator it(argv[1],fs::directory_options::skip_permission_denied,ec),end;!ec&&it!=end;it.increment(ec)){
        std::error_code type_ec;if(!it->is_regular_file(type_ec)||type_ec)continue;std::ifstream in(it->path());if(!in)continue;std::string line;std::size_t n=0;
        while(std::getline(in,line)){++n;if(line.find(needle)!=std::string::npos)std::cout<<it->path()<<':'<<n<<':'<<line<<'\n';}
    }
    if(ec){std::cerr<<ec.message()<<'\n';return 1;}
}
