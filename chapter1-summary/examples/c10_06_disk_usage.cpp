#include <filesystem>
#include <iomanip>
#include <iostream>
int main(int argc,char** argv){namespace fs=std::filesystem;const fs::path root=argc>1?argv[1]:fs::current_path();std::uintmax_t total=0;std::error_code ec;
    for(fs::recursive_directory_iterator it(root,fs::directory_options::skip_permission_denied,ec),end;!ec&&it!=end;it.increment(ec)){std::error_code e;if(it->is_regular_file(e)&&!e){auto n=it->file_size(e);if(!e)total+=n;}}
    if(ec){std::cerr<<ec.message()<<'\n';return 1;}std::cout<<"regular file bytes: "<<total<<" (~"<<std::fixed<<std::setprecision(2)<<total/1048576.0<<" MiB)\n";
}
