#include <algorithm>
#include <iostream>
#include <string>
#include <vector>
template<class P,class Q>
auto both(P p,Q q){return [p=std::move(p),q=std::move(q)](const auto& x){return p(x)&&q(x);};}
int main(){
    const auto starts_a=[](const std::string& s){return !s.empty()&&s.front()=='a';};
    const auto ends_b=[](const std::string& s){return !s.empty()&&s.back()=='b';};
    const auto accepted=both(starts_a,ends_b);
    std::vector<std::string> words{"ab","axxxb","apple","bob",""};
    for(const auto& w:words) if(accepted(w)) std::cout<<w<<' ';
    std::cout<<'\n';
}
