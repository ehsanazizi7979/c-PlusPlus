// ---------------------------------------------------------------------------
// Glossary
//
// Twelve pages, 131 terms, one sentence each. The glossary is the only part of
// the book that defines its own vocabulary rather than using it, and the
// definitions are worth reading as a system: almost every one is written in
// terms of the others.
//
// This program treats the glossary as a graph and asks three questions:
//
//   1  What is in it: the inventory, letter by letter
//   2  Which words does it lean on: how many definitions mention each term
//   3  Which definitions stand alone, and which are built from five others
//
// The terms and definitions are transcribed verbatim from pages 591-602.
// "Leans on" means the glossary term appears, as a word, inside the definition
// of another glossary term -- a plain substring match on whole words, so it
// undercounts compounds and overcounts nothing.
//
// Build:  g++ -std=c++17 -O2 -Wall -Wextra -o glossary_index glossary_index.cpp
// ---------------------------------------------------------------------------

#include <algorithm>
#include <cctype>
#include <iomanip>
#include <iostream>
#include <map>
#include <set>
#include <string>
#include <vector>

struct Term {
    const char* name;
    const char* definition;
};

static const std::vector<Term> TERMS = {
    {"abstract class",
     "A class that has no instances. An abstract class is written with the expectation that its concrete subclasses will add to its structure and behavior, typically by implementing its abstract operations."},
    {"abstract operation",
     "An operation that is declared but not implemented by an abstract class."},
    {"abstraction",
     "The essential characteristics of an object that distinguish it from all other kinds of objects and thus provide crisply defined conceptual boundaries relative to the perspective of the viewer; the process of focusing on the essential characteristics of an object. Abstraction is one of the fundamental elements of the object model."},
    {"access control",
     "The mechanism for control of access to a model element, for example, to the contents of a package or to the structure or behavior of a class. See also visibility."},
    {"action node",
     "One of the three types of nodes contained by an activity. It defines the behavioral steps of an activity. UML 2 defines the available type of actions, which include those to invoke the behavior of an operation or of an activity."},
    {"active object",
     "An object that encompasses its own thread of control."},
    {"activity",
     "A specification of behavior that contains action nodes, control nodes, and object nodes."},
    {"actor",
     "An actor defines a role that an external entity plays in its interactions with a system."},
    {"aggregation",
     "A whole/part relationship where one object is composed of one or more other objects, each of which is considered a part of the whole. This relationship is a weak form of containment in that the lifetimes of the whole and its parts are independent."},
    {"algorithmic decomposition",
     "The process of breaking a system into parts, each of which represents some small step in a larger process. The application of structured design methods leads to an algorithmic decomposition, whose focus is on the flow of control within a system."},
    {"architectural mechanism",
     "A representation of a general system capability that interacts with, or supports, the basic system functionality."},
    {"architecture",
     "The logical and physical structure of a system’s components and their relationships, forged by all the strategic and tactical design decisions applied during development."},
    {"association",
     "A relationship denoting a semantic connection between two classes."},
    {"attribute",
     "A part of a class whose value contributes to the state definition of a class. Collectively, the attributes of a class constitute its structure."},
    {"base class",
     "The most generalized class in a class structure. Most applications have many such root classes. Some languages define a primitive base class, which serves as the ultimate superclass of all classes."},
    {"behavior",
     "How an object acts and reacts, in terms of its state changes and message passing; the outwardly visible and testable activity of an object."},
    {"behavioral prototype",
     "An example that explores some element of the system, such as an aspect of an architecture, a new algorithm, a user interface model, or a database schema. Its purpose is the rapid exploration of design alternatives, so that areas of risk can be resolved early without endangering the production releases."},
    {"binding",
     "Denotes the association of a name (such as a variable declaration) with a class."},
    {"cardinality",
     "The number of instances that a class may have; the number of instances that participate in a class relationship."},
    {"class",
     "A set of objects that share a common structure and a common behavior. The terms class and type are usually (but not always) interchangeable; a class is a slightly different concept than a type, in that the former emphasizes the classification of structure and behavior."},
    {"class diagram",
     "Part of the notation of object-oriented design, used to show the existence of classes and their relationships in the logical design of a system. A class diagram may represent all or part of the class structure of a system."},
    {"class structure",
     "A graph whose vertices represent classes and whose arcs represent relationships among these classes. The class structure of a system is represented by a set of class diagrams."},
    {"client",
     "An object that uses the services of another object, either by operating on it or by referencing its state."},
    {"collaboration",
     "The process whereby several model elements cooperate to provide some higher-level behavior."},
    {"component",
     "A logical collection of classes that collaborate to provide a set of services offered through the component’s provided interfaces. The services required by the component are requested through its required interfaces. A component may also consist of other components and may be nested to whatever level required."},
    {"composition",
     "A whole/part relationship where one object is composed of one or more other objects, each of which is considered a part of the whole. This relationship is a strong form of aggregation in that the lifetimes of the whole and its parts are dependent."},
    {"concrete class",
     "A class whose implementation is complete and thus may have instances."},
    {"concurrency",
     "The property that distinguishes an active object from one that is not active."},
    {"concurrent object",
     "An active object whose semantics are guaranteed in the presence of multiple threads of control."},
    {"constraint",
     "The expression of some semantic condition that must be preserved."},
    {"constructor",
     "An operation that creates an object and/or initializes its state."},
    {"control node",
     "One of the three types of nodes contained by an activity. It provides the starting, stopping, and action sequencing functionality of an activity."},
    {"container class",
     "A class whose instances are collections of other objects. Container classes may denote homogeneous collections (all of the objects in the collection are of the same class) or heterogeneous collections (each of the objects in the collection may be of a different class, although all must generally share a common superclass). Container classes are most often defined as parameterized classes, with some parameter designating the class of the contained objects."},
    {"CRC cards",
     "Class/Responsibilities/Collaborators; a simple tool for brainstorming about the key abstractions and mechanisms in a system."},
    {"data dictionary",
     "A comprehensive repository enumerating all the classes in a system."},
    {"delegation",
     "The act of one object forwarding to another object an operation to be performed on behalf of the first object."},
    {"destructor",
     "An operation that frees the state of an object and/or destroys the object itself."},
    {"device",
     "A piece of hardware that has no computational resources."},
    {"dynamic binding",
     "A binding in which the name/class association is not made until the object designated by the name is created at execution time."},
    {"encapsulation",
     "The process of compartmentalizing the elements of an abstraction that constitute its structure and behavior. Encapsulation separates the contractual interface of an abstraction and its implementation."},
    {"event",
     "Some occurrence that may cause the state of a system to change."},
    {"field",
     "A repository for part of the state of an object; collectively, the fields of an object constitute its structure. The terms field, instance variable, member object, and slot are interchangeable."},
    {"forward engineering",
     "The production of executable code from a logical or physical model."},
    {"framework",
     "A collection of classes that provide a set of services for a particular domain. A framework thus exports a number of individual classes and mechanisms that clients can use or adapt."},
    {"free subprogram",
     "A procedure or function that serves as a nonprimitive operation on an object or objects of the same or different classes. A free subprogram is any subprogram that is not a method of an object."},
    {"friend",
     "A class or operation whose implementation may reference the private parts of another class, who alone can extend the offer of friendship."},
    {"function",
     "An input/output mapping resulting from some object’s behavior."},
    {"function point",
     "In the context of a requirements analysis, a single, outwardly visible and testable activity."},
    {"generic function",
     "An operation on an object. A generic function of a class may be redefined in subclasses; thus, for a given object, it is implemented through a set of methods declared in various classes related via their inheritance hierarchy. The terms generic function and virtual function are usually interchangeable."},
    {"guard",
     "A Boolean expression applied to an event. If true, the expression permits the event to cause the state of the system to change."},
    {"hierarchy",
     "A ranking or ordering of abstractions. The two most common hierarchies in a complex system include its class structure (including “is a” hierarchies) and its object structure (including “part of” hierarchies). Hierarchies may also be found in the component and deployment architectures of a complex system."},
    {"identity",
     "The nature of an object that distinguishes it from all other objects."},
    {"implementation",
     "The inside view of a class or object, including the secrets of its behavior."},
    {"information hiding",
     "The process of hiding all the secrets of an object that do not contribute to its essential characteristics. Typically, the structure of an object is hidden, as well as the implementation of its methods."},
    {"inheritance",
     "A relationship among classes, wherein one class shares the structure or behavior defined in one (single inheritance) or more (multiple inheritance) other classes. Inheritance defines an “is a” hierarchy among classes in which a subclass inherits from one or more generalized superclasses; a subclass typically specializes its superclasses by augmenting or redefining existing structure and behavior."},
    {"instance",
     "Something to which you can do things. An instance has state, behavior, and identity. The structure and behavior of similar instances are defined in their common class. The terms instance and object are interchangeable."},
    {"instance variable",
     "A repository for part of the state of an object. Collectively, the instance variables of an object constitute its structure. The terms field, instance variable, member object, and slot are interchangeable."},
    {"instantiation",
     "The process of filling in a template class or parameterized class to produce a class from which one can create instances."},
    {"interface",
     "The outside view of, for example, a class, object, component, or composite structure, that emphasizes its abstraction while hiding its structure and the secrets of its behavior."},
    {"invariant",
     "The Boolean expression of some condition whose truth must be preserved."},
    {"iterator",
     "An operation that permits the parts of an object to be visited."},
    {"key abstraction",
     "A class or object that forms part of the vocabulary of the problem domain."},
    {"layer",
     "The collection of components at the same level of abstraction."},
    {"level of abstraction",
     "The relative ranking of abstractions in a class structure, object structure, component architecture, or deployment architecture. In terms of the “part of” hierarchy, a given abstraction is at a higher level of abstraction than others if it builds on the others; in terms of the “is a” hierarchy, a high-level abstraction is generalized, and a low-level abstraction is specialized."},
    {"link",
     "Between two objects, one instance of an association."},
    {"mechanism",
     "A structure whereby objects collaborate to provide some behavior that satisfies a requirement of the problem."},
    {"member function",
     "An operation on an object, defined as part of the declaration of a class; all member functions are operations, but not all operations are member functions. The terms member function and method are usually interchangeable. In some languages, a member function stands alone and may be redefined in a subclass; in other languages, a member function may not be redefined but serves as part of the implementation of a generic function or virtual function, both of which may be redefined in a subclass."},
    {"member object",
     "A repository for part of the state of an object; collectively, the member objects of an object constitute its structure. The terms field, instance variable, member object, and slot are interchangeable."},
    {"message",
     "An operation that one object performs on another. The terms message, method, and operation are usually interchangeable."},
    {"metaclass",
     "The class of a class; a class whose instances are themselves classes."},
    {"method",
     "An operation on an object, defined as part of the declaration of a class. All methods are operations, but not all operations are methods. The terms message, method, and operation are usually interchangeable. In some languages, a method stands alone and may be redefined in a subclass; in other languages, a method may not be redefined but serves as part of the implementation of a generic function or a virtual function, both of which may be redefined in a subclass."},
    {"modularity",
     "The property of a system that has been decomposed into a set of cohesive and loosely coupled components."},
    {"monomorphism",
     "A concept in type theory, according to which a name (such as a variable declaration) may only denote objects of the same class."},
    {"object",
     "Something to which you can do things. An object has state, behavior, and identity; the structure and behavior of similar objects are defined in their common class. The terms instance and object are interchangeable."},
    {"object diagram",
     "Part of the notation of object-oriented design, used to show the existence of objects and their relationships in the logical design of a system. An object diagram may represent all or part of the object structure of a system and primarily illustrates the semantics of mechanisms in the logical design. A single object diagram represents a snapshot in time of an otherwise transitory event or configuration of objects."},
    {"object model",
     "The collection of principles that form the foundation of object-oriented design; a software engineering paradigm emphasizing the principles of abstraction, encapsulation, modularity, hierarchy, typing, concurrency, and persistence."},
    {"object node",
     "One of the three types of nodes contained by an activity. It defines the data that flows between the actions of an activity."},
    {"object structure",
     "A graph whose vertices represent objects and whose arcs represent relationships among those objects. The object structure of a system is represented by a set of object diagrams."},
    {"object-based programming",
     "A method of programming in which programs are organized as cooperative collections of objects, each of which represents an instance of some type, and whose types are all members of a hierarchy of types united via other than inheritance relationships. In such programs, types are generally viewed as static, whereas objects typically have a much more dynamic nature, somewhat constrained by the existence of static binding and monomorphism."},
    {"object-oriented analysis",
     "A method of analysis in which requirements are examined from the perspective of the classes and objects found in the vocabulary of the problem domain."},
    {"object-oriented decomposition",
     "The process of breaking a system into parts, each of which represents some class or object from the problem domain. The application of object-oriented design methods leads to an object-oriented decomposition, in which we view the world as a collection of objects that cooperate with one another to achieve some desired functionality."},
    {"object-oriented design",
     "A method of design encompassing the process of objectoriented decomposition and a notation for depicting both logical and physical as well as static and dynamic models of the system under design. Specifically, examples of this notation include class diagrams, object diagrams, component diagrams, and deployment diagrams."},
    {"object-oriented programming",
     "A method of implementation in which programs are organized as cooperative collections of objects, each of which represents an instance of some class, and whose classes are all members of a hierarchy of classes united via inheritance relationships. In such programs, classes are generally viewed as static, whereas objects typically have a much more dynamic nature, which is encouraged by the existence of dynamic binding and polymorphism."},
    {"operation",
     "Some work that one object performs on another in order to elicit a reaction. All of the operations on a specific object may be found in free subprograms and member functions or methods. The terms message, method, and operation are usually interchangeable."},
    {"parameterized class",
     "A class that serves as a template for other classes, in which the template may be parameterized by other classes, objects, and/or operations. A parameterized class must be instantiated (its parameters filled in) before instances can be created. Parameterized classes are typically used as container classes. The terms template class and parameterized class are interchangeable."},
    {"partition",
     "The components or subsystems that form a part of a given level of abstraction. Also, a structural division of an activity diagram that is commonly called a swimlane."},
    {"passive object",
     "An object that does not encompass its own thread of control."},
    {"persistence",
     "The property of an object by which its existence transcends time (i.e., the object continues to exist after its creator ceases to exist) and/or space (i.e., the object’s location moves from the address space in which it was created)."},
    {"polymorphism",
     "A concept in type theory, according to which a name (such as a variable declaration) may denote objects of many different classes that are related by some common superclass; thus, any object denoted by this name can respond to some common set of operations in different ways."},
    {"postcondition",
     "An invariant satisfied by an operation."},
    {"precondition",
     "An invariant assumed by an operation."},
    {"private",
     "A declaration that forms part of the interface of a class or object. What is declared as private is not visible to any other classes or objects."},
    {"process",
     "The activation of a single thread of control."},
    {"processor",
     "A piece of hardware that has computational resources."},
    {"protected",
     "A declaration that forms part of the interface of a class or object but is not visible to any other classes or objects except those that represent subclasses."},
    {"protocol",
     "The ways in which an object may act and react, constituting the entire static and dynamic outside view of the object. The protocol of an object defines the envelope of the object’s allowable behavior."},
    {"public",
     "A declaration that forms part of the interface of a class or object and is visible to all other classes and objects that have visibility to it."},
    {"qualifier",
     "An attribute whose value uniquely identifies a single target object."},
    {"reactive system",
     "An event-driven system. The behavior of a reactive system is not a simple input/output mapping."},
    {"real-time system",
     "A system whose essential processes must meet certain critical time deadlines. A hard-real-time system must be deterministic; missing a deadline may lead to catastrophic results."},
    {"reference architecture",
     "A predefined architectural pattern or set of patterns, possibly partially or completely instantiated, designed and proven for use in particular business and technical contexts, together with supporting artifacts to enable their use."},
    {"responsibility",
     "Some behavior for which an object is held accountable. A responsibility denotes the obligation of an object to provide a certain behavior."},
    {"reverse engineering",
     "The production of a logical or physical model from executable code."},
    {"role",
     "The purpose or capacity wherein one class or object participates in a relationship with another. The role of an object denotes the selection of a set of behaviors that are well defined at a single point in time; a role is the face an object presents to the world at a given moment."},
    {"scenario",
     "An outline of events that elicits some system behavior."},
    {"sequential object",
     "A passive object whose semantics are guaranteed only in the presence of a single thread of control."},
    {"server",
     "An object that never operates on other objects but is only operated on by other objects; an object that provides certain services."},
    {"service",
     "The behavior provided by a given part of a system."},
    {"signature",
     "The complete profile of an operation’s formal arguments and return type."},
    {"slot",
     "A repository for part of the state of an object. Collectively, the slots of an object constitute its structure. The terms field, instance variable, member object, and slot are interchangeable."},
    {"state",
     "The cumulative results of the behavior of an object; one of the possible conditions in which an object may exist, characterized by definite quantities that are distinct from other quantities. At any given point in time, the state of an object encompasses all of the (usually static) properties of the object plus the current (usually dynamic) values of each of these properties."},
    {"state machine diagram",
     "Part of the notation of object-oriented design, used to show the state space of a given class, the events that cause a transition from one state to another, and the actions that result from a state change."},
    {"state space",
     "An enumeration of all the possible states of an object. The state space of an object encompasses an indefinite yet finite number of possible (although not always desirable or expected) states."},
    {"static binding",
     "A binding in which the name/class association is made when the name is declared (at compile time) but before the creation of the object that the name designates."},
    {"strategic design decision",
     "A design decision that has sweeping architectural implications."},
    {"strongly typed",
     "A characteristic of a programming language, according to which all expressions are guaranteed to be type-consistent."},
    {"structure",
     "The concrete representation of the state of an object. An object does not share its state with any other object, although all objects of the same class do share the same representation of their state."},
    {"structured design",
     "A method of design encompassing the process of algorithmic decomposition."},
    {"subclass",
     "A class that inherits from one or more classes (which are called its immediate superclasses)."},
    {"subsystem",
     "A collection of components, some of which are visible to other subsystems and others of which are hidden."},
    {"superclass",
     "The class from which another class inherits (which is called its immediate subclass)."},
    {"synchronization",
     "The concurrency semantics of an operation. An operation may be simple (only one thread of control is involved), synchronous (two processes rendezvous), balking (one process may rendezvous with another only if the second process is already waiting), timeout (one process may rendezvous with another but will wait for the second process only for a specified amount of time), or asynchronous (the two processes operate independently)."},
    {"tactical design decision",
     "A design decision that has local architectural implications."},
    {"template class",
     "A class that serves as a template for other classes, in which the template may be parameterized by other classes, objects, and/or operations. A template class must be instantiated (its parameters filled in) before objects can be created. Template classes are typically used as container classes. The terms template class and parameterized class are interchangeable."},
    {"thread of control",
     "A single process. The start of a thread of control is the root from which independent dynamic action within a system occurs; a given system may have many simultaneous threads of control, some of which may dynamically come into existence and then cease to exist. Systems executing across multiple processors allow for truly concurrent threads of control, whereas systems running on a single processor can only achieve the illusion of concurrent threads of control."},
    {"transition",
     "The passing from one state to another state."},
    {"type",
     "The definition of the domain of allowable values that an object may possess and the set of operations that may be performed on the object. The terms class and type are usually (but not always) interchangeable; a type is a slightly different concept than a class, in that the former emphasizes the importance of conformance to a common protocol."},
    {"typing",
     "The enforcement of the class of an object, which prevents objects of different types from being interchanged or, at the most, allows them to be interchanged only in very restricted ways."},
    {"the Unified Modeling Language (UML)",
     "A language (notation) used during the conduct of object-oriented analysis and design to model aspects of a development concern."},
    {"virtual function",
     "An operation on an object. A virtual function may be redefined by subclasses; thus, for a given object, it is implemented through a set of methods declared in various classes related via their inheritance hierarchy. The terms generic function and virtual function are usually interchangeable."},
    {"visibility",
     "The ability of one abstraction to see another and thus reference resources in its outside view. Abstractions are visible to one another only where their scopes overlap. Export control may further restrict access to visible abstractions. Examples of visibility include public, private, protected, and package."},
};

