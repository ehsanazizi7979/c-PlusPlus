#include <filesystem>
#include <iostream>
int main(){namespace fs=std::filesystem;const auto here=fs::current_path();const fs::path relative{"."};std::error_code ec;auto result=fs::weakly_canonical(here/relative,ec);if(ec){std::cerr<<ec.message()<<'\n';return 1;}std::cout<<"current: "<<here<<"\nresolved: "<<result<<'\n';}
