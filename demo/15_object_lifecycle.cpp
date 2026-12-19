// demo/15_object_lifecycle.cpp — Chapter 8's object life cycle made observable:
// a SpreadsheetCell whose constructor, copy constructor, assignment operator, and
// destructor announce themselves, then the chapter's key distinctions: creation on
// stack and free store, reverse-order destruction, copy constructor vs operator=,
// and self-assignment protection.
#include <iostream>
#include <memory>
#include <string>

class SpreadsheetCell {
public:
    SpreadsheetCell() : m_value{0.0} {
        std::cout << "  [cell] default constructor\n";
    }
    explicit SpreadsheetCell(double initialValue) : m_value{initialValue} {
        std::cout << "  [cell] constructor(" << m_value << ")\n";
    }
    SpreadsheetCell(const SpreadsheetCell& src) : m_value{src.m_value} {
        std::cout << "  [cell] copy constructor from " << m_value << "\n";
    }
    SpreadsheetCell& operator=(const SpreadsheetCell& rhs) {
        std::cout << "  [cell] operator= from " << rhs.m_value << "\n";
        if (this == &rhs) {               // self-assignment guard (p. 342)
            std::cout << "  [cell]   self-assignment, nothing to do\n";
            return *this;
        }
        m_value = rhs.m_value;
        return *this;
    }
    ~SpreadsheetCell() {
        std::cout << "  [cell] destructor (" << m_value << ")\n";
    }
    void setValue(double value) { m_value = value; }
    double getValue() const { return m_value; }
private:
    double m_value;
};

int main() {
    std::cout << "Stack objects (destroyed in reverse order):\n";
    SpreadsheetCell myCell { 5 };
    {
        SpreadsheetCell innerCell { 6 };
        std::cout << "  inner cell value: " << innerCell.getValue() << "\n";
    } // innerCell destroyed here
    std::cout << "Block ended; myCell survives: " << myCell.getValue() << "\n";

    std::cout << "\nCopy constructor vs assignment (p. 343):\n";
    SpreadsheetCell anotherCell { myCell };        // declaration -> copy constructor
    SpreadsheetCell aThirdCell = myCell;           // still a declaration -> copy constructor!
    anotherCell = myCell;                          // existing object -> operator=
    aThirdCell = aThirdCell;                       // self-assignment is handled

    std::cout << "\nFree store with a smart pointer (automatic destruction):\n";
    {
        auto smartCellp = std::make_unique<SpreadsheetCell>(3.7);
        std::cout << "  smart cell value: " << smartCellp->getValue() << "\n";
    } // destroyed automatically -- no delete anywhere

    std::cout << "\nEnd of main; stack objects go out of scope next.\n";
    return 0;
}
