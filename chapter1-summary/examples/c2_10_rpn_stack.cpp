#include <iostream>
#include <map>
#include <sstream>
#include <stack>
#include <stdexcept>
#include <string>

int main() {
    std::istringstream input{"3 2 1 + * 2 /"};
    std::map<std::string, double(*)(double,double)> ops{
        {"+", [](double a,double b){return a+b;}}, {"-", [](double a,double b){return a-b;}},
        {"*", [](double a,double b){return a*b;}}, {"/", [](double a,double b){return a/b;}}
    };
    std::stack<double> st;
    std::string token;
    while (input >> token) {
        if (ops.count(token)) {
            if (st.size() < 2) throw std::runtime_error("missing operand");
            const double rhs=st.top(); st.pop(); const double lhs=st.top(); st.pop();
            st.push(ops.at(token)(lhs,rhs));
        } else st.push(std::stod(token));
    }
    if (st.size()!=1) throw std::runtime_error("invalid expression");
    std::cout << st.top() << '\n';
}
