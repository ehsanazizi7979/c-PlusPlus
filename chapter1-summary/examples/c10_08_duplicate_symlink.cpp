#include <filesystem>
#include <fstream>
#include <iostream>
#include <iterator>
#include <map>
#include <string>
int main(){namespace fs=std::filesystem;const auto dir=fs::temp_directory_path()/"cpp17_duplicate_demo";std::error_code ec;fs::remove_all(dir,ec);fs::create_directories(dir);{std::ofstream(dir/"original.txt")<<"same content\n";std::ofstream(dir/"copy.txt")<<"same content\n";}
    std::map<std::string,fs::path> first_by_content;std::size_t replaced=0;
    for(fs::directory_iterator it(dir,ec),end;!ec&&it!=end;it.increment(ec)){if(!it->is_regular_file())continue;std::ifstream in(it->path());std::string contents{std::istreambuf_iterator<char>{in},{}};auto [pos,inserted]=first_by_content.emplace(contents,it->path());if(!inserted){const auto duplicate=it->path();fs::remove(duplicate,ec);if(ec)break;fs::create_symlink(pos->second,duplicate,ec);if(ec)break;++replaced;}}
    if(ec){std::cerr<<ec.message()<<'\n';fs::remove_all(dir);return 1;}std::cout<<"duplicates replaced by symlink: "<<replaced<<'\n';fs::remove_all(dir,ec);
}
