// ---------------------------------------------------------------------------
// Appendix A — Object-Oriented Programming Languages
//
// The appendix is a language comparison, so the interesting question is not
// "what is the syntax" but "what does each language make easy, and what does it
// make impossible". The same four classes - Shape, Circle, Rectangle,
// SolidRectangle - are written below three times, once in the style of each
// language the appendix covers:
//
//   1  A language is three things ........................ Wulf, opening page
//   2  Object-based or object-oriented? ................... the definitions of ch. 2
//   3  The feature index, seven elements at a time ........ Tables A-2, A-3, A-4
//   4  The shape problem, Smalltalk style ................. message, subclassResponsibility
//   5  The shape problem, C++ style ........................ virtual, pure virtual, ::
//   6  The shape problem, Java style ....................... single inheritance, interface
//   7  One heterogeneous list, three dispatch mechanisms ... identical draw log
//   8  Table A-1, re-ranked ............................... what the index measured
//   9  Who frees the memory ............................... destructors versus a collector
//
// Build:  g++ -std=c++17 -O2 -Wall -Wextra -o programming_languages programming_languages.cpp
// ---------------------------------------------------------------------------

#include <algorithm>
#include <functional>
#include <iomanip>
#include <iostream>
#include <map>
#include <memory>
#include <numeric>
#include <sstream>
#include <stdexcept>
#include <string>
#include <vector>

static void heading(const std::string& text) {
    std::cout << "\n" << text << "\n" << std::string(text.size(), '-') << "\n";
}

// ---------------------------------------------------------------------------
// 1.  "A programming language serves three purposes" (Wulf)
// ---------------------------------------------------------------------------

static void purposes() {
    heading("1.  Three purposes, one design tension");
    std::cout << "  Wulf's three purposes, and what each of the three languages optimises:\n\n";
    std::cout << "  " << std::setw(38) << std::left << "purpose" << "what it rewards\n";
    std::cout << "  " << std::setw(38) << std::left << "a design tool"
              << "abstraction, hierarchy, polymorphism at the design level\n";
    std::cout << "  " << std::setw(38) << std::left << "a vehicle for human consumption"
              << "readability: Smalltalk's keyword messages, C++'s ceremony\n";
    std::cout << "  " << std::setw(38) << std::left << "a vehicle for instructing a computer"
              << "what the machine can actually do: dispatch, layout, timing\n";
}

// ---------------------------------------------------------------------------
// 2.  Object-based versus object-oriented (Chapter 2's definitions)
// ---------------------------------------------------------------------------

struct Language {
    std::string name;
    bool classes;         // data abstraction and classes
    bool inheritance;
    bool polymorphism;
};

static std::string kind(const Language& l) {
    const bool objectBased = l.classes;
    const bool objectOriented = l.classes && l.inheritance && l.polymorphism;
    if (objectOriented) return "object-oriented";
    if (objectBased) return "object-based";
    return "neither";
}

static void classification() {
    heading("2.  Object-based or object-oriented?");
    std::cout << "  Chapter 2's test: a language is object-based if it directly supports data\n";
    std::cout << "  abstraction and classes, and object-oriented if it is object-based and also\n";
    std::cout << "  provides inheritance and polymorphism. Applied to the appendix's cast:\n\n";
    const std::vector<Language> langs = {
        {"C",                 false, false, false},
        {"Simula",            true,  true,  true},
        {"Smalltalk-72",      true,  false, true},
        {"Smalltalk-80",      true,  true,  true},
        {"C++",               true,  true,  true},
        {"Java",              true,  true,  true}
    };
    std::cout << "  " << std::setw(16) << std::left << "language" << std::setw(6) << "class"
              << std::setw(6) << "inher" << std::setw(6) << "poly" << "verdict\n";
    for (const Language& l : langs)
        std::cout << "  " << std::setw(16) << std::left << l.name
                  << std::setw(6) << (l.classes ? "yes" : "no")
                  << std::setw(6) << (l.inheritance ? "yes" : "no")
                  << std::setw(6) << (l.polymorphism ? "yes" : "no")
                  << kind(l) << "\n";
    std::cout << "\n  Smalltalk-72 is the instructive row: message passing and polymorphism from\n";
    std::cout << "  the start, inheritance only in -76 and later. The object model arrived in\n";
    std::cout << "  pieces, not all at once.\n";
}

// ---------------------------------------------------------------------------
// 3.  The feature index: Tables A-2, A-3 and A-4 side by side
// ---------------------------------------------------------------------------

