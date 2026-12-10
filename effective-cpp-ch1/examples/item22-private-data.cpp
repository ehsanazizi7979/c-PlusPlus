// Item 22 - Declare data members private.
#include <iostream>
#include <vector>

class AccessLevels {                 // fine-grained access via functions
public:
    int  getReadOnly() const   { return readOnly; }
    void setReadWrite(int v)   { readWrite = v; }
    int  getReadWrite() const  { return readWrite; }
    void setWriteOnly(int v)   { writeOnly = v; }
    int  readWriteOnlyDemo() const { return writeOnly; }   // demo peek only
private:
    int noAccess  = 0;               // no access at all
    int readOnly  = 1;               // read-only
    int readWrite = 2;               // read-write
    int writeOnly = 3;               // write-only
};

class SpeedDataRunning {             // implementation A: running average
public:
    void addValue(double s) { total_ += s; ++count_; }
    double averageSoFar() const { return count_ ? total_ / count_ : 0; }
private:
    double total_ = 0;
    std::size_t count_ = 0;
};
class SpeedDataComputed {            // implementation B: recompute on demand
public:
    void addValue(double s) { data_.push_back(s); }
    double averageSoFar() const {
        double t = 0; for (double v : data_) t += v;
        return data_.empty() ? 0 : t / data_.size();
    }
private:
    std::vector<double> data_;
};

template<typename Coll>
void client(Coll& c) {               // identical client code for both implementations
    c.addValue(50); c.addValue(70); c.addValue(60);
    std::cout << "    average = " << c.averageSoFar() << "\n";
}

int main() {
    AccessLevels al;
    al.setReadWrite(42);
    std::cout << "access control: read-only=" << al.getReadOnly()
              << ", read-write=" << al.getReadWrite()
              << ", write-only set to 7\n";
    al.setWriteOnly(7);
    std::cout << "same public interface, two hidden implementations:\n";
    SpeedDataRunning r; client(r);
    SpeedDataComputed c; client(c);
    std::cout << "private data => swap implementations without breaking clients;\n"
                 "protected is no more encapsulated than public.\n";
}
