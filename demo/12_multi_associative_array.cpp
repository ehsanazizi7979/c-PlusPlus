// demo/12_multi_associative_array.cpp — the Chapter 5 worked example made runnable:
// an AssociativeArray (one value per key) vs a MultiAssociativeArray. The book walks
// through the is-a / has-a design question (Figures 5.5 and 5.6) and settles on has-a;
// this demo implements that design and replays the insurance example from page 239.
#include <iostream>
#include <map>
#include <string>
#include <vector>

// A (hypothetical) associative array: each key maps to a single value.
class AssociativeArray {
public:
    void insert(int key, const std::string& value) {
        m_values[key] = value;   // replaces any earlier value for the key
    }
    std::string get(int key) const {
        auto it = m_values.find(key);
        return it == m_values.end() ? std::string{} : it->second;
    }
    void print(std::ostream& out) const {
        out << "  KEYS    VALUES\n";
        for (const auto& [key, value] : m_values) {
            out << "  " << key << "     \u201c" << value << "\u201d [string]\n";
        }
    }
private:
    std::map<int, std::string> m_values;
};

// Figure 5.6 (the has-a design): MultiAssociativeArray is its own class that
// *contains* an associative array; behind the scenes every value is wrapped in
// a collection of strings. The interface honestly says getAll(), not get().
class MultiAssociativeArray {
public:
    void insert(int key, const std::string& value) {
        std::vector<std::string> collection = m_data.get(key);   // existing collection
        collection.push_back(value);                  // add to the collection
        m_data.insert(key, collection);               // put it back
    }
    std::vector<std::string> getAll(int key) const { return m_data.get(key); }
    void print(std::ostream& out) const {
        out << "  KEYS    VALUES\n";
        for (const auto& [key, values] : m_data.entries()) {
            out << "  " << key << "     {";
            for (size_t i = 0; i < values.size(); ++i) {
                out << (i ? ", " : "") << "\u201c" << values[i] << "\u201d";
            }
            out << "} [Collection]\n";
        }
    }
private:
    // The contained associative array stores collections as its values.
    class CollectionArray {
    public:
        void insert(int key, const std::vector<std::string>& value) { m_values[key] = value; }
        std::vector<std::string> get(int key) const {
            auto it = m_values.find(key);
            return it == m_values.end() ? std::vector<std::string>{} : it->second;
        }
        const std::map<int, std::vector<std::string>>& entries() const { return m_values; }
    private:
        std::map<int, std::vector<std::string>> m_values;
    };
    CollectionArray m_data;   // has-a relationship
};

int main() {
    std::cout << "A plain AssociativeArray: one value per key (p. 239)\n";
    AssociativeArray myArray;
    myArray.insert(14534, "Kleper, Scott");
    myArray.print(std::cout);
    std::cout << "  -- insert Marni under the same ID: Scott is overwritten --\n";
    myArray.insert(14534, "Kleper, Marni");
    myArray.print(std::cout);

    std::cout << "\nA MultiAssociativeArray (has-a, Figure 5.6): many values per key\n";
    MultiAssociativeArray family;
    family.insert(14534, "Kleper, Scott");
    std::cout << "  after inserting Scott:\n";
    family.print(std::cout);
    std::cout << "  -- insert Marni under the same ID: both are kept --\n";
    family.insert(14534, "Kleper, Marni");
    family.print(std::cout);

    std::cout << "\ngetAll(14534) returns " << family.getAll(14534).size()
              << " names for the family ID.\n";
    std::cout << "Note: is-a would break LSP here \u2014 insert() behaves differently,\n"
                 "so MultiAssociativeArray cannot substitute for AssociativeArray.\n";
    return 0;
}
