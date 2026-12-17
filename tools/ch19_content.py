"""Chapter 19: Function Pointers, Function Objects, and Lambda Expressions
Book pages 813-841. Source of truth: work/ch19/ (prose.txt, code_blocks.json).
Same structure as previous chapters: (level, title, summary_html, [callouts]).
No figures and no tables in this chapter.
"""

INTRO = """
<p>Functions in C++ are first-class functions: they can be used like normal variables &mdash;
passed as arguments to other functions, returned from functions, and assigned to variables. A
<em>callback</em> represents something that can be called to customize the behavior of another
function: a function pointer, a function object (functor), or a lambda expression. This chapter
dissects all three, plus the adapters and wrappers that glue them together &mdash; the exact
machinery many Standard Library algorithms rely on in the next chapter.</p>
<ul class="chapter-bullets">
  <li><strong>Function pointers</strong> &mdash; typed addresses of functions; the
  <code>findMatches()</code> higher-order function with matchers and handlers, its improved
  function-template version, and loading functions from Windows DLLs with
  <code>LoadLibrary()</code>/<code>GetProcAddress()</code>.</li>
  <li><strong>Pointers to member functions and data members</strong> &mdash; per-object pointers
  that must be dereferenced with <code>.*</code>/<code>-&gt;*</code> and never convert to ordinary
  function pointers.</li>
  <li><strong>Function objects</strong> &mdash; classes overloading <code>operator()</code> that
  can keep state between calls; the standard functors (arithmetic, transparent, comparison,
  logical, bitwise) and the adapters <code>bind()</code>,
  <code>bind_front()</code>/<code>bind_back()</code>, <code>not_fn()</code>, and
  <code>mem_fn()</code>.</li>
  <li><strong>Polymorphic function wrappers</strong> &mdash; <code>std::function</code> and the
  move-only C++23 <code>std::move_only_function</code> for storing any callable.</li>
  <li><strong>Lambda expressions</strong> &mdash; anonymous inline functions: full syntax and
  closure desugarings, capture lists and capture defaults, this-capture, init/move captures,
  generic and templated lambdas, lambdas as parameters and return values, unevaluated contexts,
  default construction/copy/assignment, and C++23 recursive lambdas and
  <code>invoke()</code>.</li>
</ul>
"""