static void featureIndex() {
    heading("3.  Seven elements of the object model, three answers");
    struct Row { const char* element; const char* feature; const char* smalltalk; const char* cpp; const char* java; };
    const std::vector<Row> rows = {
        {"Abstraction",   "instance variables",  "yes",                     "yes",                        "yes"},
        {"Abstraction",   "instance methods",    "yes",                     "yes",                        "yes"},
        {"Abstraction",   "class variables",     "yes",                     "yes",                        "yes"},
        {"Abstraction",   "class methods",       "yes",                     "yes",                        "yes"},
        {"Encapsulation", "of variables",        "private",                 "public, protected, private", "public, protected, private, package"},
        {"Encapsulation", "of methods",          "public",                  "public, protected, private", "public, protected, private, package"},
        {"Modularity",    "kinds of modules",    "none",                    "file",                       "file"},
        {"Hierarchy",     "inheritance",         "single",                  "multiple",                   "single"},
        {"Hierarchy",     "generic units",       "no",                      "yes (templates)",            "yes (generics)"},
        {"Hierarchy",     "metaclasses",         "yes",                     "no",                         "no"},
        {"Typing",        "strongly typed",      "no",                      "yes",                        "no"},
        {"Polymorphism",  "included",            "yes (single)",            "yes (single)",               "yes (single)"},
        {"Concurrency",   "multitasking",        "indirectly (by classes)", "indirectly (by classes)",    "yes"},
        {"Persistence",   "persistent objects",  "no",                      "no",                         "no"}
    };
    std::cout << "  " << std::setw(15) << std::left << "element" << std::setw(20) << "feature"
              << std::setw(25) << "Smalltalk" << std::setw(28) << "C++" << "Java\n";
    for (const Row& r : rows)
        std::cout << "  " << std::setw(15) << std::left << r.element << std::setw(20) << r.feature
                  << std::setw(25) << r.smalltalk << std::setw(28) << r.cpp << r.java << "\n";
    std::cout << "\n  Three rows decide most arguments. Inheritance: C++ multiple, the other two\n";
    std::cout << "  single. Typing: Smalltalk and Java are not strongly typed by this table - Java\n";
    std::cout << "  for the honest reason that a rich collection library makes strict checking\n";
    std::cout << "  impractical. Metaclasses: only Smalltalk, because only Smalltalk made classes\n";
    std::cout << "  themselves objects.\n";
}

// ---------------------------------------------------------------------------
// 4.  The shape problem, Smalltalk style:
//     objects, untyped messages, and a method that refuses to be inherited
// ---------------------------------------------------------------------------

class SmalltalkObject {
public:
    explicit SmalltalkObject(std::string cls) : itsClass(std::move(cls)) {}
    virtual ~SmalltalkObject() {}

    void addMethod(const std::string& selector, std::function<void(SmalltalkObject&)> body) {
        itsMethods[selector] = std::move(body);
    }

    void send(const std::string& selector) {
        auto it = itsMethods.find(selector);
        if (it == itsMethods.end()) {
            std::cout << "    doesNotUnderstand: #" << selector << " sent to a " << itsClass << "\n";
            return;
        }
        it->second(*this);
    }

    const std::string& cls() const { return itsClass; }
    std::map<std::string, int> vars;

protected:
    std::map<std::string, std::function<void(SmalltalkObject&)>> itsMethods;
    std::string itsClass;
};

static std::vector<std::string> drawLog;      // every mechanism writes here

static void smalltalkShapes() {
    heading("4.  Smalltalk: messages, and subclassResponsibility");
    std::cout << "  Object subclass: #AShape  instanceVariableNames: 'theCenter'\n";
    std::cout << "  AShape subclass: #ACircle instanceVariableNames: 'theRadius'\n\n";

    SmalltalkObject shape("AShape");
    shape.addMethod("draw", [](SmalltalkObject&) {
        throw std::runtime_error("subclassResponsibility: AShape does not implement draw");
    });
    shape.addMethod("setCenter:", [](SmalltalkObject& o) { o.vars["x"] = 50; o.vars["y"] = 50; });
    shape.addMethod("center", [](SmalltalkObject&) {});

    SmalltalkObject circle("ACircle");
    circle.addMethod("draw", [](SmalltalkObject& o) {
        std::ostringstream s;
        s << "ACircle draw radius " << o.vars["radius"] << " at " << o.vars["x"] << "," << o.vars["y"];
        drawLog.push_back(s.str());
    });
    circle.vars["radius"] = 20;

    std::cout << "  Sending #setCenter: to the shape, then #draw to the shape:\n";
    shape.send("setCenter:");
    try {
        shape.send("draw");
    } catch (const std::exception& e) {
        std::cout << "    " << e.what() << "   <- the Smalltalk idiom for an abstract method\n";
    }
    std::cout << "\n  Sending an unknown selector is not an error in Smalltalk - it is a message:\n";
    shape.send("fill:");

    std::cout << "\n  Sending #draw to the circle:\n";
    circle.send("draw");
    std::cout << "    " << drawLog.back() << "\n";
    std::cout << "\n  Note what the language does not require: no type declaration, no header\n";
    std::cout << "  file, no compile-time knowledge that ACircle exists.\n";
}

