#include <algorithm>
#include <iostream>
#include <map>
#include <string>
#include <vector>
struct Trie {
    std::map<char,Trie> next; bool terminal=false;
    void insert(const std::string& s){if(s.empty()){terminal=true;return;}next[s[0]].insert(s.substr(1));}
    const Trie* find(const std::string& prefix)const{auto node=this;for(char c:prefix){auto it=node->next.find(c);if(it==node->next.end())return nullptr;node=&it->second;}return node;}
    void collect(std::string& word,std::vector<std::string>& out)const{if(terminal)out.push_back(word);for(const auto& [c,n]:next){word.push_back(c);n.collect(word,out);word.pop_back();}}
};
int main(){
    Trie t;for(const std::string s:{"hello","help","helium","hero","world","word"})t.insert(s);
    const std::string prefix="he";const auto* node=t.find(prefix);std::vector<std::string> out;std::string word=prefix;
    if(node)node->collect(word,out);
    for(const auto& s:out)std::cout<<s<<' ';
    std::cout<<'\n';
}
