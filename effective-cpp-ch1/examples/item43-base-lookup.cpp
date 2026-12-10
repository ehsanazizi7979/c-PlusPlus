// Item 43 - Know how templates use base-class names (they don't, by default).
#include <iostream>
#include <string>

struct MsgInfo { std::string text; };

class CompanyA {
public:
    void sendCleartext(const std::string& m) { std::cout << "    A cleartext: " << m << "\n"; }
    void sendEncrypted(const std::string& m) { std::cout << "    A encrypted: " << m << "\n"; }
};
class CompanyZ {                    // encrypted only
public:
    void sendEncrypted(const std::string& m) { std::cout << "    Z encrypted: " << m << "\n"; }
};

template<typename Company>
class MsgSender {
public:
    void sendClear(const MsgInfo& info)    { Company c; c.sendCleartext(info.text); }
    void sendSecret(const MsgInfo& info)   { Company c; c.sendEncrypted(info.text); }
};
template<>                          // total specialization: NO sendClear for Z
class MsgSender<CompanyZ> {
public:
    void sendSecret(const MsgInfo& info)   { CompanyZ c; c.sendEncrypted(info.text); }
};

template<typename Company>          // fix 1: this-> prefix
class LogThis : public MsgSender<Company> {
public:
    void sendClearMsg(const MsgInfo& i) {
        std::cout << "    [log] before\n";
        this->sendClear(i);         // promises the name is inherited
        std::cout << "    [log] after\n";
    }
};
template<typename Company>          // fix 2: using declaration
class LogUsing : public MsgSender<Company> {
public:
    using MsgSender<Company>::sendClear;
    void sendClearMsg(const MsgInfo& i) {
        std::cout << "    [log] before\n";
        sendClear(i);
        std::cout << "    [log] after\n";
    }
};
template<typename Company>          // fix 3: explicit qualification (kills virtual binding)
class LogQual : public MsgSender<Company> {
public:
    void sendClearMsg(const MsgInfo& i) {
        std::cout << "    [log] before\n";
        MsgSender<Company>::sendClear(i);
        std::cout << "    [log] after\n";
    }
};

int main() {
    MsgInfo info{"hello"};
    std::cout << "unqualified sendClear(info) inside a derived template would NOT\n"
                 "compile: base templates may be specialized (MsgSender<CompanyZ>\n"
                 "has no sendClear), so compilers refuse to look in them.\n";
    std::cout << "three ways to restart inheritance:\n";
    LogThis<CompanyA>().sendClearMsg(info);
    LogUsing<CompanyA>().sendClearMsg(info);
    LogQual<CompanyA>().sendClearMsg(info);
    std::cout << "the promise is checked later: LogThis<CompanyZ> would fail at\n"
                 "instantiation — C++ prefers early diagnosis of the definition.\n";
}