// ---------------------------------------------------------------------------
// 5.  The shape problem, C++ style: the book's own hierarchy
// ---------------------------------------------------------------------------

struct Point { int x = 0, y = 0; };

class Shape {
public:
    virtual ~Shape() {}
    void setCenter(Point p) { theCenter = p; }
    Point center() const { return theCenter; }
    virtual void draw() = 0;                       // pure virtual: the C++ abstract method
protected:
    Point theCenter;
};

class Circle : public Shape {
public:
    explicit Circle(int r) : theRadius(r) {}
    void draw() override {
        std::ostringstream s;
        s << "Circle draw radius " << theRadius << " at " << theCenter.x << "," << theCenter.y;
        drawLog.push_back(s.str());
    }
    int radius() const { return theRadius; }
private:
    int theRadius;
};

class Rectangle : public Shape {
public:
    Rectangle(int h, int w) : theHeight(h), theWidth(w) {}
    void draw() override {
        std::ostringstream s;
        s << "Rectangle draw " << theWidth << "x" << theHeight << " at " << theCenter.x << "," << theCenter.y;
        drawLog.push_back(s.str());
    }
protected:
    int theHeight, theWidth;
};

// "super draw" in Smalltalk, Rectangle::draw() in C++: the same idea, different syntax.
class SolidRectangle : public Rectangle {
public:
    SolidRectangle(int h, int w) : Rectangle(h, w) {}
    void draw() override {
        Rectangle::draw();
        drawLog.push_back("SolidRectangle fill gray");
    }
};

// Multiple inheritance: the feature C++ has and the other two do not.
class Dashed {
public:
    virtual ~Dashed() {}
    std::string pattern() const { return "dash 4 4"; }
};

class DashedCircle : public Circle, public Dashed {
public:
    explicit DashedCircle(int r) : Circle(r) {}
};

static void cppShapes() {
    heading("5.  C++: virtual functions, and the one feature only C++ has");
    std::cout << "  class Shape { public: virtual void draw() = 0; ... };\n";
    std::cout << "  class Circle : public Shape { public: virtual void draw(); ... };\n\n";
    drawLog.clear();
    Circle c(20); c.setCenter({50, 50}); c.draw();
    std::cout << "    " << drawLog.back() << "\n";
    Rectangle r(30, 40); r.setCenter({10, 10}); r.draw();
    std::cout << "    " << drawLog.back() << "\n";
    SolidRectangle sr(30, 40); sr.setCenter({70, 10}); sr.draw();
    std::cout << "    " << drawLog[drawLog.size() - 2] << "\n";
    std::cout << "    " << drawLog.back() << "   <- Rectangle::draw() called explicitly\n";

    DashedCircle dc(12);
    std::cout << "\n  DashedCircle : public Circle, public Dashed   ->   pattern() = "
              << dc.pattern() << "\n";
    std::cout << "  Two base classes, one object, one vtable. Java and Smalltalk (as the appendix\n";
    std::cout << "  describes it) cannot write that line; they inherit once and compose the rest.\n";
}

// ---------------------------------------------------------------------------
// 6.  The shape problem, Java style: single inheritance, interfaces, and a
//     base class that does not declare draw at all
// ---------------------------------------------------------------------------

class JShape {                       // the appendix's Java Shape: center, and nothing else
public:
    virtual ~JShape() {}
    void setCenter(Point p) { itsCenter = p; }
    Point getCenter() const { return itsCenter; }
private:
    Point itsCenter;
};

class Drawable {                     // what Java forces you to write instead of a second parent
public:
    virtual ~Drawable() {}
    virtual void draw() = 0;
};

class JCircle : public JShape, public Drawable {
public:
    explicit JCircle(int r) : radius(r) {}
    void draw() override {
        std::ostringstream s;
        s << "JCircle drawOval radius " << radius << " at " << getCenter().x << "," << getCenter().y;
        drawLog.push_back(s.str());
    }
private:
    int radius;
};

