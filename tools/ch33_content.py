#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Chapter 33 content: Applying Design Patterns."""

CHAPTER = 33
TITLE = "Applying Design Patterns"
PAGES = "1231\u20131262"

INTRO = """\n<p>A <b>design pattern</b> is a standard approach to program organization that solves a
general problem. Design patterns are less language-specific than are techniques: a technique
is a strategy particular to the C++ language, while a pattern is a more general strategy for
object-oriented design applicable to any object-oriented language &mdash; C++, C#, Java, or
Smalltalk. Patterns have names, and that is a big advantage: the name carries meaning and
helps to more easily communicate about solutions. With a few exceptions, this book follows
the terminology used in the seminal book <i>Design Patterns: Elements of Reusable
Object-Oriented Software</i>, by Erich Gamma et al. (Addison-Wesley Professional, 1994).
Once you are able to recognize the recurring object-oriented interactions that occur in a
program, finding an elegant solution often becomes a matter of selecting the appropriate
pattern to apply. This chapter briefly describes a small selection of the more important
patterns in detail and presents sample implementations: the strategy pattern, abstract
factory pattern, factory method pattern, adapter pattern, proxy pattern, iterator pattern,
observer pattern, decorator pattern, chain of responsibility pattern, and singleton
pattern.</p>"""

