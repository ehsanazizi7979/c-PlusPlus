#include <iostream>
#include <memory>
struct LegacyHandle{int id;};
LegacyHandle* legacy_create(int id){std::cout<<"legacy create "<<id<<'\n';return new LegacyHandle{id};}
void legacy_destroy(LegacyHandle* p){std::cout<<"legacy destroy "<<p->id<<'\n';delete p;}
int main(){using owner=std::unique_ptr<LegacyHandle,decltype(&legacy_destroy)>;owner h{legacy_create(12),&legacy_destroy};std::cout<<"managed handle="<<h->id<<'\n';}
