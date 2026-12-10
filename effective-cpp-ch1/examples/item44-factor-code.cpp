// Item 44 - Factor parameter-independent code out of templates.
#include <cstddef>
#include <iostream>
#include <vector>

template<typename T>
class SquareMatrixBase {            // depends on T only, NOT on the size
protected:
    SquareMatrixBase(std::size_t n, T* mem) : size_(n), pData_(mem) {}
    void setDataPtr(T* mem) { pData_ = mem; }
    void invert(std::size_t n) {    // ONE shared, non-inline implementation
        std::cout << "    SquareMatrixBase::invert(size=" << n
                  << ") — shared code, called from every size\n";
        for (std::size_t i = 0; i < n; ++i) pData_[i * n + i] = T(1);  // toy "inverse"
    }
private:
    std::size_t size_;
    T* pData_;
};

template<typename T, std::size_t n>
class SquareMatrix : private SquareMatrixBase<T> {   // is-implemented-in-terms-of
    using SquareMatrixBase<T>::invert;               // Items 33/43
public:
    SquareMatrix() : SquareMatrixBase<T>(n, nullptr) {
        this->setDataPtr(data.data());   // members exist only after the base ctor
    }
    void invert() { invert(n); }                     // inline call to shared code
    std::size_t dim() const { return n; }
    T at(std::size_t i, std::size_t j) const { return data[i * n + j]; }
private:
    std::vector<T> data = std::vector<T>(n * n, T(0));
};

int main() {
    SquareMatrix<double, 5>  sm1;
    SquareMatrix<double, 10> sm2;
    std::cout << "two sizes, one shared invert:\n";
    sm1.invert();
    sm2.invert();
    std::cout << "diagonal after invert: sm1(0,0)=" << sm1.at(0, 0)
              << " sm2(0,0)=" << sm2.at(0, 0) << "\n";
    std::cout << "non-type parameter n moved from template to function argument:\n"
                 "no replicated invert bodies per size. (Same idea for type params:\n"
                 "share one implementation for types with identical representation,\n"
                 "e.g. all pointer types via void*.) Trade-off: size-specific code\n"
                 "could constant-propagate n; measure both ways.\n";
}
