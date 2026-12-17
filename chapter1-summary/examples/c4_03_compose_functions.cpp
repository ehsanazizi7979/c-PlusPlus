#include <iostream>
#include <string>
#include <utility>
template<class F, class G>
auto compose(F f, G g) {
    return [f=std::move(f),g=std::move(g)](auto&&... args) {
        return f(g(std::forward<decltype(args)>(args)...));
    };
}
int main() {
    auto add1=[](int x){return x+1;};
    auto square=[](int x){return x*x;};
    auto describe=[](int x){return std::string{"result="}+std::to_string(x);};
    auto pipeline=compose(describe,compose(square,add1));
    std::cout << pipeline(4) << '\n';
}
