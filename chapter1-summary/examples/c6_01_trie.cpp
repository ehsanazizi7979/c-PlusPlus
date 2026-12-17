#include <iostream>
#include <iterator>
#include <map>
#include <string>
#include <vector>
struct Trie {
    std::map<std::string,Trie> next;
    bool terminal=false;
    template<class It> void insert(It first,It last){if(first==last){terminal=true;return;}next[*first].insert(std::next(first),last);}
    void collect(std::vector<std::string>& path,std::vector<std::string>& out)const{
        if(terminal){std::string line;for(const auto& w:path){if(!line.empty())line+=' ';line+=w;}out.push_back(line);}
        for(const auto& [word,node]:next){path.push_back(word);node.collect(path,out);path.pop_back();}
    }
};
int main(){
    Trie t;
    const std::vector<std::vector<std::string>> sentences{{"hi","how","are","you"},{"hi","how","do","you","do"},{"hi","am","watching","a","movie"}};
    for(const auto& sentence:sentences) t.insert(sentence.begin(),sentence.end());
    std::vector<std::string> path, results;t.collect(path,results);
    for(const auto& s:results)std::cout<<s<<'\n';
}
