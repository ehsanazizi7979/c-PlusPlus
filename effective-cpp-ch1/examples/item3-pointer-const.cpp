// Item 3 - const left of * => pointee constant; right of * => pointer constant.
#include <iostream>
#include <vector>

int main() {
    char greeting[] = "Hello";

    char *p1 = greeting;               // non-const pointer, non-const data
    const char *p2 = greeting;         // non-const pointer, const data
    char * const p3 = greeting;        // const pointer, non-const data
    const char * const p4 = greeting;  // const pointer, const data

    *p1 = 'h';                         // ok
    // *p2 = 'h';                      // error: pointee is const
    p2 = p1;                           // ok: the pointer itself may move
    // p3 = p1;                        // error: pointer is const
    *p3 = 'H';                         // ok: pointee is not const
    // p4 = p1;  *p4 = 'x';            // both errors
    (void)p4;

    std::vector<int> vec{1, 2, 3};
    const std::vector<int>::iterator iter = vec.begin();  // like T* const
    *iter = 10;                                           // ok: pointee changes
    // ++iter;                                            // error: iter is const

    std::vector<int>::const_iterator cIter = vec.begin(); // like const T*
    // *cIter = 10;                                       // error: pointee const
    ++cIter;                                              // ok: iterator moves

    std::cout << greeting << " | vec[0]=" << vec[0]
              << " | *cIter=" << *cIter << "\n";
}