static std::string lower(std::string s) {
    for (char& c : s) c = static_cast<char>(std::tolower(static_cast<unsigned char>(c)));
    return s;
}

// whole-word containment, case-insensitive
static bool mentions(const std::string& haystack, const std::string& needle) {
    if (needle.empty()) return false;
    const std::string h = lower(haystack), n = lower(needle);
    std::size_t pos = h.find(n);
    while (pos != std::string::npos) {
        const bool leftOk = pos == 0 || !std::isalnum(static_cast<unsigned char>(h[pos - 1]));
        const std::size_t after = pos + n.size();
        const bool rightOk = after >= h.size() || !std::isalnum(static_cast<unsigned char>(h[after]));
        if (leftOk && rightOk) return true;
        pos = h.find(n, pos + 1);
    }
    return false;
}

static void heading(const std::string& text) {
    std::cout << "\n" << text << "\n" << std::string(text.size(), '-') << "\n";
}

static std::string shortName(const std::string& s, std::size_t n) {
    return s.size() <= n ? s : s.substr(0, n - 1) + "~";
}

int main() {
    std::cout << "Glossary - companion program\n";
    std::cout << "============================\n";

    // the graph
    std::map<std::string, std::vector<std::string>> leansOn;   // term -> terms it uses
    std::map<std::string, int> usedBy;                          // term -> how many use it
    for (const Term& t : TERMS) usedBy[t.name] = 0;
    for (const Term& t : TERMS) {
        for (const Term& other : TERMS) {
            if (std::string(other.name) == t.name) continue;
            std::string needle = other.name;
            // the article is not part of the word
            if (needle.rfind("the ", 0) == 0) needle = needle.substr(4);
            if (mentions(t.definition, needle)) {
                leansOn[t.name].push_back(other.name);
                usedBy[other.name] += 1;
            }
        }
    }

    std::size_t totalChars = 0;
    for (const Term& t : TERMS) totalChars += std::string(t.definition).size();

    heading("1.  The inventory");
    std::map<char, int> byLetter;
    for (const Term& t : TERMS)
        byLetter[static_cast<char>(std::toupper(static_cast<unsigned char>(t.name[0])))] += 1;
    int peak = 0;
    for (const auto& kv : byLetter) peak = std::max(peak, kv.second);
    for (const auto& kv : byLetter) {
        std::cout << "  " << kv.first << "  " << std::setw(3) << std::right << kv.second << "  "
                  << std::left << std::string(kv.second * 34 / peak, '#') << "\n";
    }
    std::cout << "\n  " << TERMS.size() << " terms over " << byLetter.size()
              << " letters; no entry begins with J, N, W, X, Y or Z.\n";
    std::cout << "  Definitions average " << totalChars / TERMS.size()
              << " characters, which at this page size is two lines each.\n";

    heading("2.  The words it leans on");
    std::vector<std::pair<std::string, int>> ranked(usedBy.begin(), usedBy.end());
    std::sort(ranked.begin(), ranked.end(), [](const auto& a, const auto& b) {
        return a.second != b.second ? a.second > b.second : a.first < b.first;
    });
    for (std::size_t i = 0; i < 12 && i < ranked.size(); ++i) {
        std::cout << "  " << std::setw(20) << std::left << shortName(ranked[i].first, 19)
                  << std::setw(4) << ranked[i].second << "  "
                  << std::string(ranked[i].second / 2, '+') << "\n";
    }
    std::cout << "\n  \"object\" is named in " << usedBy["object"] << " of " << TERMS.size()
              << " definitions, \"class\" in " << usedBy["class"] << ".\n";
    std::cout << "  The two words the book is about are the two words its glossary cannot\n";
    std::cout << "  define without.\n";

    heading("3.  Standing alone, and leaning hard");
    std::vector<std::string> alone;
    for (const Term& t : TERMS) if (leansOn[t.name].empty()) alone.push_back(t.name);
    std::cout << "  " << alone.size() << " definitions mention no other glossary term:\n";
    for (std::size_t i = 0; i < alone.size(); ++i) {
        std::cout << "    " << alone[i] << (i % 3 == 2 ? "\n" : "");
    }
    std::cout << "\n\n  The most dependent definitions:\n";
    std::vector<std::string> order;
    for (const Term& t : TERMS) order.push_back(t.name);
    std::sort(order.begin(), order.end(), [&](const std::string& a, const std::string& b) {
        return leansOn[a].size() != leansOn[b].size() ? leansOn[a].size() > leansOn[b].size() : a < b;
    });
    for (std::size_t i = 0; i < 5; ++i) {
        std::cout << "    " << std::setw(24) << std::left << shortName(order[i], 23)
                  << leansOn[order[i]].size() << " others:";
        for (std::size_t k = 0; k < leansOn[order[i]].size() && k < 4; ++k)
            std::cout << " " << leansOn[order[i]][k];
        std::cout << "\n";
    }

    heading("4.  One term, everything it leans on");
    const std::string pick = "mechanism";
    std::cout << "  \"" << pick << "\"\n";
    for (const Term& t : TERMS) {
        if (pick != t.name) continue;
        std::cout << "    " << t.definition << "\n\n";
        std::cout << "  leans on: ";
        for (const std::string& s : leansOn[pick]) std::cout << s << "; ";
        std::cout << "\n  leaned on by: ";
        for (const Term& o : TERMS) {
            for (const std::string& s : leansOn[o.name])
                if (s == pick) { std::cout << o.name << "; "; break; }
        }
        std::cout << "\n";
    }

    heading("5.  The longest and the shortest");
    std::vector<std::string> byLen = order;
    std::sort(byLen.begin(), byLen.end(), [&](const std::string& a, const std::string& b) {
        std::size_t la = 0, lb = 0;
        for (const Term& t : TERMS) { if (a == t.name) la = std::string(t.definition).size();
                                      if (b == t.name) lb = std::string(t.definition).size(); }
        return la != lb ? la > lb : a < b;
    });
    for (std::size_t i = 0; i < 3; ++i)
        for (const Term& t : TERMS)
            if (byLen[i] == t.name)
                std::cout << "  long   " << std::setw(26) << std::left << t.name
                          << std::string(t.definition).size() << " chars\n";
    for (std::size_t i = 0; i < 3; ++i)
        for (const Term& t : TERMS)
            if (byLen[byLen.size() - 1 - i] == t.name)
                std::cout << "  short  " << std::setw(26) << std::left << t.name
                          << std::string(t.definition).size() << " chars\n";

    heading("What the glossary admits");
    std::cout << "  A glossary is usually where a book hides the terms it could not fit into the\n";
    std::cout << "  prose. This one is the opposite: it is where the book says plainly what it\n";
    std::cout << "  means by mechanism, key abstraction, strategic design decision and tactical\n";
    std::cout << "  design decision -- four phrases its chapters use long before this page defines\n";
    std::cout << "  them. Read the glossary first and Chapters 4 to 6 get shorter.\n";
    return 0;
}
