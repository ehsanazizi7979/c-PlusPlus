// Demo 45: UML notation catalog (Appendix D).
// The appendix's UML vocabulary as a runnable catalog: visibility marks,
// the six class relationship kinds with their visual notation, and
// multiplicity notation, applied to the appendix's own examples.

#include <array>
#include <string>
#include <vector>
#include <iostream>

struct Visibility {
    char mark;
    const char* meaning;
};

struct Relationship {
    const char* name;
    const char* line;
    const char* ending;
    const char* meaning;
};

struct Multiplicity {
    const char* notation;
    const char* meaning;
};

int main()
{
    // The three visibility marks from the class representation table.
    const std::array<Visibility, 3> visibilities {{
        {'+', "public member"},
        {'-', "private member"},
        {'#', "protected member"},
    }};

    // UML 2's six kinds of relationships between classes.
    const std::array<Relationship, 6> relationships {{
        {"Inheritance", "solid", "hollow triangle at base class",
         "is-a: Derived1 and Derived2 derive from BaseClass"},
        {"Realization/Implementation", "dashed", "hollow triangle at interface",
         "is-a: ListBox realizes IClickable and IScrollable"},
        {"Aggregation", "solid", "hollow diamond at container",
         "has-a; parts outlive the container: Class and Student"},
        {"Composition", "solid", "full diamond at container",
         "has-a; parts die with the container: Window and Button"},
        {"Association", "solid", "plain link, traversable both ways",
         "binary link: Book and Author know each other"},
        {"Dependency", "dashed", "arrow toward the depended-on class",
         "uses: CarFactory creates Car"},
    }};

    // The multiplicity notation examples.
    const std::array<Multiplicity, 4> multiplicities {{
        {"N", "exactly N instances"},
        {"0..1", "zero or one instance"},
        {"0..*", "zero or more instances"},
        {"N..*", "N or more instances"},
    }};

    std::cout << "UML 2 notation catalog (Appendix D)\n";
    std::cout << "===================================\n\n";

    // Figure D.1 as a text rendering: MyClass with three compartments.
    std::cout << "Class box (Figure D.1)\n";
    std::cout << "+-----------------------+\n";
    std::cout << "|         MyClass       |\n";
    std::cout << "+-----------------------+\n";
    for (const Visibility& v : visibilities) {
        std::cout << "| " << v.mark << " member               |\n";
    }
    std::cout << "+-----------------------+\n\n";

    std::cout << "Visibility marks\n";
    for (const Visibility& v : visibilities) {
        std::cout << "  " << v.mark << "  " << v.meaning << '\n';
    }

    std::cout << "\nRelationships (" << relationships.size() << ")\n";
    for (const Relationship& r : relationships) {
        std::cout << "  " << r.name << '\n'
                  << "      line: " << r.line << ", ends: " << r.ending << '\n'
                  << "      " << r.meaning << '\n';
    }

    std::cout << "\nMultiplicities\n";
    for (const Multiplicity& m : multiplicities) {
        std::cout << "  " << m.notation << "\t" << m.meaning << '\n';
    }

    // Aggregation versus composition: the lifetime rule as a verdict.
    std::vector<std::string> verdicts;
    const bool classDestroyed = true;
    verdicts.push_back(classDestroyed
        ? "Class destroyed -> its Students live on (aggregation)"
        : "Class alive");
    const bool windowDestroyed = true;
    verdicts.push_back(windowDestroyed
        ? "Window destroyed -> its Buttons are destroyed too (composition)"
        : "Window alive");

    std::cout << "\nLifetime rules\n";
    for (const std::string& v : verdicts) {
        std::cout << "  " << v << '\n';
    }
    return 0;
}
