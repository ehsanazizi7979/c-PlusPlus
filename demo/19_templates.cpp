// Demo 19: Writing Generic Code with Templates (Chapter 12)
// The chapter's arc made runnable: a Grid<T> class template with non-type
// parameters and defaults, a member function template for cross-type copying,
// a function template with a concept-constrained overload, and a custom
// concept used with type-constrained auto.
#include <iostream>
#include <optional>
#include <string>
#include <vector>

// --- Custom concept + type-constrained auto ---
template <typename T>
concept Incrementable = requires(T x) { x++; ++x; };

// --- Class template with type + non-type parameters and defaults ---
template <typename T = int, std::size_t WIDTH = 3, std::size_t HEIGHT = 2>
class Grid {
public:
    Grid() = default;

    // Member function template: convert from a Grid of another element type
    template <typename E>
    Grid(const Grid<E, WIDTH, HEIGHT>& src)
    {
        for (std::size_t y{0}; y < HEIGHT; ++y) {
            for (std::size_t x{0}; x < WIDTH; ++x) {
                auto& cell { src.at(x, y) };
                if (cell) m_cells[x][y] = static_cast<T>(*cell);
            }
        }
    }

    std::optional<T>& at(std::size_t x, std::size_t y) { return m_cells[x][y]; }
    const std::optional<T>& at(std::size_t x, std::size_t y) const { return m_cells[x][y]; }

    void print() const
    {
        std::cout << "Grid<" << WIDTH << "x" << HEIGHT << ">:";
        for (std::size_t y{0}; y < HEIGHT; ++y) {
            for (std::size_t x{0}; x < WIDTH; ++x) {
                if (m_cells[x][y]) std::cout << " [" << *m_cells[x][y] << "]";
                else std::cout << " [.]";
            }
        }
        std::cout << "\n";
    }

private:
    std::optional<T> m_cells[WIDTH][HEIGHT] {};
};

// --- Function template + concept-constrained overload ---
template <typename T>
std::optional<std::size_t> Find(const T& value, const std::vector<T>& arr)
{
    for (std::size_t i{0}; i < arr.size(); ++i) {
        if (arr[i] == value) return i;
    }
    return {};
}

template <typename T> requires std::integral<T>
std::optional<std::size_t> Find(T value, const std::vector<std::string>& arr)
{
    // constrained overload: find the string form of an integral value
    return Find(std::to_string(value), arr);
}

int main()
{
    // Class template: explicit types + defaults + selective instantiation
    Grid<int> myIntGrid;
    myIntGrid.at(0, 0) = 10;
    myIntGrid.at(2, 1) = 42;
    myIntGrid.print();

    Grid<double, 3, 2> myDoubleGrid { myIntGrid };   // member function template conversion
    myDoubleGrid.at(1, 0) = 2.5;
    myDoubleGrid.print();

    Grid<> defaulted;                                 // all defaults: Grid<int, 3, 2>
    defaulted.at(1, 1) = 7;
    defaulted.print();

    // Function template: deduction and explicit types
    std::vector<int> numbers { 1, 2, 3, 4 };
    auto res { Find(3, numbers) };
    std::cout << "Find(3, numbers) -> " << (res ? std::to_string(*res) : "Not found") << "\n";

    // Concept-constrained overload + type-constrained auto
    std::vector<std::string> words { "one", "2", "three" };
    auto res2 { Find(2, words) };
    std::cout << "Find(2, words) -> " << (res2 ? std::to_string(*res2) : "Not found") << "\n";

    Incrementable auto counter { 0 };                 // type-constrained auto
    for (int i{0}; i < 3; ++i) ++counter;
    std::cout << "Incrementable counter after 3 increments: " << counter << "\n";
    return 0;
}