SECTIONS = [
    (3, "Function Pointers", """
<p>Every function lives at a particular address in memory. In C++, you can use functions as data:
take the address of a function and use it like a variable. Function pointers are typed according
to the parameter types and return type of compatible functions, so only functions with a matching
signature can be assigned. A term that often comes up in this context is a <em>callback</em>,
representing something that can be called &mdash; a function pointer, a function object, or a
lambda expression &mdash; passed to other functions to customize their behavior.</p>
<p>The following pages build up a small higher-order <code>findMatches()</code> example first with
plain function pointers, then as a function template, and finally show how function pointers are
used with Windows DLLs.</p>
""", []),

    (4, "findMatches() Using Function Pointers", """
<p>Type aliases let you name a family of functions with given characteristics. Two aliases define
the callbacks for the example: a <em>matcher</em> that compares two integers and a <em>match
handler</em> called for every matching position. With those aliases, <code>findMatches()</code>
takes two callbacks as parameters &mdash; a function that accepts other functions as parameters
is called a <em>higher-order function</em>.</p>
<p>Two matcher functions (<code>intEqual()</code>, <code>bothOdd()</code>) and one handler
(<code>printMatch()</code>) are passed to <code>findMatches()</code>. The <code>&amp;</code> when
taking the address of a function is optional &mdash; the compiler knows you mean to take its
address. Because the comparison is performed by a callback, the same algorithm can compare values
on equality, on parity, or anything else, simply by passing a different matcher.</p>
""", []),

    (4, "findMatches() As a Function Template", """
<p>The same algorithm can be written as a function template whose <code>Matcher</code> and
<code>MatchHandler</code> template type parameters are constrained with the
<code>predicate</code> and <code>invocable</code> concepts. Calling it is exactly the same as
calling the earlier versions. This template version is actually the recommended way to implement
such a function, instead of using explicit function pointer parameters.</p>
<p>It should be clear by now that callbacks allow you to write very generic and configurable
code. It&rsquo;s exactly such use of callbacks that makes many Standard Library algorithms
(discussed in Chapter 20, &ldquo;Mastering Standard Library Algorithms&rdquo;) so powerful.</p>
""", []),

    (4, "Windows DLLs and Function Pointers", """
<p>One common use case for function pointers is to obtain a pointer to a function in a dynamic
link library. A DLL is basically a library consisting of code and data that can be used by any
program; the Windows User32 DLL, for example, provides a function to show a message box on the
screen. Details of Windows DLLs are outside the scope of a platform-independent C++ book, but the
example is a good illustration of function pointers in general.</p>
<p>The library is loaded at run time only when needed, using <code>LoadLibrary()</code>. To call
<code>MessageBoxA</code> from the library you need its prototype: an owning window (can be
<code>NULL</code>), the message string, the window title, and configuration flags such as which
buttons and which icon to show. After defining a type alias for that prototype, you can get a
pointer to the function in the library with <code>GetProcAddress()</code>, and call it like any
other function through the pointer.</p>
""", []),

    (3, "Pointers to Member Functions (And Data Members)", """
<p>It is perfectly legitimate in C++ to take the addresses of class data members and member
functions in order to obtain pointers to them. However, you cannot access a member through such a
pointer without an object: members exist on a per-object basis. When you want to call member
functions or access data members via a pointer, you must dereference the pointer with a specific
object, using the <code>.*</code> and <code>-&gt;*</code> operators. The example shows all the
supported spellings: the full <code>int (Employee::*functionPtr)() const</code> syntax,
<code>using</code> type aliases for member function pointers, and <code>auto</code>.</p>
<p>Pointers to member functions and data members won&rsquo;t come up often during day-to-day
programming. However, keep in mind that you cannot dereference a pointer to a member function
without an object, and that such a pointer can never be converted to a normal function pointer,
so you cannot pass it to an API that requires a function pointer, which simply won&rsquo;t work.
Function objects, explained next, provide a much more elegant solution in many cases.</p>
""", []),

    (3, "Function Objects", """
<p>You can overload the function call operator <code>operator()</code> in a class such that
objects of the class can be used in place of function pointers. These objects are called
<em>function objects</em>, or <em>functors</em> for short. The benefit of using a function object
instead of a simple function is that a function object can keep state between calls to it.</p>
""", []),

    (4, "Writing Your First Function Object", """
<p>To make any class a function object, you just have to provide an overload for the function
call operator. The book&rsquo;s <code>IsLargerThan</code> class compares values against a
threshold stored in a data member: the constructor stores the value to compare with, and the
overloaded <code>operator()</code> does the comparison. Marking <code>operator()</code> as
<code>const</code> is not strictly necessary in this example, but as the next chapter explains,
for most Standard Library algorithms it is required, because the algorithms call const
invocations of the functor; doing so also allows the compiler to better optimize the code.</p>
""", []),

    (4, "Function Objects in the Standard Library", """
<p>The C++ Standard Library provides several predefined functor classes in the
<code>&lt;functional&gt;</code> header, useful as parameters to customize an algorithm&rsquo;s
behavior. The deprecated binder and negator classes from earlier standards are removed since
C++17; avoid anything marked deprecated and use the modern replacements listed below.</p>
<ul class="chapter-bullets">
  <li><strong>Arithmetic Function Objects.</strong> <code>plus</code>, <code>minus</code>,
  <code>multiplies</code>, <code>divides</code>, <code>modulus</code>, and <code>negate</code>
  are parametrized on the type of the operands and wrap the actual operators. They take one or
  two parameters of the template type, perform the operation, and return the result. Because
  they are objects, you can pass them as callbacks to other functions, which you cannot do
  directly with the arithmetic operators. The book&rsquo;s <code>accumulateData()</code> accepts
  any operation as its last parameter; <code>geometricMean()</code> passes
  <code>multiplies&lt;int&gt;{}</code> to it.</li>
  <li><strong>Transparent Operator Functors.</strong> C++ supports transparent operator functors
  (<code>plus&lt;&gt;</code>, <code>less&lt;&gt;</code>, <code>greater_equal&lt;&gt;</code>,
  &hellip;) which allow you to omit the template type argument. An important feature is that they
  are <em>heterogeneous</em>: their parameters can be of different types. Besides being more
  concise than the non-transparent functors, they have real functional advantages: no implicit
  conversions with possible loss of data (and no compiler warnings about them), and improved
  performance in containers, as shown below.</li>
  <li><strong>Comparison Function Objects.</strong> All standard comparison operations
  (<code>equal_to</code>, <code>not_equal_to</code>, <code>less</code>, <code>greater</code>,
  <code>less_equal</code>, <code>greater_equal</code>, <code>compare_three_way</code>) are
  available as function objects. Container adapters such as <code>priority_queue</code> use a
  comparator to order their elements &mdash; <code>less&lt;&gt;</code> yields a max-first queue,
  <code>greater&lt;&gt;</code> a min-first queue. Ordered associative containers accept a
  comparator type too; using a transparent comparator there enables <em>heterogeneous
  lookups</em>: querying <code>set&lt;string, less&lt;&gt;&gt;</code> with
  <code>find("Key"sv)</code> avoids constructing a temporary <code>string</code> key (an unwanted
  copy), unlike with <code>less&lt;string&gt;</code>. For unordered associative containers a
  transparent setup is more involved: you need a custom hash functor and transparent key-equality
  type (C++23 adds support via heterogeneous <code>Hash</code> and <code>KeyEqual</code> template
  parameters).</li>
  <li><strong>Logical Function Objects.</strong> <code>logical_and</code>,
  <code>logical_or</code>, and <code>logical_not</code> wrap the logical operators; the
  <code>allTrue()</code> example combines them with <code>accumulate</code>. For algorithms on
  ranges, prefer the algorithms (Chapter 20) that perform the same operations but benefit from
  short-circuiting (Chapter 1), so they are more performant.</li>
  <li><strong>Bitwise Function Objects.</strong> <code>bit_and</code>, <code>bit_or</code>,
  <code>bit_xor</code>, <code>bit_not</code>, <code>shift_left</code>, and
  <code>shift_right</code> wrap the bitwise operators; for example, to combine the bits of all
  values in a container.</li>
  <li><strong>Adapter Function Objects &mdash; Binders.</strong> When a standard function
  object&rsquo;s signature doesn&rsquo;t match your requirements, adapter function objects adapt
  function objects, function pointers &mdash; basically any callable &mdash; and provide a
  modicum of support for functional composition. <code>std::bind()</code> creates a function
  object from any callable: you can bind parameters to fixed values and even rearrange parameters
  with <code>std::placeholders::_1, _2, &hellip;</code> for arguments supplied later. Be aware
  that <code>bind()</code> stores <em>copies</em> of bound arguments &mdash; a bound
  <code>int</code> is not incremented by a callee expecting <code>int&amp;</code>; wrap it in
  <code>std::ref()</code> to pass it by reference. With overloaded functions you must select the
  overload by casting to the right function pointer type. Binding a member function works by
  passing the member pointer plus the object (or its address) as first bound argument. You can
  also bind parameters of standard function objects, e.g.
  <code>bind(greater_equal&lt;&gt;{}, _1, 100)</code>. C++23 adds <code>bind_front()</code> and
  <code>bind_back()</code>, which wrap a callable and bind its first (or last) n arguments to
  given values. The old <code>bind1st()</code>/<code>bind2nd()</code> are deprecated since
  C++17 &mdash; use lambda expressions instead.</li>
  <li><strong>Adapter Function Objects &mdash; Negator.</strong> <code>std::not_fn()</code>
  creates a callable that wraps another callable and inverts the result of every call. The older
  <code>unary_negate</code>/<code>binary_negate</code> and
  <code>not1()</code>/<code>not2()</code> are deprecated; they are not further discussed and you
  should avoid them.</li>
  <li><strong>Adapter Function Objects &mdash; Calling Member Functions.</strong> Passing a
  pointer to a class member function as a callback to an algorithm is awkward: a member function
  pointer must be called in the context of an object, so its call syntax differs. The book wraps
  <code>string::empty()</code> as a matcher via <code>std::mem_fn()</code>, combined with
  <code>not_fn()</code> to invert the result (note you must write
  <code>&amp;string::empty</code> &mdash; the <code>&amp;string::</code> part is not optional).
  The book recommends using lambda expressions instead, in a more elegant and readable way.</li>
</ul>
""", [
    ('Warning', """<p>The arithmetic function objects are just wrappers around the arithmetic
operators. To use them on objects of a certain type, you have to make sure the corresponding
operator is defined for that type.</p>"""),
    ('Note', """<p>It&rsquo;s recommended to always use the transparent operator functors.</p>"""),
]),

    (3, "Polymorphic Function Wrappers", """
<p>The Standard Library provides <em>polymorphic function wrappers</em>: function objects capable
of wrapping anything that is callable &mdash; a function, a function object, or a lambda
expression. They can be used in the same way as function pointers: passed around, stored, and
called later. C++ has two: <code>std::function</code> and the C++23
<code>std::move_only_function</code>.</p>
""", []),

    (4, "std::function", """
<p><code>std::function</code> can be used as a variable type, as a function pointer, or as a
parameter type for functions implementing callbacks, and it can be stored, copied, and called
later. Its template parameter is a function signature, spelled a bit differently from most
template parameters:</p>
<pre>function&lt;return-type (parameter-type-list)&gt;</pre>
<p>The book&rsquo;s example stores <code>func()</code>, and the <code>IsLargerThan</code> and
<code>greaterEqualTo100</code> functors, all in
<code>function&lt;void(int, string_view)&gt;</code> variables (type aliases keep it readable) and
calls them uniformly. Working with overloaded functions and storing lambdas that capture state is
the topic of one of the exercises at the end of this chapter.</p>
""", []),

    (4, "std::move_only_function", """
<p><strong>C++23</strong> <code>std::move_only_function</code> is similar to
<code>std::function</code>, but as its name implies, it is a move-only type and it can also wrap
callables that are themselves move-only. This makes it possible to wrap a callable that captures
a move-only type, such as a <code>unique_ptr</code>. The book&rsquo;s
<code>BigDataProcessor</code> example holds a huge buffer by value in the functor and stores the
functor in a <code>move_only_function</code> that is then moved into a <code>vector</code>
&mdash; impossible with <code>std::function</code>, which requires its target to be copyable.</p>
""", []),

    (3, "Lambda Expressions", """
<p>The clumsiness of having to create a named function or functor class for what is fundamentally
a simple concept is considerable overhead. <em>Lambda expressions</em> allow you to write
anonymous functions inline. Their syntax is easier and can make your code more compact and easier
to read: all the callback logic remains in a single place, instead of being implemented in an
overloaded function call operator somewhere else. Lambda expressions can accept parameters,
return values, be templated, access variables from their enclosing scope either by value or by
reference, and more. Let&rsquo;s build up their syntax step-by-step.</p>
""", []),

    (4, "Syntax", """
<p>The simplest lambda expression is <code>[] { println("Hello from Lambda"); }</code>, called
through normal function-call syntax. The compiler automatically transforms any lambda expression
into a function object &mdash; a <em>lambda closure</em> &mdash; with a unique, compiler-generated
name: the capture block becomes (invisible) data members, and the body becomes an overloaded
function call operator whose return type is deduced. There is no way to figure out this name, but
luckily you never need it.</p>
<ul class="chapter-bullets">
  <li><strong>Parameters.</strong> Parameters are specified between parentheses and separated by
  commas, just as with normal functions; if a lambda takes no parameters, you can either specify
  empty parentheses or simply omit them. In the closure, the parameters become parameters of the
  overloaded function call operator.</li>
  <li><strong>Return type.</strong> The return type follows an arrow &mdash; a trailing return
  type, e.g. <code>-&gt; int</code>. It can be omitted: the compiler then deduces the return type
  by the same rules as function return type deduction (Chapter 1), stripping reference and const
  qualifiers &mdash; the <code>Person::getName()</code> example shows <code>decltype(auto)</code>
  deducing <code>string</code> instead of <code>const string&amp;</code>; combining a trailing
  return type with <code>decltype(auto)</code> restores <code>const string&amp;</code>.</li>
  <li><strong>Capture block.</strong> The lambda introducer <code>[&hellip;]</code> specifies how
  variables from the enclosing scope are captured and made available in the body. Captured
  variables become data members of the lambda closure; variables captured by value are copied
  into the closure. A lambda that captures nothing is <em>stateless</em>. The closure&rsquo;s
  function call operator is <code>const</code>, so a by-value capture cannot be modified in the
  body unless you mark the operator <code>mutable</code>; by-reference captures can modify the
  enclosing scope, provided the reference is still valid when the lambda is executed.</li>
  <li><strong>Capture defaults and capture lists.</strong> <code>[=]</code> captures all
  variables used in the body by value; <code>[&amp;]</code> captures all variables used in the
  body by reference &mdash; unused variables are not captured. Selectively:
  <code>[&amp;x]</code> captures only x by reference and nothing else; <code>[x]</code> captures
  only x by value and nothing else; <code>[=,&amp;x,&amp;y]</code> captures by value by default,
  except x and y, which are captured by reference; <code>[&amp;,x]</code> captures by reference
  by default, except x, which is captured by value; <code>[&amp;x,&amp;x]</code> is illegal
  because identifiers cannot be repeated. If present, the capture default must be the first
  element in the capture list; <code>[=,x]</code> and <code>[&amp;,&amp;x]</code> are both
  invalid.</li>
  <li><strong>Capturing this.</strong> When a lambda expression is created in the scope of an
  object (e.g. inside a member function), it can capture the current object in several ways:
  <code>[this]</code> captures the current object &mdash; in the body you can access its members,
  even without <code>this-&gt;</code>, but you need to make sure the object pointed to stays
  alive until the last time the lambda has been executed. <code>[*this]</code> captures a copy of
  the current object, useful when the original object will no longer be alive when the lambda
  executes. <code>[=,this]</code> captures everything by value and explicitly the
  <code>this</code> pointer &mdash; before C++20, <code>[=]</code> would implicitly capture
  <code>this</code>; since C++20 this is deprecated and you must capture <code>this</code>
  explicitly if you need it. In all cases the body has access to all public, protected, and
  private data members and member functions of the captured object. Data members of an object
  cannot be captured individually, unless by using a lambda capture expression.</li>
</ul>
<p>The complete syntax of a lambda expression is shown in the code panel below. Everything is
optional except the capture block and the body: capture block (lambda introducer), template
parameters (for parametrized lambda expressions), parameters (like normal functions &mdash;
since C++23 the empty parentheses can be omitted even when specifiers follow), specifiers, a
noexcept specifier, attributes, return type, and requires clauses (Chapter 12) constraining the
function call operator. The available specifiers are:</p>
<ul class="chapter-bullets">
  <li><code>mutable</code> &mdash; marks the function call operator of the lambda closure as
  mutable, so by-value captures can be modified inside the body.</li>
  <li><code>constexpr</code> &mdash; marks it <code>constexpr</code>, so it can be evaluated at
  compile time. Even if omitted, the function call operator will be <code>constexpr</code>
  implicitly if it satisfies all restrictions for constexpr functions.</li>
  <li><code>consteval</code> &mdash; marks it <code>consteval</code>, so it becomes an immediate
  function that must be evaluated at compile time; <code>constexpr</code> and
  <code>consteval</code> cannot be combined.</li>
  <li><code>static</code> (C++23) &mdash; marks the function call operator as <code>static</code>.
  This can be specified only for stateless lambda expressions, i.e. with an empty capture block;
  it allows the compiler to better optimize the generated code, especially if such lambdas are
  stored inside an <code>std::function</code> or <code>move_only_function</code> wrapper.</li>
  <li><code>noexcept</code> specifier &mdash; specifies noexcept clauses for the function call
  operator of the lambda closure, similar to noexcept clauses for normal functions.</li>
  <li>Attributes (C++23) &mdash; attributes 1 specify attributes for the function call operator
  of the lambda closure; attributes 2 specify attributes for the lambda closure itself.</li>
</ul>
""", [
    ('Warning', """<p>It is not recommended to use a capture default. By value you might
accidentally cause an expensive copy; by reference you might accidentally modify a variable in
the enclosing scope. Explicitly specify which variables you want to capture and how.</p>"""),
    ('Warning', """<p>Global variables are always captured by reference, even if asked to capture
by value! With <code>[=]</code> a global is captured by reference, and its value is changed after
executing the lambda. Capturing a global variable explicitly as <code>[global]</code> is not
allowed and results in a compilation error. Global variables are never recommended anyway.</p>"""),
    ('Note', """<p>For lambda expressions that do not capture anything, the compiler
automatically provides a conversion operator that converts the lambda expression to a function
pointer. Such lambda expressions can be passed to functions that accept a function pointer.</p>"""),
]),

    (4, "Lambda Expressions as Parameters", """
<p>Lambda expressions can be passed as arguments to functions in two ways. One option is to have
a concrete parameter type, e.g. <code>function&lt;void(int, int)&gt;</code>; another option is to
use a template type parameter, constrained with concepts such as <code>predicate</code>. The
chapter&rsquo;s <code>findMatches()</code> example is rewritten once more to take its matcher and
handler as lambdas defined inline at the call site &mdash; exactly where they are used.</p>
""", []),

    (4, "Generic Lambda Expressions", """
<p>It is possible to use <code>auto</code> type deduction for parameters of lambda expressions
instead of explicitly specifying concrete types &mdash; just write <code>auto</code> as the
parameter type. Since C++23, abbreviated template syntax such as
<code>(auto&amp; a, auto&amp; b)</code> is allowed as well. The compiler-generated functor for a
generic lambda behaves like a closure class with a templated function call operator: the
book&rsquo;s generic <code>isEqual</code> lambda works on <code>int</code>s and on
<code>string</code>s alike.</p>
""", []),

    (4, "Lambda Capture Expressions", """
<p>Lambda capture expressions allow you to initialize capture variables with any expression. They
can be used to introduce variables in the lambda expression that are not captured from the
enclosing scope, e.g. <code>[myCapture = "Pi: ", pi]</code>, where <code>myCapture</code> is a
brand-new variable initialized with a string, and <code>pi</code> is captured by value from the
enclosing scope. A capture variable can be initialized with any expression and thus also with
<code>std::move()</code> &mdash; important for objects that cannot be copied, only moved, such as
<code>unique_ptr</code>: by default, capturing by value uses copy semantics, so it&rsquo;s
impossible to capture a <code>unique_ptr</code> by value without moving it, as in
<code>[myPtr = move(myPtr)]</code>. It is allowed, though not recommended, to give the capture
variable the same name as a variable in the enclosing scope.</p>
""", []),

    (4, "Templated Lambda Expressions", """
<p>Templated lambda expressions give easier access to type information of parameters of generic
lambda expressions. You write template parameters between the capture block and the parameter
list: <code>[]&lt;typename T&gt;(const vector&lt;T&gt;&amp; values) { &hellip; }</code>. This is
needed when the lambda body must know a parameter&rsquo;s type &mdash; for example to construct a
<code>vector&lt;T&gt;</code>. Another use is putting restrictions on generic lambda expressions:
a generic lambda can be turned into a templated lambda and given a <code>requires</code> clause
(Chapter 12) to constrain the parameter types, e.g. requiring that two parameters can be added
together.</p>
""", []),

    (4, "Lambda Expressions as Return Type", """
<p>Lambdas can be returned from functions just like other callbacks. If you want to be explicit
about the type, the function can return a <code>function&lt;int(void)&gt;</code> that wraps the
lambda; with <code>auto</code> you can write the same thing more elegantly. Be careful with
captures when returning a lambda: capturing by value is required if the lambda will be executed
later in the program, no longer in the scope of the function &mdash; rewriting the example to
capture <code>x</code> by reference (<code>[&amp;x]</code>) does not work, because x is no longer
in scope.</p>
""", []),

    (4, "Lambda Expressions in Unevaluated Contexts", """
<p>Lambda expressions can be used in unevaluated contexts. For instance, the argument passed to
<code>decltype()</code> can be a lambda expression, and its type can then be used to declare
other objects &mdash; the book declares a second lambda <code>lambda2</code> with the same
closure type via <code>decltype(lambda)</code>.</p>
""", []),

    (4, "Default Construction, Copying, and Assigning", """
<p>Stateless lambda expressions can be default constructed, copied, and assigned to. Combined
with using lambda expressions in unevaluated contexts, the <code>decltype(lambda)</code> example
default-constructs <code>lambda2</code>, assigns <code>lambda</code> to it, and then calls it,
printing &ldquo;Hello from Lambda.&rdquo;</p>
""", []),

    (4, "Recursive Lambda Expressions", """
<p>For a normal lambda expression, it is not trivial for it to call itself from within its body,
even when the lambda is given a name &mdash; such code does not compile. With C++23&rsquo;s
explicit object parameters feature (Chapter 8), it becomes possible: the lambda takes
<code>this auto&amp; self</code> as first parameter and calls <code>self(n - 1)</code> and
<code>self(n - 2)</code> recursively. The book&rsquo;s recursive fibonacci lambda prints the
first 20 Fibonacci numbers as expected.</p>
""", []),

    (3, "Invokers", """
<p><strong>C++23</strong> The <code>invoke()</code> and <code>invoke_r()</code> function
templates are generic invokers: <code>invoke(callable, args&hellip;)</code> calls any callable
with the given arguments, and <code>invoke_r&lt;double&gt;(callable, args&hellip;)</code> calls
it and converts the result to (or declares it as) the given type &mdash; e.g. an
<code>int</code>-returning <code>sum()</code> called through <code>invoke_r&lt;double&gt;</code>
yields a <code>double</code>.</p>
""", [
    ('Note', """<p>By themselves, <code>invoke()</code> and <code>invoke_r()</code> are not that
useful because you might as well just call the function or the lambda expression directly.
However, they can be very useful when writing generic templated code where you need to invoke
some arbitrary callable.</p>"""),
]),

    (3, "Summary", """
<p>This chapter explained the concept of callbacks: functions passed to other functions to
customize their behavior. Callbacks can be function pointers, function objects, or lambda
expressions. Lambda expressions allow you to write more readable code than composing operations
using function objects and adapter function objects. Remember, writing readable code is as
important, if not more important, than writing code that works &mdash; even if a lambda
expression is a bit longer than an adapted function object, it will be more readable and hence
more maintainable. Now that you are fluent in working with callbacks, it&rsquo;s time to delve
into the true power of the Standard Library with a discussion of its generic algorithms.</p>
""", []),

    (3, "Exercises", """
<p>By solving the following exercises you can practice the material discussed in this chapter.
Solutions to all exercises are available with the code download on the book&rsquo;s website
(www.wiley.com/go/proc++6e); if you are stuck on an exercise, first reread parts of this
chapter before looking at the solution.</p>
<ul class="chapter-bullets">
  <li><strong>Exercise 19-1.</strong> Rewrite the <code>IsLargerThan</code> function object
  example from this chapter using a lambda expression.</li>
  <li><strong>Exercise 19-2.</strong> Rewrite the example given for <code>bind()</code> using
  lambda expressions instead.</li>
  <li><strong>Exercise 19-3.</strong> Rewrite the example given for binding the class member
  function <code>Handler::handleMatch()</code> using lambda expressions instead.</li>
  <li><strong>Exercise 19-4.</strong> Chapter 18 introduces <code>std::erase_if()</code> to
  remove elements from a container for which a certain predicate returns true. Write a small
  program that creates a <code>vector</code> of integers, and then uses <code>erase_if()</code>
  to remove all odd values from the vector. The predicate should accept a single value and return
  a Boolean.</li>
  <li><strong>Exercise 19-5.</strong> Implement a class called <code>Processor</code>. The
  constructor should accept a callback accepting a single integer and returning an integer. Store
  this callback in a data member. Next, add an overload for the function call operator accepting
  an integer and returning an integer; the implementation simply forwards the work to the stored
  callback. Test your class with different callbacks.</li>
  <li><strong>Exercise 19-6.</strong> Write a recursive lambda expression to calculate the power
  of a number. For example, 4 to the power 3, written as 4^3, equals 4&times;4&times;4. Make sure
  it works with negative exponents (4^-3 equals 1/(4^3)); any number to the power 0 equals 1.
  Test your lambda expression by generating all powers of two with exponents between &minus;10
  and 10.</li>
</ul>
""", []),
]

FIGURES = {}

SUMMARY = (
    "Callbacks come in three flavors &mdash; function pointers, function objects (functors), and "
    "lambda expressions &mdash; plus the adapters that reshape them: bind(), bind_front()/"
    "bind_back(), not_fn(), and mem_fn(), and the wrappers std::function and C++23 "
    "std::move_only_function. The chapter covers pointers to member functions, the standard "
    "arithmetic/transparent/comparison/logical/bitwise functors, heterogeneous lookups with "
    "transparent comparators, and the complete lambda syntax: captures (defaults, this, init and "
    "move captures), generic and templated lambdas, return types, unevaluated contexts, stateless "
    "lambdas as function pointers, and C++23 recursive lambdas and invoke()/invoke_r()."
)

EXERCISES = [
    "19-1: Rewrite IsLargerThan as a lambda.",
    "19-2: Replace the bind() example with lambdas.",
    "19-3: Replace binding Handler::handleMatch() with a lambda.",
    "19-4: erase_if() odd values from a vector with a predicate.",
    "19-5: Processor class storing an int-to-int callback with operator().",
    "19-6: Recursive lambda for powers (incl. negative exponents).",
]
