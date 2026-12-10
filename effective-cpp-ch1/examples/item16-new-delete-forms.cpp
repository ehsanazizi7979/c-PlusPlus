// Item 16 - Use the same form in corresponding uses of new and delete.
#include <iostream>
#include <string>

struct Tracked {
    static int dtors;
    Tracked() = default;
    ~Tracked() { ++dtors; }
};
int Tracked::dtors = 0;

typedef std::string AddressLines[4];   // array typedef: hides the [] in new!

int main() {
    std::cout << "single object: new / delete\n";
    Tracked* one = new Tracked;
    delete one;                        // exactly one destructor
    std::cout << "    destructors run: " << Tracked::dtors << "\n";

    std::cout << "array: new[] / delete[]\n";
    Tracked::dtors = 0;
    Tracked* many = new Tracked[3];
    delete[] many;                     // all three destructors
    std::cout << "    destructors run: " << Tracked::dtors << "\n";

    std::cout << "typedef'd array: 'new AddressLines' still needs delete[]\n";
    std::string* pal = new AddressLines;   // returns string*, like new string[4]
    // delete pal;                        // UNDEFINED - scalar delete on an array
    delete[] pal;                           // fine
    std::cout << "    ok (and prefer vector<string>/string over array typedefs)\n";

    std::cout << "mismatched forms = undefined behavior: wrong destructor count,\n"
                 "wrong layout assumptions (arrays usually store n, singles don't).\n";
}
