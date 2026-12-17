#include <iostream>
#include <mutex>
#include <thread>
struct Account{int balance;std::mutex mutex;explicit Account(int value):balance(value){}};
void transfer(Account& from,Account& to,int amount){std::scoped_lock lock{from.mutex,to.mutex};from.balance-=amount;to.balance+=amount;}
int main(){Account a{100},b{100};std::thread t1{transfer,std::ref(a),std::ref(b),10};std::thread t2{transfer,std::ref(b),std::ref(a),20};t1.join();t2.join();std::cout<<a.balance<<' '<<b.balance<<'\n';}
