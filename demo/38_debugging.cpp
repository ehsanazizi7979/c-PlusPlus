// Chapter 31 demo: the chapter's debugging story, demonstrated.
// 1) The RingBuffer debug trace (3 slots, 5 messages -> oldest overwritten).
// 2) The FIXED ArticleCitations::readFile on paper1 (4 citations) and paper2 (none).
// 3) The bug's root cause, shown without crashing: m_numCitations = -1 leads to
//    new string[-1] -> std::bad_alloc / std::bad_array_new_length in copy().
#include <cstdio>
#include <memory>
#include <new>
#include <sstream>
#include <stdexcept>
#include <string>
#include <vector>

/* ---- The chapter's ring buffer, trimmed to its essentials ---- */
class RingBuffer {
public:
    explicit RingBuffer(size_t numEntries) : m_entries { numEntries } {
        if (numEntries == 0) { throw std::invalid_argument { "Number of entries must be > 0." }; }
        m_next = 0;
    }
    void addStringEntry(std::string entry) {
        m_entries[m_next] = std::move(entry);
        m_next = (m_next + 1) % m_entries.size();
        if (m_next == 0) { m_wrapped = true; }
    }
    std::string str() const {
        std::string result;
        size_t count { m_entries.size() };
        size_t start { m_wrapped ? m_next : 0 };
        if (!m_wrapped) { count = m_next; }
        for (size_t i { 0 }; i < count; ++i) {
            result += m_entries[(start + i) % m_entries.size()];
            result += '\n';
        }
        return result;
    }
private:
    std::vector<std::string> m_entries;
    size_t m_next { 0 };
    bool m_wrapped { false };
};

/* ---- ArticleCitations: the FIXED version (the book's corrected readFile) ---- */
class ArticleCitations {
public:
    explicit ArticleCitations(std::istream& inputFile) { readFile(inputFile); }
    virtual ~ArticleCitations() { delete[] m_citations; }
    const std::string& getArticle() const { return m_article; }
    int getNumCitations() const { return m_numCitations; }
    const std::string& getCitation(int i) const { return m_citations[i]; }
private:
    void readFile(std::istream& inputFile) {
        std::getline(inputFile, m_article);
        inputFile >> std::ws;
        int count { 0 };
        std::streampos citationsStart { inputFile.tellg() };
        std::string temp;
        while (std::getline(inputFile, temp)) {
            if (!temp.empty()) { ++count; }
        }
        delete[] m_citations;  // Free previously allocated citations (the fix).
        m_citations = nullptr;
        m_numCitations = 0;    // Always 0, never -1 (the fix).
        if (count != 0) {
            m_citations = new std::string[count];
            m_numCitations = count;
            inputFile.clear();  // Clear the stream state (the first fix).
            inputFile.seekg(citationsStart);
            for (count = 0; count < m_numCitations; ++count) {
                std::getline(inputFile, temp);
                if (!temp.empty()) { m_citations[count] = temp; }
            }
        }
    }
    std::string m_article;
    std::string* m_citations { nullptr };
    int m_numCitations { 0 };
};

// The BUGGY copy() logic from the book, shown safely: what happens with m_numCitations == -1.
static void demonstrateRootCause() {
    std::printf("[Bug root cause] copy() with m_numCitations = -1:\n");
    int m_numCitations { -1 };
    try {
        (void)new std::string[m_numCitations];
    } catch (const std::bad_array_new_length& e) {
        std::printf("  new string[%d] -> std::bad_array_new_length caught: %s\n", m_numCitations, e.what());
    } catch (const std::bad_alloc& e) {
        std::printf("  new string[%d] -> std::bad_alloc caught: %s\n", m_numCitations, e.what());
    }
    std::printf("  Fix: always initialize m_numCitations to 0, not -1.\n");
}

static void processCitations(const ArticleCitations& cit) {
    std::printf("  Article: %s\n", cit.getArticle().c_str());
    for (int i { 0 }; i < cit.getNumCitations(); ++i) {
        std::printf("  Citation %d: %s\n", i, cit.getCitation(i).c_str());
    }
    std::printf("  Found %d citations\n", cit.getNumCitations());
}

int main() {
    std::printf("=== Chapter 31 demo: debugging techniques, demonstrated ===\n");

    // 1) Ring buffer: 3 slots, 5 messages -> the two oldest are overwritten.
    std::printf("\n[RingBuffer] 3 entries, 5 messages added (oldest overwritten):\n");
    RingBuffer debugBuffer { 3 };
    for (int i { 1 }; i <= 5; ++i) {
        debugBuffer.addStringEntry("trace message " + std::to_string(i));
    }
    std::printf("%s", debugBuffer.str().c_str());

    // 2) Fixed ArticleCitations: paper1.txt (Turing + 4 citations).
    std::printf("\n[ArticleCitations] fixed readFile on paper1.txt:\n");
    std::istringstream paper1 {
        "Alan Turing, \"On Computable Numbers, with an Application to the Entscheidungsproblem\", "
        "Proceedings of the London Mathematical Society, Series 2, Vol.42 (1936-37), 230-265.\n"
        "\n"
        "Godel, \"Uber formal unentscheidbare Satze der Principia Mathematica und verwandter Systeme, I\", "
        "Monatshefte Math. Phys., 38 (1931), 173-198.\n"
        "Alonzo Church. \"An unsolvable problem of elementary number theory\", American J. of Math., "
        "58 (1936), 345-363.\n"
        "Alonzo Church. \"A note on the Entscheidungsproblem\", J. of Symbolic Logic, 1 (1936), 40-41.\n"
        "E.W. Hobson, \"Theory of functions of a real variable (2nd ed., 1921)\", 87-88.\n" };
    ArticleCitations cit1 { paper1 };
    processCitations(cit1);

    // 3) paper2.txt: an article with no citations (the crash test case).
    std::printf("\n[ArticleCitations] fixed readFile on paper2.txt (no citations):\n");
    std::istringstream paper2 { "Author with no citations\n" };
    ArticleCitations cit2 { paper2 };
    processCitations(cit2);

    // 4) What the buggy code would have done with paper2.
    std::printf("\n");
    demonstrateRootCause();

    std::printf("\nAvoid bugs when you're coding, but plan for bugs in your code.\n");
    return 0;
}
