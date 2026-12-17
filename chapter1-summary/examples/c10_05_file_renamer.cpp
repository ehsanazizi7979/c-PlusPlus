#include <filesystem>
#include <fstream>
#include <iostream>
#include <system_error>
int main(){namespace fs=std::filesystem;const auto dir=fs::temp_directory_path()/"cpp17_rename_demo";std::error_code ec;fs::remove_all(dir,ec);fs::create_directories(dir);{std::ofstream f(dir/"photo.jpeg");f<<"demo";}
    const auto from=dir/"photo.jpeg",to=dir/"photo.jpg";fs::rename(from,to,ec);if(ec){std::cerr<<ec.message()<<'\n';fs::remove_all(dir);return 1;}std::cout<<from.filename()<<" -> "<<to.filename()<<"\n";fs::remove_all(dir,ec);
}
