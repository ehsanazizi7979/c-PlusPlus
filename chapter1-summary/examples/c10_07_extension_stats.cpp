#include <filesystem>
#include <iomanip>
#include <iostream>
#include <map>
#include <string>
#include <utility>
int main(int argc,char** argv){namespace fs=std::filesystem;const fs::path root=argc>1?argv[1]:fs::current_path();std::map<std::string,std::pair<std::size_t,std::uintmax_t>> stats;std::error_code ec;
    for(fs::recursive_directory_iterator it(root,fs::directory_options::skip_permission_denied,ec),end;!ec&&it!=end;it.increment(ec)){std::error_code e;if(!it->is_regular_file(e)||e)continue;auto ext=it->path().extension().string();auto size=it->file_size(e);if(!e){auto& x=stats[ext];++x.first;x.second+=size;}}
    if(ec){std::cerr<<ec.message()<<'\n';return 1;}for(const auto& [ext,values]:stats){const auto avg=values.first?values.second/values.first:0;std::cout<<(ext.empty()?"[no extension]":ext)<<": "<<values.first<<" files, avg "<<avg<<" bytes\n";}
}
