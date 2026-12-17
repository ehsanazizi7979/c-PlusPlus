#include <iostream>
#include <queue>
#include <string>
#include <vector>

struct Task { int priority; std::string name; };
struct LowerPriorityFirst {
    bool operator()(const Task& a, const Task& b) const {
        return a.priority < b.priority; // top() has greatest priority
    }
};
int main() {
    std::priority_queue<Task, std::vector<Task>, LowerPriorityFirst> todo;
    todo.push({2, "read"}); todo.push({9, "submit assignment"}); todo.push({5, "reply to email"});
    while (!todo.empty()) {
        const auto& t=todo.top();
        std::cout << t.priority << " : " << t.name << '\n';
        todo.pop();
    }
}
