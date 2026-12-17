#include <iostream>
#include <memory>
struct Session{int id;};
void inspect(const std::weak_ptr<Session>& weak){if(auto live=weak.lock())std::cout<<"session "<<live->id<<" alive\n";else std::cout<<"session expired\n";}
int main(){std::weak_ptr<Session> observer;{auto session=std::make_shared<Session>(Session{7});observer=session;inspect(observer);}inspect(observer);}
