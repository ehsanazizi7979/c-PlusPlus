// Ch.10 — new/delete, pointers to objects, self-containing linked list (pp. 458–473)
#include <iostream>
using namespace std;

struct Node {                        // a class holding a pointer to ITSELF
    int data;
    Node* next;                      // "self-containing class" (p. 473)
    Node(int d) : data(d), next(nullptr) {}
};

int main() {
    // build the chain — every node allocated with new (p. 459)
    Node* head = new Node(10);
    head->next = new Node(20);
    head->next->next = new Node(30);

    // traverse: follow the chain of pointers until nullptr (p. 469)
    cout << "list: ";
    for (Node* p = head; p != nullptr; p = p->next)
        cout << p->data << " -> ";
    cout << "null" << endl;

    // free every node — each new needs a matching delete (p. 461)
    while (head != nullptr) {
        Node* doomed = head;
        head = head->next;           // advance FIRST, then...
        delete doomed;               // ...destroy the old node
    }
    cout << "after delete loop: head is "
         << (head == nullptr ? "null" : "still set!") << endl;
    return 0;
}
