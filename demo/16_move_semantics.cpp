// Demo 16: Move Semantics (Chapter 9)
// A minimal Spreadsheet with a dynamic 2D grid that logs every special member
// call. Temporaries are MOVED (shallow hand-off of the pointer), never copied.
#include <iostream>
#include <utility>
#include <vector>

class Spreadsheet {
public:
    Spreadsheet(std::size_t width, std::size_t height, const char* tag)
        : m_width{width}, m_height{height}, m_tag{tag}, m_id{++s_serial}
    {
        m_cells = new double*[m_width];
        for (std::size_t i{0}; i < m_width; ++i) {
            m_cells[i] = new double[m_height] {};
        }
        std::cout << "Normal constructor (" << m_id << ") [" << m_tag << "]\n";
    }

    Spreadsheet(const Spreadsheet& src)
        : m_width{src.m_width}, m_height{src.m_height}, m_tag{src.m_tag}, m_id{++s_serial}
    {
        m_cells = new double*[m_width];
        for (std::size_t i{0}; i < m_width; ++i) {
            m_cells[i] = new double[m_height] {};
            for (std::size_t j{0}; j < m_height; ++j) m_cells[i][j] = src.m_cells[i][j];
        }
        std::cout << "Copy constructor (" << m_id << ") from (" << src.m_id << ")\n";
    }

    Spreadsheet(Spreadsheet&& src) noexcept
        : m_width{src.m_width}, m_height{src.m_height}, m_tag{src.m_tag}, m_id{++s_serial}
    {
        m_cells = src.m_cells;               // shallow hand-off
        src.m_cells = nullptr;               // source reset to empty
        src.m_width = src.m_height = 0;
        src.m_tag = nullptr;
        std::cout << "Move constructor (" << m_id << ") from (" << src.m_id << ")\n";
    }

    Spreadsheet& operator=(Spreadsheet&& rhs) noexcept
    {
        if (this != &rhs) {
            cleanup();
            m_width = rhs.m_width; m_height = rhs.m_height; m_tag = rhs.m_tag;
            m_cells = rhs.m_cells;
            rhs.m_cells = nullptr; rhs.m_width = rhs.m_height = 0; rhs.m_tag = nullptr;
        }
        std::cout << "Move assignment (" << m_id << ") from (" << rhs.m_id << ")\n";
        return *this;
    }

    ~Spreadsheet()
    {
        cleanup();
        std::cout << "Destructor (" << m_id << ") [" << (m_tag ? m_tag : "") << "]\n";
    }

private:
    void cleanup() noexcept
    {
        if (m_cells) {
            for (std::size_t i{0}; i < m_width; ++i) delete[] m_cells[i];
            delete[] m_cells;
            m_cells = nullptr;
        }
    }
    std::size_t m_width{0}, m_height{0};
    double** m_cells{nullptr};
    const char* m_tag{nullptr};
    int m_id{0};
    static inline int s_serial{0};
};

int main()
{
    std::cout << "Iteration 0\n";
    Spreadsheet s1{4, 3, "s1"};              // normal ctor
    Spreadsheet s2{std::move(s1)};           // move constructor via std::move()

    std::cout << "\nIteration 1\n";
    std::vector<Spreadsheet> vec;
    vec.push_back(Spreadsheet{2, 2, "vec"}); // temporary moved into the vector
    vec.push_back(Spreadsheet{3, 3, "vec2"});// growth moves the first element

    std::cout << "\nIteration 2\n";
    Spreadsheet other{2, 2, "other"};
    other = std::move(s2);                   // move assignment

    std::cout << "\nEnd of main\n";
    return 0;
}