SECTIONS = [
    (3, "Introduction", INTRO, []),
    (3, "The Strategy Pattern",
     """\n<p>The strategy pattern enables you to swap out an algorithm, or strategy, that is used
to accomplish a certain task in favor of a different algorithm or strategy for accomplishing
the same task. The idea is that the general approach is the same, but the details of how each
step of the task is accomplished might differ. This pattern is often used to define several
algorithms to solve a particular problem and then select the appropriate one at run time. In
C++, a strategy is commonly implemented as an interface, or abstract base class, that is
injected into the code that needs it &mdash; a form of dependency inversion.</p>""", []),
    (4, "Example: A Logging Mechanism",
     """\n<p>The strategy-based logger example uses an interface, or abstract base class, called
<code>ILogger</code>. Any code that wants to log something uses this <code>ILogger</code>
interface. Subsequently, a concrete implementation of this interface is then injected into
any code that needs to be able to use the logging functionality. With this pattern, a unit
test can, for example, inject a special mock implementation for the <code>ILogger</code>
interface to verify that the right information gets logged. A huge advantage of this pattern
is that concrete loggers can easily be swapped without having to modify any library code;
client code simply passes in the logger it wants to use.</p>""", []),
    (4, "Implementation of a Strategy-Based Logger",
     """\n<p>This implementation provides a <code>Logger</code> class with the following features:
it is constructed with the name of a log file to which all messages are written; each message
is written with the log level prepended and then flushed to disk; and messages below the
current log level are suppressed. The <code>ILogger</code> interface defines an enumeration
for the different log levels (<code>Debug</code>, <code>Info</code>, <code>Error</code>), a
<code>setLogLevel()</code> member function, and a <code>log()</code> member function that
takes a message and its log level. The <code>Logger</code> class implements the interface,
open the log file in its constructor &mdash; throwing a <code>runtime_error</code> when it
cannot be opened &mdash; and writes a timestamped startup line.</p>""", []),
    (4, "Using the Strategy-Based Logger",
     """\n<p>Suppose you have a class called <code>Foo</code> that wants to use the logging
functionality. With the strategy pattern, a concrete <code>ILogger</code> instance is injected
into the class, for example through the constructor, which throws an
<code>invalid_argument</code> exception when handed a null pointer. When a <code>Foo</code>
instance is created, a concrete <code>Logger</code> is injected into it and used transparently
through the interface.</p>""", []),
    (3, "The Abstract Factory Pattern",
     """\n<p>The abstract factory pattern enables you to construct objects without specifying
their exact types. An abstract factory is an interface, or abstract base class, that defines
a set of factory member functions, one for each type of object that needs to be created.
Concrete factories implement these member functions to construct concrete objects. An example
is a furniture factory with a <code>createTable()</code> and a <code>createChair()</code>
member function: an oak furniture factory constructs oak tables and oak chairs, while a
mahogany furniture factory constructs mahogany ones. At first glance, factories seem to lead
to complicated designs &mdash; it appears that you are only adding another layer of
indirection to the program. However, a benefit of using factories is that they can be used
alongside class hierarchies to construct objects without knowing their exact type. As the
following example shows, factories can run parallel to class hierarchies, though they may
just as well create any number of concrete types.</p>""", []),
    (4, "Example: A Car Factory Simulation",
     """\n<p>Imagine a factory capable of producing cars. The factory creates the type of car
that is requested from it. First, a hierarchy is needed to represent several types of cars.
Figure 33.1 introduces an <code>ICar</code> interface with a virtual member function to
retrieve information about a specific car. The <code>Toyota</code> and <code>Ford</code> cars
derive from <code>ICar</code>, and finally, both <code>Ford</code> and <code>Toyota</code>
have a sedan and an SUV model. Figure 33.2 shows the corresponding factory hierarchy with an
<code>ICarFactory</code> interface whose concrete <code>ToyotaFactory</code> and
<code>FordFactory</code> classes create the matching car models.</p>""", []),
    (4, "Implementation of an Abstract Factory",
     """\n<p>The <code>ICar</code> interface declares a virtual destructor &mdash; always a
virtual destructor! &mdash; and a pure virtual <code>info()</code> member function returning a
string. The intermediate <code>Ford</code> and <code>Toyota</code> classes have concrete
sedan and SUV models that each override <code>info()</code> with their own name. The
<code>ICarFactory</code> interface simply exposes member functions to create a sedan or an SUV
without knowing any concrete factory or car. Then finally we have the concrete factories,
creating concrete car models. Only the <code>FordFactory</code> is shown; the
<code>ToyotaFactory</code> is similar.</p>""", []),
    (4, "Using an Abstract Factory",
     """\n<p>The following example shows how to use the implemented factories. It has a function
that accepts an abstract car factory and uses that to build both a sedan and an SUV and prints
out information about each produced car. This function has no idea about any concrete factory
or any concrete cars; it only uses interfaces. The <code>main()</code> function creates two
factories, one for Fords and one for Toyotas, and then asks the
<code>createSomeCars()</code> function to use each of these factories to create some
cars.</p>""", []),
    (3, "The Factory Method Pattern",
     """\n<p>With standard object-oriented programming, the one place where you would need to
specify the exact type is when you create the object &mdash; there you would need to call the
constructor for one concrete class or the other. You could not just say, &ldquo;I want a
car.&rdquo; The factory method pattern solves this with what is sometimes called a
<i>virtual constructor</i>: a parallel class hierarchy of factories in which a base class
defines a public non-virtual member function that forwards the work to a private virtual
member function. Derived factory classes override that virtual member function to build
specific concrete types. Clients see only the product interface and never name concrete
classes.</p>""", []),
    (4, "Example: A Second Car Factory Simulation",
     """\n<p>The first concept, a generic car that is drivable, is nothing new; it is standard
polymorphism. You could write an abstract <code>ICar</code> interface that defines a virtual
<code>drive()</code> member function. Both <code>Toyota</code> and <code>Ford</code> could be
implementing such an interface. A parallel class hierarchy of car factories then makes the
concrete type a private implementation detail. Figure 33.3 shows the <code>ICar</code> and
<code>CarFactory</code> hierarchies.</p>""", []),
    (4, "Implementation of a Factory Method",
     """\n<p>The <code>CarFactory</code> base class defines a public non-virtual
<code>requestCar()</code> member function that increments the number of cars produced and
returns the new car created by the private virtual <code>createCar()</code> member function;
it also provides a public member function to query the number of cars produced at each
factory. As you can see, the derived classes simply override <code>createCar()</code> to
return the specific type of car that they produce.</p>
<p>A more interesting example makes use of the virtual constructor idea to build a car in the
factory that has the fewest cars produced, regardless of whether the car you eventually get is
a Toyota or a Ford. To do this, you can create a new factory, called
<code>LeastBusyFactory</code>, that derives from <code>CarFactory</code> and that accepts a
number of other <code>CarFactory</code> objects in its constructor. As all
<code>CarFactory</code> classes have to do, <code>LeastBusyFactory</code> overrides the
<code>createCar()</code> member function. Its implementation finds the least busy factory in
the list of factories passed to the constructor &mdash; with
<code>ranges::min_element()</code> over the per-factory production counts &mdash; and asks
that factory to create a car.</p>""", []),
    (4, "Using a Factory Method",
     """\n<p>The usage example creates three <code>FordFactory</code> objects and one
<code>ToyotaFactory</code> object, preorders some cars from specific factories to get more
interesting results, and then creates a <code>LeastBusyFactory</code> that automatically
selects the least busy factory from a list of given factories. Building ten cars from the
least busy factory demonstrates how requests are distributed across the underlying concrete
factories.</p>""", []),
    (3, "Other Factory Patterns",
     """\n<p>The previous sections describe two concrete patterns related to factories: the
abstract factory pattern and the factory method pattern. There are other types of factories.
For example, a factory can also be implemented in a single class instead of a class
hierarchy. In that case, a single <code>create()</code> member function on the factory takes a
type or string parameter from which it decides which object to create, instead of delegating
that work to concrete subclasses. Such a function is commonly called a <i>factory
function</i>. This factory pattern does not provide dependency inversion and does not allow
customization of the construction process. A word processor that swaps language-specific
spell checkers and thesauri through <code>LanguageFactory</code> classes is another example
of factories at work.</p>
<p>An example of using a factory function is an alternative implementation of the pimpl
idiom. It provides a wall between the public interface and the concrete implementation of the
provided functionality. First, the publicly exposed interface declares an abstract
<code>Foo</code> with a static <code>create()</code> factory function and a protected default
constructor; then a hidden <code>FooImpl</code> class derives from <code>Foo</code>, and
<code>Foo::create()</code> returns a <code>unique_ptr&lt;Foo&gt;</code> to a fresh
<code>FooImpl</code>. Any client code that needs a <code>Foo</code> instance can create one
that way.</p>""", []),
    (3, "The Adapter Pattern",
     """\n<p>The adapter pattern enables you to convert the interface of an existing class into
an interface that a client expects. The existing class is called the adaptee, and the new
class that wraps it is called the adapter. The adapter translates between the two interfaces,
so client code can work with the adaptee through the interface it needs. This pattern is
often used to make an existing class work with a new library or framework without modifying
either one. The Standard Library uses the adapter pattern to implement containers like
<code>stack</code> and <code>queue</code> in terms of other containers, such as
<code>deque</code> and <code>list</code>.</p>""", []),
    (4, "Example: Adapting a Logger Class",
     """\n<p>For this adapter pattern example, let us assume a very basic <code>Logger</code>
class behind an <code>ILogger</code> interface. The <code>Logger</code> class has a
constructor, which outputs a line of text to the standard console, and a member function
called <code>log()</code> that writes the given message to the console prefixed with the
current system time and a log level.</p>
<p>One reason why you might want to write an adapter class around this basic
<code>Logger</code> class is to change its interface. Maybe you are not interested in the log
level and you would like to call the <code>log()</code> member function with just one
argument, the actual message. You might also want to change the interface to accept an
<code>std::string_view</code> instead of a string as the argument for the
<code>log()</code> member function.</p>""", []),
    (4, "Implementation of an Adapter",
     """\n<p>The first step in implementing the adapter pattern is to define the new interface
for the underlying functionality. This new interface is called <code>IAdaptedLogger</code>
and declares the desired interface: a single <code>log()</code> member function accepting just
a single argument of type <code>string_view</code>. The next step is to write the concrete
new logger class, <code>AdaptedLogger</code>, which implements
<code>IAdaptedLogger</code> so that it has the interface that you designed. The
implementation wraps a <code>Logger</code> instance, that is, it uses composition. The
constructor of the new class writes a line to the standard output to keep track of which
constructors are being called. The <code>log()</code> member function forwards the call to
the <code>log()</code> member function of the wrapped <code>Logger</code> instance,
converting the given <code>string_view</code> to a string, with the log level hard-coded as
<code>Info</code>.</p>""", []),
    (4, "Using an Adapter",
     """\n<p>Using the <code>AdaptedLogger</code> is just like using any logger with the new
interface. Creating one prints both constructors being called, and logging a message writes
it through the wrapped <code>Logger</code> with the <code>Info</code> level.</p>""", []),
    (3, "The Proxy Pattern",
     """\n<p>The proxy pattern enables you to provide a substitute, or placeholder, for another
object that controls access to that other object. A proxy class has the same interface as the
underlying object, so clients do not need to know that they are dealing with a proxy instead
of the real object. A proxy can hide undesirable semantics of the underlying object, such as
failures or expensive operations, or control access to it, for example to check access
rights.</p>""", []),
    (4, "Example: Hiding Network Connectivity Issues",
     """\n<p>Consider a networked game with a <code>Player</code> class that represents a person
on the Internet who has joined the game. The <code>Player</code> class includes functionality
that requires network connectivity, such as an instant messaging feature. If a player's
connection becomes unresponsive, the <code>Player</code> object representing that person can
no longer receive instant messages. Because you do not want to expose network problems to the
user, it may be desirable to have a separate class that hides the networked parts of a
<code>Player</code>. This <code>PlayerProxy</code> object would substitute for the actual
<code>Player</code> object. Either clients of the class would use the
<code>PlayerProxy</code> class at all times as a gatekeeper to the real
<code>Player</code> class, or the system would substitute a <code>PlayerProxy</code> when a
<code>Player</code> became unavailable. During a network failure, the
<code>PlayerProxy</code> object could still display the player's name and last known state
and could continue to function when the original <code>Player</code> object could not. Thus,
the proxy class hides some undesirable semantics of the underlying <code>Player</code>
class.</p>""", []),
    (4, "Implementation of a Proxy",
     """\n<p>The first step is defining an <code>IPlayer</code> interface containing the public
interface for a <code>Player</code>: <code>getName()</code> and a
<code>sendInstantMessage()</code> member function that sends an instant message to the player
over the network and returns the reply as a string. The <code>Player</code> class implements
the <code>IPlayer</code> interface; imagine that <code>sendInstantMessage()</code> requires
network connectivity to properly function and raises an exception if the network connection
is down. The <code>PlayerProxy</code> class also implements the <code>IPlayer</code> interface
and contains another <code>IPlayer</code> instance (the &ldquo;real&rdquo;
<code>Player</code>); the constructor takes ownership of the given player, and
<code>getName()</code> just forwards to the underlying player. The implementation of the
<code>sendInstantMessage()</code> member function checks the network connectivity and either
returns a default string or forwards the request. This hides the fact that the
<code>sendInstantMessage()</code> member function on the underlying <code>Player</code>
object raises an exception when the network connection is down.</p>""", []),
    (4, "Using a Proxy",
     """\n<p>If a proxy is well written, using it should be no different from using any other
object. For the <code>PlayerProxy</code> example, the code that uses the proxy could be
completely unaware of its existence. The following function, designed to be called when the
<code>Player</code> has won, could be dealing with an actual <code>Player</code> or a
<code>PlayerProxy</code>. The code is able to handle both cases in the same way because the
proxy ensures a valid result.</p>""", []),
    (3, "The Iterator Pattern",
     """\n<p>The iterator pattern separates the mechanism of traversing over a sequence of
elements from the code that processes those elements. The name comes from the English word
iterate, which means &ldquo;repeat.&rdquo; It applies to iterators because they repeat the
action of moving forward in a sequence to reach each new element. In the Standard Library, the
generic algorithms use iterators to access the elements of the containers on which they
operate. By defining a standard iterator interface, the Standard Library allows you to write
algorithms that can work on any container that supplies an iterator with the appropriate
interface. You can even provide several different iterators for a single data structure. This
allows an algorithm to navigate that data in different ways, for example, top-down and
bottom-up traversal for a tree data structure. Thus, iterators allow you to write generic
algorithms that can traverse the contents of a data structure without having to know anything
about the structure. Figure 33.6 shows an iterator as the central coordinator; operations
depend on iterators, and data objects provide iterators.</p>
<p>Chapter 25, Customizing and Extending the Standard Library, illustrates a detailed
example of how to implement a Standard Library-compliant iterator for a data structure, which
means that the iterator can be used by the generic Standard Library algorithms.</p>""", []),
    (3, "The Observer Pattern",
     """\n<p>The observer pattern is used to have observers be notified by observable objects
(= subjects). Concrete observers are registered with the observable object they are interested
in. When the observable object's state changes, it notifies all registered observers of this
change. The main benefit of using the observer pattern is that it decreases coupling. The
observable class does not need to know the concrete observer types that are observing
it.</p>""", []),
    (4, "Example: Exposing Events from Subjects",
     """\n<p>This example consists of generic-purpose events with a variadic number of
arguments. Subjects can expose specific events, for example an event raised when the
subject's data is modified, an event raised when the subject's data is deleted, and so
on.</p>""", []),
    (4, "Implementation of an Observable",
     """\n<p>First, a variadic class template <code>Event</code> is defined; variadic class
templates are discussed in Chapter 26, Advanced Templates. The class stores a map of
functions with a variadic number of arguments. An <code>addObserver()</code> member function
is provided to register a new observer in the form of a function that should be notified when
this event is raised. <code>addObserver()</code> returns an <code>EventHandle</code> that
subsequently can be passed to <code>removeObserver()</code> to unregister the observer. This
<code>EventHandle</code> is just a number that is increased with every registered observer.
Finally, the <code>raise()</code> member function notifies all registered observers that the
event has been raised.</p>
<p>Any class that wants to expose events on which observers can register themselves just
needs to provide register and unregister member functions. Thanks to the use of a variadic
class template, <code>Event</code> instances can be created with any number of parameters.
This allows an observable object to pass any relevant information to observers. The example
subject exposes a <code>Event&lt;int, double&gt;</code> data-modified event and an
<code>Event&lt;&gt;</code> data-deleted event.</p>""", []),
    (4, "Using an Observer",
     """\n<p>The following test code demonstrates how to use the implemented observer pattern.
A stand-alone global function <code>modified()</code> can handle modification events, and a
class <code>Observer</code> is capable of handling modification events as well &mdash; it
registers itself with the subject in its constructor and unregisters in its destructor.
Finally, we can construct an <code>ObservableSubject</code> instance and register some
observers. Raising the events notifies all registered observers; after unregistering the
global handler again, only the <code>Observer</code> instance still receives the modification
event.</p>""", []),
    (3, "The Decorator Pattern",
     """\n<p>The decorator pattern enables you to attach responsibilities to objects
dynamically. A decorator is an object that wraps another object and adds new functionality
before or after forwarding the work to the wrapped object. Because a decorator exposes the
same interface as the object it wraps, clients cannot tell the difference, and decorators can
be stacked to add several responsibilities to an object. For example, if you have a stream of
data that you are parsing and you reach data that represents an image, you could temporarily
decorate the stream object with an <code>ImageStream</code> object. The
<code>ImageStream</code> constructor would take the stream object as a parameter and would
have built-in knowledge of image parsing. Once the image is parsed, you could continue using
the original object to parse the remainder of the stream. The <code>ImageStream</code> acts as
a decorator because it adds new functionality (image parsing) to an existing object (a
stream).</p>""", []),
    (4, "Example: Defining Styles in Web Pages",
     """\n<p>As you may already know, web pages are written in a simple text-based structure
called HyperText Markup Language (HTML). In HTML, you can apply styles to a text by using
style tags, such as <code>&lt;b&gt;</code> and <code>&lt;/b&gt;</code> for bold and
<code>&lt;i&gt;</code> and <code>&lt;/i&gt;</code> for italic. The following line of HTML
displays the message in bold:</p>
<pre><code>&lt;b&gt;A party? For me? Thanks!&lt;/b&gt;</code></pre>
<p>The following line displays the message in bold and italic:</p>
<pre><code>&lt;i&gt;&lt;b&gt;A party? For me? Thanks!&lt;/b&gt;&lt;/i&gt;</code></pre>
<p>Paragraphs in HTML are wrapped in <code>&lt;p&gt;</code> and <code>&lt;/p&gt;</code>
tags. Here is an example:</p>
<pre><code>&lt;p&gt;This is a paragraph.&lt;/p&gt;</code></pre>
<p>Suppose you are writing an HTML editing application. Your users should be able to type in
paragraphs of text and apply one or more styles to them. You could make each type of
paragraph a new derived class, as shown in Figure 33.7, but that design is cumbersome and
would grow exponentially as new styles are added.</p>
<p>The alternative is to consider styled paragraphs not as types of paragraphs, but as
decorated paragraphs. This leads to situations like the one shown in Figure 33.8, where an
<code>ItalicParagraph</code> operates on a <code>BoldParagraph</code>, which in turn operates
on a <code>Paragraph</code>. The recursive decoration of objects nests the styles in code
just as they are nested in HTML.</p>""", []),
    (4, "Implementation of a Decorator",
     """\n<p>To start, you need an <code>IParagraph</code> interface with a pure virtual
<code>getHTML()</code> member function. The <code>Paragraph</code> class implements this
<code>IParagraph</code> interface by wrapping its text in <code>&lt;p&gt;</code> tags. To
decorate a <code>Paragraph</code> with zero or more styles, you need styled
<code>IParagraph</code> classes, each one constructible from an existing
<code>IParagraph</code>. This way, they can all decorate a <code>Paragraph</code> or a styled
<code>IParagraph</code>. The <code>BoldParagraph</code> class derives from
<code>IParagraph</code> and implements <code>getHTML()</code>. The key here is that since you
only intend to use it as a decorator, its single public non-copy constructor takes a
reference-to-const to an <code>IParagraph</code>. The <code>ItalicParagraph</code> class is
similar.</p>""", []),
    (4, "Using a Decorator",
     """\n<p>From the user's point of view, the decorator pattern is appealing because it is
easy to apply and is transparent once applied. A <code>BoldParagraph</code> behaves just like
a <code>Paragraph</code>. Keep in mind, though, that since a <code>BoldParagraph</code>
contains just a reference to an <code>IParagraph</code>, if you somehow change the text of
that <code>IParagraph</code>, that change will be visible through the
<code>BoldParagraph</code> as well. Stacking the decorators produces the nested HTML
tags.</p>""", []),
    (3, "The Chain of Responsibility Pattern",
     """\n<p>The chain of responsibility pattern is used when you have several objects that can
handle a request and you want to decouple the sender of the request from its receivers. The
request travels along a chain of potential receivers; each receiver either handles the
request or forwards it to the next receiver in the chain. The sender does not need to know
which object in the chain eventually handles the request. This pattern is common in event
handling systems, where an event bubbles up through a hierarchy of objects until one of them
handles it.</p>""", []),
    (4, "Example: Event Handling",
     """\n<p>Consider a graphical user interface with a hierarchy of objects: an
<code>Application</code> object contains <code>Window</code> objects, which contain
<code>Shape</code> objects. When the user clicks a mouse button, the click event should be
handled by the object that the user clicked. If that object cannot handle the event, the
event should bubble up to the next level in the hierarchy. This is a perfect use case for the
chain of responsibility pattern: the <code>Shape</code>, <code>Window</code>, and
<code>Application</code> objects form a chain of handlers for mouse button
events.</p>""", []),
    (4, "Implementation of a Chain of Responsibility",
     """\n<p>First, an <code>Event</code> enumeration is defined with the four mouse button
events. Next, a <code>Handler</code> base class is defined; it stores the next handler in
the chain and offers a protected <code>nextHandler()</code> member function that forwards a
message to it. The <code>Application</code>, <code>Window</code>, and <code>Shape</code>
classes are concrete handlers, all deriving from the <code>Handler</code> class. In this
example, <code>Application</code> handles only <code>RightMouseButtonDown</code> messages,
<code>Window</code> handles only <code>LeftMouseButtonUp</code> messages, and
<code>Shape</code> handles only <code>LeftMouseButtonDown</code> messages. If any of the
handlers receives a message it does not know about, it calls the next handler in the
chain.</p>""", []),
    (4, "Using a Chain of Responsibility",
     """\n<p>The chain is assembled by giving each handler a pointer to its successor: the
<code>Shape</code> passes unhandled messages to the <code>Window</code>, which passes them on
to the <code>Application</code>, which terminates the chain. Sending all four mouse button
events through the <code>Shape</code> shows the chain in action &mdash; each handler prints
its name as the message travels up the chain until it is handled.</p>
<p>A realistic event dispatcher first determines which object was clicked and gives it a
chance to handle the event, falling back to the window when no shape was clicked.</p>""", []),
    (3, "The Singleton Pattern",
     """\n<p>The singleton pattern ensures that a class has exactly one instance and provides a
global point of access to it. There are two approaches. The first approach uses a class with
only static member functions and data members; the single instance is a static data member
that is created at run time and can be accessed by anyone. However, this approach does not
prevent anyone from creating additional instances of the class, because its constructor is
still accessible. The second approach uses access control levels to regulate the creation and
access of one single instance of a class. This is a true singleton.</p>
<p>The classic description of the singleton pattern involves four participants: the singleton
class, which declares a static member function that lets clients access its unique instance
and whose constructor is hidden so that no other instances can be created; the single
instance itself; the clients that access the instance through the static member function; and
often a collaborator that the singleton uses for its work. Singletons are sometimes
criticized: they introduce global state into a program and can make unit testing harder,
because the single instance cannot easily be swapped for a mock.</p>""", []),
    (4, "Example: A Logging Mechanism",
     """\n<p>The second approach uses access control levels to regulate the creation and access
of one single instance of a class. This is a true singleton and illustrated with the example
of a <code>Logger</code> class, providing similar features as the strategy-based
<code>Logger</code> discussed earlier in this chapter.</p>""", []),
    (4, "Implementation of a Singleton",
     """\n<p>To build a true singleton in C++, you can use the access control mechanisms as
well as the <code>static</code> keyword. An actual <code>Logger</code> instance exists at run
time, and the class enforces that only one instance is ever instantiated. Clients can always
get a hold of that single instance through a static member function called
<code>instance()</code>. The copy and move constructors and copy and move assignment
operations are deleted, and the constructor and destructor are private, so no external code
can create or delete a <code>Logger</code>. The implementation is straightforward: once the
log file has been opened, each log message is written to it with a timestamp and the log
level prepended, and then flushed to disk. The constructor and destructor are called
automatically when the static instance of the <code>Logger</code> class in the
<code>instance()</code> member function is created and destroyed. The static local variable
in <code>instance()</code> is initialized in a thread-safe manner; if multiple threads can
concurrently call other member functions on the <code>Logger</code> class, then you should
make the <code>Logger</code> member functions themselves thread safe as well. See Chapter 27,
Multithreaded Programming with C++, for a detailed discussion of synchronization
mechanisms.</p>""", []),
    (4, "Using a Singleton",
     """\n<p>The singleton <code>Logger</code> class can be tested as follows. The log
filename needs to be set before the first call to <code>instance()</code>. The test sets the
log level to <code>Debug</code>, logs some messages, then sets the log level to
<code>Error</code>; now that the log level is set to <code>Error</code>, logging a
<code>Debug</code> message is ignored. After executing, the file <code>log.out</code>
contains the logged lines.</p>""", []),
    (3, "Summary",
     """\n<p>This chapter has given you just a taste of how patterns can help you organize
object-oriented concepts into high-level designs. A lot of design patterns are cataloged and
discussed on Wikipedia (en.wikipedia.org/wiki/Software_design_pattern). It is easy to get
lost with the sheer number of available patterns. The author recommends that you concentrate
on a few patterns that interest you and slowly build up your arsenal of patterns.</p>
<blockquote><p>The use of [design patterns] provides us in our daily lives with decisive
speed advantages for understanding complex structures. This is also why patterns found their
way into software development years ago. . . . Consistently applied patterns help us deal
with the complexity of source code.</p>
<p>&mdash;Carola Lilienthal, <i>Software Architecture Metrics</i>, O&rsquo;Reilly
Media</p></blockquote>
<p>This chapter covered the strategy, abstract factory, factory method, adapter, proxy,
iterator, observer, decorator, chain of responsibility, and singleton patterns &mdash; each
with a sample implementation you can use as a starting point in your own designs.</p>""", []),
    (3, "Exercises",
     """\n<p>By solving the following exercises, you can practice the material discussed in this
chapter. Solutions to all exercises are available with the code download on the book's
website at www.wiley.com/go/proc++6e. However, if you are stuck on an exercise, first reread
parts of this chapter to try to find an answer yourself before looking at the solution from
the website.</p>
<p>The concept of the exercises for this chapter is different compared to other chapters. The
following exercises briefly introduce new patterns and ask you to do research into those
patterns to learn more about them.</p>
<p><b>Exercise 33-1:</b> Although this chapter discussed a nice selection of patterns, there
are of course many more patterns available. One such pattern is the command pattern. It
encapsulates an operation or operations in an object. One major use case of this pattern is to
implement undoable operations. Use one of the patterns-related references in Appendix B,
Annotated Bibliography, to research and learn about the command pattern, or, alternatively,
start from the Wikipedia article, en.wikipedia.org/wiki/Software_design_pattern, to start
your research.</p>
<p><b>Exercise 33-2:</b> Another pattern is the facade pattern. With this pattern, you
provide an easy-to-use higher-level interface to hide the complexity of a subsystem. This
makes the subsystem easier to use. Research the facade pattern to learn more about it.</p>
<p><b>Exercise 33-3:</b> With the prototype pattern, you specify different kinds of objects
that can be created by constructing prototypical instances of those objects. These
prototypical instances are usually registered in some kind of registry. A client can then ask
the registry for the prototype of a specific kind of object and subsequently clone the
prototype for further use. Research the prototype pattern to learn more about it.</p>
<p><b>Exercise 33-4:</b> The mediator pattern is used to control the interactions between a
set of objects. It advocates loose coupling between the different subsystems in play.
Research the mediator pattern to learn more about it.</p>""", []),
]

