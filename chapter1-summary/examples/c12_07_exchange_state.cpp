#include <iostream>
#include <string>
#include <utility>

class Session {
    std::string active_user_;
public:
    explicit Session(std::string user) : active_user_(std::move(user)) {}
    std::string close() { return std::exchange(active_user_, {}); }
    bool active() const { return !active_user_.empty(); }
};

int main() {
    Session session{"Ada"};
    std::cout << "active before close: " << std::boolalpha << session.active() << '\n';
    const auto user = session.close();
    std::cout << "closed session for " << user << "; active now: " << session.active() << '\n';
}