class JSolidRectangle : public JShape, public Drawable {
public:
    JSolidRectangle(int h, int w) : height(h), width(w) {}
    void draw() override {
        std::ostringstream s;
        s << "JSolidRectangle fillRect " << width << "x" << height
          << " at " << getCenter().x << "," << getCenter().y;
        drawLog.push_back(s.str());
    }
private:
    int height, width;
};

static void javaShapes() {
    heading("6.  Java: one parent, many interfaces");
    std::cout << "  public class Shape { private Point center; ... }\n";
    std::cout << "  public class Circle extends Shape { public void draw(Graphics g) ... }\n\n";
    std::cout << "  Read the appendix's Java listing closely: Shape declares no draw(). Each\n";
    std::cout << "  subclass declares its own, which compiles because each is concrete, but a\n";
    std::cout << "  heterogeneous list of Shapes has no polymorphic draw() to call. The Java\n";
    std::cout << "  answer to that is an interface - which is what the single-inheritance rule\n";
    std::cout << "  leaves you, and it is not a downgrade, it is a different decomposition.\n\n";
    drawLog.clear();
    JCircle c(20); c.setCenter({50, 50}); c.draw();
    std::cout << "    " << drawLog.back() << "\n";
    JSolidRectangle s(30, 40); s.setCenter({70, 10}); s.draw();
    std::cout << "    " << drawLog.back() << "\n";
}

// ---------------------------------------------------------------------------
// 7.  One heterogeneous list, three dispatch mechanisms
// ---------------------------------------------------------------------------

static void polymorphicList() {
    heading("7.  One list, three ways to dispatch");
    drawLog.clear();
    std::vector<std::unique_ptr<Shape>> shapes;
    shapes.push_back(std::make_unique<Circle>(5));
    shapes.push_back(std::make_unique<Rectangle>(4, 6));
    shapes.push_back(std::make_unique<SolidRectangle>(2, 2));
    shapes[0]->setCenter({1, 1});
    shapes[1]->setCenter({2, 2});
    shapes[2]->setCenter({3, 3});
    for (auto& s : shapes) s->draw();
    std::cout << "  C++ virtual call, through Shape*:\n";
    for (const std::string& line : drawLog) std::cout << "    " << line << "\n";
    const std::size_t viaVirtual = drawLog.size();

    drawLog.clear();
    std::vector<SmalltalkObject> st;
    st.emplace_back("ACircle");  st.back().vars["radius"] = 5;
    st.emplace_back("ARectangle"); st.back().vars["width"] = 6; st.back().vars["height"] = 4;
    st.emplace_back("ASolidRectangle");
    for (SmalltalkObject& o : st) {
        o.addMethod("draw", [](SmalltalkObject& x) {
            drawLog.push_back(x.cls() + " draw (message send)");
        });
    }
    for (SmalltalkObject& o : st) o.send("draw");
    std::cout << "\n  Smalltalk message send, through a collection of objects:\n";
    for (const std::string& line : drawLog) std::cout << "    " << line << "\n";
    const std::size_t viaMessage = drawLog.size();

    drawLog.clear();
    std::vector<std::unique_ptr<Drawable>> drawables;
    drawables.push_back(std::make_unique<JCircle>(5));
    drawables.push_back(std::make_unique<JSolidRectangle>(2, 2));
    dynamic_cast<JShape*>(drawables[0].get())->setCenter({1, 1});
    dynamic_cast<JShape*>(drawables[1].get())->setCenter({2, 2});
    for (auto& d : drawables) d->draw();
    std::cout << "\n  Java-style interface reference:\n";
    for (const std::string& line : drawLog) std::cout << "    " << line << "\n";

    std::cout << "\n  Three mechanisms - a vtable slot, a selector lookup, an interface slot -\n";
    std::cout << "  and one shape of code: for each object, send draw. The appendix spends its\n";
    std::cout << "  length on this because the differences that matter are elsewhere: what you\n";
    std::cout << "  may inherit, what the compiler checks, and who frees the memory.\n";
    std::cout << "  Log lengths: virtual " << viaVirtual << ", message " << viaMessage << ".\n";
}

// ---------------------------------------------------------------------------
// 8.  Table A-1, re-ranked: what the index measured
// ---------------------------------------------------------------------------

