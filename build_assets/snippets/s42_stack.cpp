// s42_stack.cpp — Ch.14 §14.2 Class templates (Lafore pp. 690-701)
// A linked-list Stack class that works for ANY element type (p. 696).
#include <iostream>
#include <string>
using namespace std;

template <class T>               // the whole class is a recipe
class Stack {
private:
    struct Node {                // node inherits the T of its Stack
        T data;
        Node* next;
        Node(T d) : data(d), next(0) {}
    };
    Node* top;
    int size;
public:
    Stack() : top(0), size(0) {}
    ~Stack() { while (top) { Node* n = top->next; delete top; top = n; } }

    void push(T d) {            // "class name depends on context" (p. 694):
        Node* n = new Node(d);   // inside Stack<T>, Node means Stack<T>::Node
        n->next = top;
        top = n;
        size++;
    }
    T pop() {
        if (!top) { cout << "  (pop from empty stack)\n"; return T(); }
        T d = top->data;
        Node* n = top->next;
        delete top;
        top = n;
        size--;
        return d;
    }
    bool is_empty() const { return top == 0; }
    int count() const { return size; }
};

struct Student {
    string name;
    int grade;
    Student(string n = "?", int g = 0) : name(n), grade(g) {}
};

int main() {
    cout << "=== Stack<int> ===" << "\n";
    Stack<int> si;
    si.push(10); si.push(20); si.push(30);
    cout << "  count=" << si.count() << "  pop=" << si.pop() << "\n"; // 3, 30
    cout << "  pop=" << si.pop() << "  empty=" << si.is_empty() << "\n"; // 20, 0

    cout << "=== Stack<double> — same code, new type ===" << "\n";
    Stack<double> sd;
    sd.push(3.14); sd.push(2.718);
    cout << "  pop=" << sd.pop() << "\n";                 // 2.718

    cout << "=== Stack<Student> — user-defined type (p. 698) ===" << "\n";
    Stack<Student> ss;
    ss.push(Student("Alice", 91));
    ss.push(Student("Bob", 84));
    Student s = ss.pop();
    cout << "  popped " << s.name << " grade " << s.grade << "\n"; // Bob 84

    // three instantiations = three compiler-written classes
    return 0;
}
