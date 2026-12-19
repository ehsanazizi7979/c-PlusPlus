// Demo 17: Inheritance and Polymorphism (Chapter 10)
// The polymorphic SpreadsheetCell hierarchy: an abstract base class with
// sibling StringSpreadsheetCell and DoubleSpreadsheetCell, processed
// uniformly through base-class pointers in a heterogeneous vector.
#include <iostream>
#include <memory>
#include <optional>
#include <string>
#include <string_view>
#include <vector>

class SpreadsheetCell {
public:
    virtual ~SpreadsheetCell() = default;
    virtual void set(std::string_view value) = 0;   // pure virtual -> abstract
    virtual std::string getString() const = 0;
};

class StringSpreadsheetCell : public SpreadsheetCell {
public:
    void set(std::string_view value) override { m_value = value; }
    std::string getString() const override { return m_value.value_or(""); }
private:
    std::optional<std::string> m_value;
};

class DoubleSpreadsheetCell : public SpreadsheetCell {
public:
    void set(std::string_view value) override { m_value = stringToDouble(value); }
    void set(double value) { m_value = value; }
    std::string getString() const override
    {
        return m_value.has_value() ? std::to_string(m_value.value()).substr(0, 4) : "";
    }
private:
    static double stringToDouble(std::string_view value)
    {
        try { return std::stod(std::string { value }); } catch (...) { return 0; }
    }
    std::optional<double> m_value;
};

void showAll(const std::vector<std::unique_ptr<SpreadsheetCell>>& cells)
{
    std::cout << "Vector: [";
    for (std::size_t i{0}; i < cells.size(); ++i) {
        std::cout << cells[i]->getString() << (i + 1 < cells.size() ? "," : "");
    }
    std::cout << "]\n";
}

int main()
{
    // SpreadsheetCell cell;              // Error! Attempts creating an abstract class.
    std::vector<std::unique_ptr<SpreadsheetCell>> cellArray;
    cellArray.push_back(std::make_unique<StringSpreadsheetCell>());
    cellArray.push_back(std::make_unique<DoubleSpreadsheetCell>());
    cellArray.push_back(std::make_unique<StringSpreadsheetCell>());

    cellArray[0]->set("hello");            // StringSpreadsheetCell::set
    cellArray[1]->set("10");               // DoubleSpreadsheetCell::set (parses)
    cellArray[2]->set("18");               // StringSpreadsheetCell::set

    std::cout << "Before polymorphic set:\n";
    showAll(cellArray);

    for (auto& cell : cellArray) {         // one loop, mixed actual types
        cell->set("42");
    }
    std::cout << "After polymorphic set(\"42\"):\n";
    showAll(cellArray);

    // Virtual destructor proof: derived objects die cleanly through base pointers.
    std::cout << "Releasing vector...\n";
    cellArray.clear();
    std::cout << "Done.\n";
    return 0;
}
