#include <iostream>
#include <mutex>
#include <shared_mutex>
#include <string>
class Settings{
    mutable std::shared_mutex mutex_;std::string value_{"initial"};
public:
    std::string read()const{std::shared_lock lock{mutex_};return value_;}
    void write(std::string v){std::unique_lock lock{mutex_};value_=std::move(v);}
};
int main(){Settings settings;std::cout<<settings.read()<<'\n';settings.write("updated safely");std::cout<<settings.read()<<'\n';}
