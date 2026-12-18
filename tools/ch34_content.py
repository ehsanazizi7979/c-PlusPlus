#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Chapter 34 content: Developing Cross-Platform and Cross-Language Applications."""

CHAPTER = 34
TITLE = "Developing Cross-Platform and Cross-Language Applications"
PAGES = "1263\u20131287"

INTRO = """\n<p>Code that works on multiple platforms and can be combined with other
technologies is more useful and more marketable than code that is tied to one platform
and one language. This chapter explains <b>cross-platform development</b> &mdash; how to
write code that runs on multiple platforms &mdash; and <b>cross-language development</b>
&mdash; how to mix different programming languages together. Cross-platform development
covers the architecture issues behind integer sizes, binary compatibility, address sizes,
and byte order, the implementation issues of compiler quirks, library differences, and
platform-specific features such as graphical user interfaces, networking, and OS events.
Cross-language development covers mixing C and C++, linking with compiled C code,
calling C++ code from C# and vice versa with C++/CLI, calling C++ code from Java with
the Java Native Interface (JNI), launching and calling scripts, and, when there is no
other way, inline assembly code.</p>"""

SECTIONS = [
    (3, "Introduction", INTRO, []),
    (3, "Cross-Platform Development",
     """\n<p>C++ is available on many different platforms: Windows, Linux, macOS, and
embedded systems; 32-bit and 64-bit architectures; big-endian and little-endian
processors; compilers from Microsoft, GCC, Clang, and others. If you want your code to
run on more than one of these platforms, you need to keep their differences in mind from
the start. This section examines the important issues in three groups: the architecture
issues, the implementation issues, and the platform-specific features that the C++
language and Standard Library do not provide.</p>""", []),
    (4, "Architecture Issues",
     """\n<p>The most fundamental portability problems come from the hardware architecture
itself: the number of bits used to represent data types, the size of a pointer, the
byte order used to store integers in memory, and the instruction set of the processor.
For each, you must decide whether your design depends on a particular answer, and if so,
how to abstract that dependency away.</p>""", []),
    (5, "Size of Integers",
     """\n<p>There are five standard signed integer types: <code>signed char</code>,
<code>short int</code>, <code>int</code>, <code>long int</code>, and
<code>long long int</code>. In this list, each type provides at least as much storage as
those preceding it in the list. The standard does give a few additional hints for the
size of these types, but never an exact size. The actual size is compiler-dependent.
Thus, if you want to write truly cross-platform code, you cannot rely on these
types.</p>
<p>Besides these core language integer types, the C++ Standard Library does define a
number of types that have clearly specified sizes, all defined in the <code>std</code>
namespace in <code>&lt;cstdint&gt;</code>, although some of the types are optional.
Here is an overview:</p>
<table>
<tr><th>TYPE</th><th>DESCRIPTION</th></tr>
<tr><td><code>int8_t</code><br><code>int16_t</code><br><code>int32_t</code><br><code>int64_t</code></td>
<td>Signed integers of which the size is exactly 8, 16, 32, or 64 bits. On exotic
platforms, some of these types might be absent. For example, if your exotic platform
doesn't support an 8-bit type, <code>int8_t</code> will simply be absent.</td></tr>
<tr><td><code>int_fast8_t</code><br><code>int_fast16_t</code><br><code>int_fast32_t</code><br><code>int_fast64_t</code></td>
<td>Signed integers with sizes of at least 8, 16, 32, or 64 bits. For these, the compiler
should use the fastest integer type it has that satisfies the requirements.</td></tr>
<tr><td><code>int_least8_t</code><br><code>int_least16_t</code><br><code>int_least32_t</code><br><code>int_least64_t</code></td>
<td>Signed integers with sizes of at least 8, 16, 32, or 64 bits &mdash; the smallest
such types that exist. These types are guaranteed always to exist, even on exotic
platforms. For example, a hypothetical platform with 24-bit bytes would alias both
<code>int_least8_t</code> and <code>int_least16_t</code> to its 24-bit
<code>char</code> type.</td></tr>
<tr><td><code>intmax_t</code></td>
<td>An integer type with the maximum size supported by the compiler.</td></tr>
<tr><td><code>intptr_t</code></td>
<td>An integer type big enough to store a pointer. This type is also optional, but most
compilers support it.</td></tr>
</table>
<p>There are also unsigned variants available, such as <code>uint8_t</code>,
<code>uint_fast8_t</code>, and so on.</p>
<p><b>NOTE</b> When writing cross-platform code, the author recommends using the
<code>&lt;cstdint&gt;</code> types instead of the basic integer types.</p>""", []),
    (5, "Binary Compatibility",
     """\n<p>As you probably already know, you cannot take a program compiled for a Core i7
computer and run it on a PowerPC-based Mac. These two platforms are not binary
compatible because their processors do not support the same set of instructions. When
you compile a C++ program, your source code is turned into binary instructions that the
computer executes. That binary format is defined by the platform, not by the C++
language. The solution is to ship a separate binary for each platform you support, and
to be careful with anything whose in-memory or on-disk representation is baked into your
binaries.</p>""", []),
    (5, "Address Sizes",
     """\n<p>The size of a pointer varies between platforms: 4 bytes on a 32-bit platform
and 8 bytes on a 64-bit platform. From a programmer's point of view, the upshot of
varying pointer sizes is that you cannot equate a pointer with either 4 or 8 bytes. More
generally, you need to be aware that most sizes are not prescribed by the C++ standard.
The standard only says that a <code>long</code> is at least as long as an
<code>int</code>, which is at least as long as a <code>short</code>, and so on.</p>
<p>The size of a pointer is also not necessarily the same as the size of an integer. For
example, on a 64-bit platform, pointers are 64-bit, but integers could be 32-bit.
Casting a 64-bit pointer to a 32-bit integer results in losing 32 critical bits! The
standard does define an <code>std::uintptr_t</code> type alias in
<code>&lt;cstdint&gt;</code> which is an integer type at least big enough to hold a
pointer. The definition of this type is optional according to the standard, but
virtually all compilers support it.</p>""", []),
    (5, "Byte Order",
     """\n<p>The example stores 513 in a 2-byte <code>short</code>. In little-endian form,
the bytes in memory are reversed with respect to big-endian form, so the same in-memory
bytes are interpreted differently by different processors. The Standard Library includes
the <code>std::endian</code> enumeration, defined in <code>&lt;bit&gt;</code>, which can
be used to determine whether the current system is a big- or little-endian system. When
data is exchanged over a network, it is customary to use big-endian encoding and convert
as necessary.</p>""", []),
    (4, "Implementation Issues",
     """\n<p>Even for the same architecture, not all compilers and Standard Library
implementations behave exactly the same. As a professional developer you need a strategy
for coping with compiler quirks and extensions, differences between Standard Library
implementations, and the fact that most of your verification happens on a single
toolchain.</p>""", []),
    (5, "Compiler Quirks and Extensions",
     """\n<p>Most compilers support language extensions that are not part of the C++
standard. For example, some compilers accept variable-length arrays on the stack, which
is not a standard language feature. If there is a chance that you will switch compilers
at some point, you should see if your compiler has a strict mode where it avoids using
such extensions &mdash; compiling the example with the <code>-pedantic</code> flag
passed to <code>g++</code> yields a warning. The C++ specification allows for a certain
type of compiler-defined language extension through the <code>#pragma</code> mechanism.
<code>#pragma</code> is a preprocessor directive whose behavior is defined by the
implementation. If the implementation does not understand the directive, it ignores it.
For example, some compilers allow the programmer to turn compiler warnings off
temporarily with <code>#pragma</code>.</p>""", []),
    (5, "Library Implementations",
     """\n<p>Just like compilers, Standard Library implementations can differ from each
other. They can have bugs, they can support extensions, and they can implement
unspecified behavior differently. If you need to support multiple platforms, test your
code with the Standard Library implementation of each of them.</p>""", []),
    (5, "Handling Different Implementations",
     """\n<p>As discussed in the previous sections, not all compilers and Standard Library
implementations behave exactly the same. As a developer, you are most likely using a
single toolchain &mdash; a single compiler with a single Standard Library
implementation. It is unlikely that you will personally verify all your code changes
with all toolchains that your product must build with. The solution: continuous
integration and automated testing.</p>
<p>You should set up a continuous integration environment that automatically builds all
code changes on all toolchains that you need to support. The moment a build breaks on one
of the toolchains, the developer who broke the build should automatically be informed.
Not all development environments use the same project files to describe all the source
files, compiler switches, and so on. If you need to support multiple environments,
manually maintaining separate project files for each is a maintenance nightmare. Instead,
it is better to use a single type of project file or single set of build scripts that can
then automatically be transformed to concrete project files or concrete build scripts for
specific toolchains. One such tool is called CMake. Once the continuous integration
environment produces a build, automated testing should be triggered for that build, and
if something goes wrong, the developer should automatically be informed.</p>""", []),
    (4, "Platform-Specific Features",
     """\n<p>C++ is a great general-purpose language. Thanks to the Standard Library, the
language is packed with so many features that a casual programmer could happily code in
C++ for years without going beyond what is built in. However, professional programs
require facilities that C++ does not provide. These are several important features that
are provided by the platform or third-party libraries, not by the C++ language or the C++
Standard Library:</p>
<p>&#9656; <b>Graphical user interfaces</b>: most commercial programs run on an operating
system with clickable buttons, movable windows, and hierarchical menus. C++, like C, has
no notion of these elements; use platform-specific libraries or third-party libraries
such as wxWidgets, Qt, and Uno that provide an abstraction layer across many target
platforms.</p>
<p>&#9656; <b>Networking</b>: C++ does not yet provide a mechanism for networking,
though several standard libraries exist. The most common means is through
<i>sockets</i>; there are also third-party networking libraries that provide a
networking abstraction layer. Choosing a networking library that is IP-version
independent is better than one that only supports IPv4.</p>
<p>&#9656; <b>OS events and application interaction</b>: in pure C++ code, there is
little interaction with the surrounding operating system and other applications. For
example, operations such as copy and paste are not directly supported in C++; use
platform-provided or third-party libraries such as wxWidgets and Qt.</p>""", []),
    (3, "Cross-Language Development",
     """\n<p>C++ is a terrific general-purpose language, but it is not the best solution to
every problem. For some tasks, other languages &mdash; C, C#, Java, scripting languages,
or even assembly &mdash; are a better fit, or you have existing investments in them.
There is no need to limit yourself to just one language in a single project. This
section shows how C++ code can interact with other languages and environments.</p>""", []),
    (4, "Mixing C and C++",
     """\n<p>As you already know, the C++ language is almost a superset of the C language.
Most C code can easily be converted to C++, but there are a few things to keep in mind.
A handful of C features are not supported by C++; for example, C supports variable-length
arrays (VLAs), while C++ does not. Other things to keep in mind are the use of reserved
words. In C, the term <code>class</code> has no particular meaning and can be used as a
variable name &mdash; that program compiles and runs in C but yields an error when
compiled as C++. When you translate, or port, a program from C to C++, these are the
types of errors you will face. Fortunately, the fixes are usually quite simple.</p>
<p>On the other hand, every C++ compiler is also a C compiler. There is no reason to
compile &ldquo;C as C++&rdquo;; you can just compile &ldquo;C as C&rdquo;. If your
project consists of a mixture of C and C++, you can simply link the C and C++ object
files together into the final executable. This ease of incorporating C code in a C++
program comes in handy when you encounter a useful library or legacy code that was
written in C. Functions and classes work just fine together: a class member function can
call a function, and a function can make use of objects.</p>""", []),
    (4, "Shifting Paradigms",
     """\n<p>Imagine that you are writing a web browser in C++, but you are using a
networking library that has a C-style API. Before you build an object-oriented wrapper
for this library, take a look at how it might be used as-is to gain an understanding of
its actual usage. A possible way to make the library more object-oriented is to provide
a single abstraction that recognizes the commonality between looking up a host,
connecting to the host, and retrieving a web page. A good object-oriented wrapper hides
the needless complexity of the <code>HostHandle</code> and
<code>ConnectionHandle</code> types.</p>
<p>To start, the <code>HostRecord</code> class wraps the functionality of looking up a
host. It is an RAII class. Its constructor uses <code>lookupHostByName()</code> to
perform the lookup. The <code>unique_ptr</code> data member uses a custom deleter to
automatically free the retrieved <code>HostHandle</code> by calling
<code>freeHostHandle()</code>. Next, a <code>WebHost</code> class is implemented that
uses the <code>HostRecord</code> class, creates a connection to a given host, and
supports retrieving webpages. It is also an RAII class; when the <code>WebHost</code>
object is destroyed, it automatically closes the connection to the host. The
<code>getPage()</code> member function calls <code>retrieveWebPage()</code> and
immediately stores the result in a <code>unique_ptr</code> with a custom deleter,
<code>freeWebPage()</code>.</p>
<p>The <code>WebHost</code> class effectively encapsulates the behavior of a host and
provides useful functionality without unnecessary calls and data structures, and it
makes the common case easy for the client programmer. By providing an abstraction, you
can change the underlying implementation without affecting client code, and you can
provide additional features such as connection reference counting, automatically closing
connections after a specific time to adhere to the HTTP specification, and automatically
reopening the connection on the next <code>getPage()</code> call.</p>""", []),
    (4, "Linking with C Code",
     """\n<p>The previous examples assume that you have the raw C source code to work with.
If you only have compiled C code, perhaps in the form of a library, you can still use it
in your C++ program, but you need to take a few extra steps. First, you need to know
about <i>name mangling</i>. To implement function overloading, the complex C++ namespace
is &ldquo;flattened&rdquo;; all C++ compilers perform an operation that is the logical
equivalent of generating mangled names for each overload, for example
<code>myFunc_double</code> and <code>myFunc_int</code>, and Microsoft VC++ generates
complex vendor-specific encodings such as <code>?myFunc@@YAXN@Z</code>. The C++ standard
does not specify how function overloading should be implemented on a given platform, so
there is no standard for name mangling algorithms. In C, function overloading is not
supported, so C compiler names are quite simple.</p>
<p>To link against a C library, it is necessary to tell the C++ compiler to not mangle
that name. This is done by using the <code>extern &quot;C&quot;</code> qualification
both in the header file and, if your library source is in C++, at the definition site.
The syntax can be applied to single declarations or wrapped around a block of
declarations. Some compilers support other language designators such as
<code>&quot;Fortran&quot;</code>, <code>&quot;Pascal&quot;</code>, and
<code>&quot;Ada&quot;</code>, though in practice many compilers only support
<code>&quot;C&quot;</code>. A more common pattern for using <code>extern</code> is at
the header level: the author of a C library's header file should condition it on whether
it is being compiled for C or C++, using the <code>__cplusplus</code> symbol that a C++
compiler predefines. The same header file can then be used by both C and C++
clients.</p>""", []),
    (4, "Calling C++ Code from C#",
     """\n<p>Suppose you have a useful C++ function and you want to call it from a C#
program. The C++ function is written as normal and compiled into a dynamic library; the
example uses <code>extern &quot;C&quot;</code> and
<code>__declspec(dllexport)</code> to tell the linker that this function should be made
available to clients of the library &mdash; this is the way you do it with Microsoft
Visual C++, other linkers might use a different mechanism to export functions. Keep in
mind that you are implementing a function in a library, not writing a program, so you do
not need a <code>main()</code> function.</p>
<p>Next, in C#, you define the function prototype and tell C# where it can find the
implementation of the function, with a <code>[DllImport]</code> statement, assuming you
have compiled the library as <code>HelloCpp.dll</code>. The first line is saying that C#
should import this function from a library called <code>HelloCpp.dll</code> and that it
should use Unicode strings; the second line specifies the actual prototype of the
function.</p>""", []),
    (4, "Use C# Code from C++ and C++ from C# with C++/CLI",
     """\n<p>With Microsoft C++/CLI you can go in both directions. One example defines a
<code>MyClass</code> class in C# and shows how to use that C# class from C++/CLI code
with <code>gcnew</code>. The other direction wraps C++ code in a managed
<code>public ref class</code>, a <code>MyCppRefClass</code> in the
<code>MyCppLibrary</code> namespace, which can then be instantiated and called from C#.
The basics are not that complicated, but these examples all use primitive datatypes such
as <code>double</code>. It starts to become more complicated if you need to work with
non-primitive datatypes such as strings, vectors, and so on, because then you need to
start marshaling objects between C# and C++/CLI, and vice versa.</p>""", []),
    (4, "Calling C++ Code from Java with JNI",
     """\n<p>The Java Native Interface (JNI) lets Java programs call native code written in
C++ (and other languages). First you write a Java program with a method declared with the
<code>native</code> keyword whose implementation will be written in C++, and a static
block that loads the shared library implementing it &mdash; for example
<code>hellocpp.so</code> on Linux systems, or <code>hellocpp.dll</code> on Windows
systems. You compile the Java program and run <code>javah</code> to generate a working
C/C++ header file containing a C function definition for
<code>Java_HelloCpp_callCpp()</code>, which your C++ program implements after including
<code>jni.h</code> and the generated header. The C++ implementation can make full use of
the C++ language. Finally you compile the C++ code into a shared library and run the Java
program, which prints its greeting and then the greeting from the C++ code.</p>""", []),
    (4, "Calling Scripts from C++ Code",
     """\n<p>Today, many Unix programmers still insist on using scripts as a form of
subroutine call. To enable these kinds of interoperabilities, C++ provides the
<code>std::system()</code> function defined in <code>&lt;cstdlib&gt;</code>. It requires
only a single argument, a string representing the command you want to execute. However,
there are significant risks to this approach: if there is an error in the script, the
caller may or may not get a detailed error indication, and the <code>system()</code>
call is exceptionally heavy-duty because it has to create an entire new process to
execute the script. This may ultimately be a serious performance bottleneck in your
application.</p>
<p>Using <code>system()</code> to launch scripts is not further discussed in this text.
In general, you should explore the features of C++ libraries to see if there are better
ways to do something. There are some platform-independent wrappers around a lot of
platform-specific libraries, for example, the Boost Asio library, which provides
portable networking and other low-level I/O. If you need to work with a filesystem, you
can use the platform-independent <code>&lt;filesystem&gt;</code> API available as part
of the C++ Standard Library since C++17. Launching a Perl script to process some textual
data may not be the best choice; using the regular expressions library of C++ might be a
better choice for your string processing needs.</p>""", []),
    (4, "Calling C++ Code from Scripts",
     """\n<p>C++ contains a built-in general-purpose mechanism to interface with other
languages and environments. You have already used it many times, probably without paying
much attention to it &mdash; it is the arguments to and return value from the
<code>main()</code> function. C and C++ were designed with command-line interfaces in
mind. The <code>main()</code> function receives the arguments from the command line and
returns a status code that can be interpreted by the caller. In a scripting environment,
arguments to and status codes from your program can be a powerful mechanism that allows
you to interface with the environment.</p>
<p>The example strategy is to loop over every line of a file, <code>userlog.txt</code>,
looking for lines that contain a password prompt. The script writes a new file,
<code>userlog.out</code>, which contains the same text as the source file, except that
all passwords are encrypted. When a match is found, the script calls the
<code>encryptString</code> program with the detected password to obtain an encrypted
version of it; the result status code is checked and the script quits immediately if
there is a problem. The only other required piece is the actual C++ program:
<code>main()</code> accepts the string that should be encrypted as an argument, checks
<code>argc</code> before accessing an element of <code>argv</code>, and returns 0 for
success and non-0 for failure, as is standard in Linux.</p>""", []),
    (4, "Calling Assembly Code from C++",
     """\n<p>In case you need it, the keyword <code>asm</code> can be used by a C++
compiler to allow the programmer to insert raw assembly code. The keyword is part of the
C++ standard, but its implementation is compiler-defined. Sometimes the support for the
<code>asm</code> keyword depends on your target architecture, and sometimes a compiler
uses a non-standard keyword instead: Microsoft Visual C++ 2022 does not support the
<code>asm</code> keyword; it supports the <code>__asm</code> keyword when compiling in
32-bit mode, and does not support inline assembly at all when compiling in 64-bit
mode.</p>
<p>Assembly code can be useful in some applications, but the author does not recommend
it for most programs. There are several reasons to avoid assembly code: your code is no
longer portable to another processor once you start including assembly code for your
platform, and assembly code is not known for its readability. Instead of inline
assembly, declare the function <code>extern &quot;C&quot;</code> so the C++ name mangling
is suppressed, and write a separate module in assembly code that performs the function
more efficiently. The advantage of a separate module is that there is both a
&ldquo;reference implementation&rdquo; in C++ that is platform-independent, and also a
platform-specific high-performance implementation in raw assembly code. You would write
this module in assembly code and run it through an assembler, rather than using the
inline <code>asm</code> keyword in C++.</p>""", []),
    (3, "Summary",
     """\n<p>If you take away one point from this chapter, it should be that C++ is a
flexible language. It exists in the sweet spot between languages that are too tied to a
particular platform, and languages that are too high-level and generic. Rest assured
that when you develop code in C++, you are not locking yourself into the language
forever. C++ can be mixed with other technologies and has a solid history and code base
that will help guarantee its relevance in the future.</p>
<p>In Part V of this book, the author discussed software engineering methods, writing
efficient C++, testing and debugging techniques, design techniques and patterns, and
cross-platform and cross-language application development. This is a terrific way to end
your journey through professional C++ programming because these topics help good C++
programmers become great C++ programmers. By thinking through your designs,
experimenting with different approaches in object-oriented programming, selectively
adding new techniques to your coding repertoire, and practicing testing and debugging
techniques, you will be able to take your C++ skills to the professional level.</p>""", []),
    (3, "Exercises",
     """\n<p>By solving the following exercises, you can practice the material discussed in
this chapter. Solutions to all exercises are available with the code download on the
book's website at www.wiley.com/go/proc++6e. However, if you are stuck on an exercise,
first reread parts of this chapter to try to find an answer yourself before looking at
the solution from the website.</p>
<p><b>Exercise 34-1:</b> Write a program that outputs the sizes of all standard C++
integer types. If possible, try to compile and execute it with different compilers on
different platforms.</p>
<p><b>Exercise 34-2:</b> This chapter introduces the concept of big- and little-endian
encoding of integer values. It also explained that over a network, it is recommended to
always use big-endian encoding and to convert as necessary. Write a program that can
convert 16-bit unsigned integers between little- and big-endian encoding in both
directions. Pay special attention to the data types you use. Write a
<code>main()</code> function to test your function.<br>
<b>Bonus exercise:</b> Can you do the same for 32-bit integers?</p>
<p><b>Exercise 34-3:</b> The networking example in the Shifting Paradigms section
showing how to use a C-style API with C++ might be a bit abstract. It does not present
an entire implementation as that would require networking code which is neither provided
by the C nor the C++ Standard Library. In this exercise, let us look at a much smaller
C-style library that you might want to use in your C++ code. The C-style library
basically consists of two functions. The first function,
<code>reverseString()</code>, allocates a new string and initializes it with the reverse
of a given source string. The second function, <code>freeString()</code>, frees the
memory allocated by <code>reverseString()</code>. How would you use this
&ldquo;library&rdquo; from your C++ code?</p>
<p><b>Exercise 34-4:</b> All examples about mixing C and C++ code in this chapter have
been about calling C code from C++. Of course, the opposite is also possible when
limiting yourself to data types known by C. In this exercise, you will combine both
directions. Write a C function called <code>writeTextFromC(const char*)</code> that
calls a C++ function called <code>writeTextFromCpp(const char*)</code> that uses
<code>std::println()</code> to print out the given string to the standard output. To
test your code, write a <code>main()</code> function in C++ that calls the C function
<code>writeTextFromC()</code>.</p>""", []),
]

FIGURES = {}