FIGURES = {
    "Example: A Car Factory Simulation": [
        ("work/ch33/images/fig33_1_car_hierarchy.png",
         "FIGURE 33.1: The ICar car class hierarchy with Toyota and Ford sedan and SUV "
         "models."),
        ("work/ch33/images/fig33_2_factory_hierarchy.png",
         "FIGURE 33.2: The car factory class hierarchy with ToyotaFactory and "
         "FordFactory."),
    ],
    "Example: A Second Car Factory Simulation": [
        ("work/ch33/images/fig33_3_fm_classes.png",
         "FIGURE 33.3: The ICar and CarFactory hierarchies, with the factories' "
         "createCar() creating the matching car models."),
        ("work/ch33/images/fig33_4_toyota_objects.png",
         "FIGURE 33.4: The objects in a car dealer program using a ToyotaFactory."),
        ("work/ch33/images/fig33_5_ford_objects.png",
         "FIGURE 33.5: The same program, but with a FordFactory instead of a "
         "ToyotaFactory."),
    ],
    "The Iterator Pattern": [
        ("work/ch33/images/fig33_6_iterator.png",
         "FIGURE 33.6: An iterator as the central coordinator; operations depend on "
         "iterators, and data objects provide iterators."),
    ],
    "Example: Defining Styles in Web Pages": [
        ("work/ch33/images/fig33_7_bold_html.png",
         "FIGURE 33.7: A derived class per combination of styles grows "
         "exponentially."),
        ("work/ch33/images/fig33_8_bold_italic.png",
         "FIGURE 33.8: An ItalicParagraph operates on a BoldParagraph, which in turn "
         "operates on a Paragraph."),
    ],
}