static void popularity() {
    heading("8.  Table A-1, as printed and re-ranked");
    struct Entry { const char* name; double rating; };
    const std::vector<Entry> table = {
        {"C", 19.37}, {"Java", 18.57}, {"Perl", 10.37}, {"C++", 9.72}, {"PHP", 7.97},
        {"(Visual) Basic", 6.78}, {"Delphi/Kylix", 2.89}, {"Python", 2.80}, {"C#", 2.78},
        {"SQL", 2.65}, {"JavaScript", 1.39}, {"COBOL", 1.38}, {"IDL", 1.23}, {"SAS", 1.09},
        {"Lisp", 0.86}, {"Fortran", 0.82}, {"MATLAB", 0.78}, {"Ada", 0.68}, {"Pascal", 0.49},
        {"AWK", 0.48}
    };
    double total = 0;
    for (const Entry& e : table) total += e.rating;
    std::cout << "  " << std::setw(4) << std::left << "pos" << std::setw(18) << "language"
              << std::setw(9) << "rating" << "bar\n";
    for (std::size_t i = 0; i < table.size(); ++i) {
        std::cout << "  " << std::setw(4) << std::left << (i + 1)
                  << std::setw(18) << table[i].name
                  << std::setw(9) << std::fixed << std::setprecision(2) << table[i].rating;
        for (int k = 0; k < std::max(1, static_cast<int>(table[i].rating * 2)); ++k) std::cout << "#";
        std::cout << "\n";
    }
    std::cout << "\n  Twenty languages, " << std::fixed << std::setprecision(2) << total
              << "% of the index between them.\n";
    std::cout << "  The top ten include Java, C++, C#, Delphi/Kylix, Python, PHP and Perl; C holds\n";
    std::cout << "  first place at 19.37%, \"barely holding on to the top position\" against Java's\n";
    std::cout << "  18.57%. Smalltalk does not appear in the twenty at all - a language whose ideas\n";
    std::cout << "  are in every entry above it, and which the appendix still calls, next to Simula,\n";
    std::cout << "  the most important object-oriented language there has been.\n";
}

// ---------------------------------------------------------------------------
// 9.  Who frees the memory
// ---------------------------------------------------------------------------

static int destroyed = 0;

struct Manual {
    explicit Manual(std::string n) : name(std::move(n)) {}
    ~Manual() { ++destroyed; }
    std::string name;
};

struct GcObject {
    explicit GcObject(std::string n) : name(std::move(n)) {}
    std::string name;
    bool marked = false;
};

static void memory() {
    heading("9.  Who frees the memory");
    std::cout << "  C++: the programmer. Every Shape* in the earlier examples had to be deleted.\n\n";
    destroyed = 0;
    {
        std::vector<Manual*> v;
        for (int i = 0; i < 4; ++i) v.push_back(new Manual("shape " + std::to_string(i)));
        std::cout << "    allocated 4 objects, forgetting to delete one of them:\n";
        for (std::size_t i = 0; i < v.size() - 1; ++i) delete v[i];
        std::cout << "    destructors run: " << destroyed << " of 4   <- the leak Java removes\n";
        delete v.back();
        std::cout << "    then, having found the delete we forgot: " << destroyed << " of 4\n";
    }

    std::cout << "\n  Java: the collector. The programmer drops the reference; the runtime sweeps.\n\n";
    std::vector<GcObject> heap;
    for (int i = 0; i < 4; ++i) heap.push_back(GcObject("shape " + std::to_string(i)));
    std::vector<int> roots = {0, 1};                  // still referenced by the application
    for (int r : roots) heap[r].marked = true;
    std::vector<std::string> collected;
    for (GcObject& o : heap)
        if (!o.marked) collected.push_back(o.name);
    std::cout << "    heap: " << heap.size() << " objects, roots: " << roots.size()
              << ", collected: " << collected.size() << "\n";
    std::cout << "    swept:";
    for (const std::string& c : collected) std::cout << " " << c;
    std::cout << "\n\n  \"While not potentially as efficient as C++, this garbage collection does\n";
    std::cout << "  eliminate one very common source of programming errors.\" The example above is\n";
    std::cout << "  the error: a delete that never happens, and a program that keeps running.\n";
}

int main() {
    std::cout << "Object-Oriented Programming Languages - companion program\n";
    std::cout << "========================================================\n";
    std::cout << "Appendix A compares Smalltalk, C++ and Java on one shape problem.\n";

    purposes();
    classification();
    featureIndex();
    smalltalkShapes();
    cppShapes();
    javaShapes();
    polymorphicList();
    popularity();
    memory();

    heading("What the appendix asks you to notice");
    std::cout << "  The same model of Shape, Circle, Rectangle and SolidRectangle is legal in all\n";
    std::cout << "  three languages, and the designs it produces are not identical: C++ can\n";
    std::cout << "  inherit twice, Smalltalk can send a message to anything, Java must pick one\n";
    std::cout << "  parent and an interface. None of that changes the analysis. All of it changes\n";
    std::cout << "  what the programmer writes, what the compiler checks, and what the runtime\n";
    std::cout << "  does when the program is wrong.\n";
    return 0;
}
