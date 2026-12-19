"""Chapter 24: Additional Vocabulary Types
Book pages 943-957 (book's printed 891-905). Source of truth: work/ch24/ (prose.txt, code_blocks.json).
Same structure as previous chapters: (level, title, summary_html, [callouts]).
Tables: exception vs error-return-code vs expected comparison.
"""

INTRO = """
<p>This chapter gives an overview of the additional vocabulary types of the C++ Standard Library:
<code>std::variant</code>, <code>std::any</code>, <code>std::tuple</code> (a generalization of
<code>std::pair</code>), monadic operations for <code>std::optional</code>, and
<code>std::expected</code>. Vocabulary types are simple types that form the vocabulary of
day-to-day coding &mdash; you will use them often in interfaces between pieces of code.</p>
"""

SECTIONS = [
    (3, "Variant", """
<p><code>std::variant</code>, defined in <code>&lt;variant&gt;</code>, can hold a single value of
one of a given set of types &mdash; a type-safe union. The panel shows a variant of an int, a
string, and a float. By default, a variant is default constructed with a default constructed
value of its <em>first</em> type. If any of the alternative types has a deleted or non-trivial
default constructor, the variant can no longer be default constructed &mdash; unless the first
type is <code>std::monostate</code>, an empty class you can use as a placeholder first
alternative. A variant cannot store an array; like <code>optional</code> it cannot store
references (store pointers or <code>reference_wrapper</code> instead).</p>
<ul class="chapter-bullets">
  <li><strong>Assigning values.</strong> You can assign a new value of any of the alternative
  types at any time; the variant switches its active alternative accordingly.</li>
  <li><strong>Queries.</strong> <code>index()</code> returns the zero-based index of the active
  type; <code>std::holds_alternative&lt;T&gt;()</code> tells whether the variant currently holds
  a <code>T</code>.</li>
  <li><strong>Access.</strong> <code>std::get&lt;T&gt;()</code> or <code>std::get&lt;i&gt;()</code>
  retrieves the value, throwing <code>bad_variant_access</code> for the wrong type/index;
  <code>std::get_if&lt;T&gt;(&amp;v)</code> returns a pointer (or <code>nullptr</code>) instead of
  throwing.</li>
  <li><strong>Visiting.</strong> <code>std::visit()</code> applies a callable to the active value
  &mdash; a generic lambda printing any alternative, or a dedicated visitor class with one
  overloaded <code>operator()</code> per alternative.</li>
</ul>
""", [
    ('Note', """<p>Starting with C++23, <code>variant</code> is a constexpr class, so it can be
used at compile time.</p>"""),
]),

    (3, "Any", """
<p><code>std::any</code>, defined in <code>&lt;any&gt;</code>, is a container that can hold a
single value of <em>any</em> type &mdash; unlike <code>variant</code>, the set of permitted types
is not fixed at compile time, and unlike <code>optional</code> the contained type is not part of
the <code>any</code> type. You can ask an instance whether it contains a value
(<code>has_value()</code>) and what the wrapped type is (<code>type()</code>, e.g. via
<code>typeid</code>-style <code>name()</code> &mdash; compiler dependent). To get the contained
value you must use <code>any_cast&lt;T&gt;()</code>, which throws <code>bad_any_cast</code> on
mismatch. You can assign a new value of a different type to the same instance at any time (C++23
also makes this possible at compile time). Instances of <code>any</code> can be stored in
Standard Library containers for heterogeneous data &mdash; at the price of explicit
<code>any_cast</code>s to retrieve values. As with <code>optional</code> and
<code>variant</code>, you cannot store references in an <code>any</code>; store either pointers
or instances of <code>reference_wrapper&lt;T&gt;</code> /
<code>reference_wrapper&lt;const T&gt;</code> (Chapter 18) instead.</p>
""", []),

    (3, "Tuple", """
<p>The <code>std::pair</code> class (in <code>&lt;utility&gt;</code>, introduced in Chapter 1)
can store exactly two values, each with a type known at compile time &mdash; and since C++23
<code>std::format()</code> and the <code>print()</code> functions fully support printing pairs.
An <code>std::tuple</code> (in <code>&lt;tuple&gt;</code>) is the generalization: any number of
values, each with its own type, with fixed size and types determined at compile time. Elements
are retrieved with <code>std::get&lt;i&gt;()</code> (zero-based; the return type is correct for
the index &mdash; verifiable with <code>typeid()</code>), with
<code>std::tuple_element&lt;i, TupleType&gt;::type</code> for an element&rsquo;s type at compile
time (pass the tuple <em>type</em>, not an instance), with
<code>std::get&lt;T&gt;()</code> by type (a compile error if several elements have that type),
and with <code>std::tuple_size&lt;TupleType&gt;::value</code> for the size
(<code>decltype()</code> works when the exact type is unknown). CTAD deduces the template
parameters; note that with CTAD you cannot write <code>&amp;</code> for references &mdash; use
<code>ref()</code>/<code>cref()</code> from <code>&lt;functional&gt;</code> (which create
<code>reference_wrapper</code>s), or <code>std::make_tuple()</code>. Iterating a tuple without
template metaprogramming (Chapter 26) is unfortunately not straightforward.</p>
<ul class="chapter-bullets">
  <li><strong>Decomposing &mdash; structured bindings</strong> (C++17):
  <code>auto [i, str, b] { t1 }</code> unpacks into distinct variables; with
  <code>auto&amp; [...]</code> the elements can be modified through the bindings. You cannot
  ignore specific elements &mdash; the binding needs one variable per element.</li>
  <li><strong>Decomposing &mdash; <code>std::tie()</code>:</strong> generates a tuple of
  references; assigning a tuple to it fills separate variables. <code>std::ignore</code>
  placeholders let you skip elements.</li>
  <li><strong>Concatenation:</strong> <code>std::tuple_cat()</code> concatenates two tuples into
  one.</li>
  <li><strong>Comparisons:</strong> tuples support all comparison operators (when the element
  types do), lexicographically &mdash; which makes it easy to implement lexicographical
  operators for custom classes: <code>operator&lt;=&gt;</code> can simply delegate to
  <code>tie(m_int, m_str) &lt;=&gt; tie(rhs.m_int, rhs.m_str)</code> to compare only a subset of
  members (or be <code>= default</code> to compare all).</li>
  <li><strong><code>std::make_from_tuple&lt;T&gt;()</code>:</strong> constructs a
  <code>T</code>, passing the tuple&rsquo;s elements as constructor arguments (the argument just
  needs to support <code>std::get&lt;&gt;()</code> and <code>tuple_size</code> &mdash; so
  <code>std::array</code> and <code>pair</code> work too). Most useful in generic/template
  code.</li>
  <li><strong><code>std::apply()</code>:</strong> calls a callable with the tuple&rsquo;s
  elements unpacked as arguments &mdash; e.g. <code>apply(add, tuple { 39, 3 })</code>.</li>
</ul>
""", []),

    (3, "Optional: Monadic Operations", """
<p>Chapter 1 introduces the basics of <code>std::optional</code>. C++23 adds three member
functions &mdash; collectively called <em>monadic operations</em> &mdash; that chain operations
on an optional without checking for a value before each step:</p>
<ul class="chapter-bullets">
  <li><strong><code>transform(F)</code></strong> &mdash; returns an optional holding the result
  of invoking F with <code>*this</code>&rsquo;s value if present; otherwise an empty
  optional.</li>
  <li><strong><code>and_then(F)</code></strong> &mdash; returns the result of invoking F (which
  must itself be an optional) with the value if present; otherwise an empty optional.</li>
  <li><strong><code>or_else(F)</code></strong> &mdash; returns <code>*this</code> if it has a
  value; otherwise the result of invoking F (which must be an optional).</li>
</ul>
<p>The example&rsquo;s <code>Parse()</code> returns an <code>optional&lt;int&gt;</code>; the loop
chains <code>and_then()</code> (doubling), <code>transform()</code> (to string), and
<code>or_else()</code> (<code>"No Integer"</code> fallback) into one expression &mdash; no
manual checks; the error handling is taken care of automatically.</p>
""", [
    ('Note', """<p>Starting with C++23, <code>optional</code> is a constexpr class (see
Chapter 9) and so can be used at compile time.</p>"""),
]),

    (3, "Expected", """
<p>As Chapter 14 explains, a C++ function returns a single type &mdash; a failing function must
tell the caller somehow: a special return value (e.g. <code>nullptr</code>) is not always
possible; an empty <code>std::optional</code> signals failure but gives <em>no reason</em>.
<code>std::expected</code> (in <code>&lt;expected&gt;</code>, C++23) solves this with two
template parameters: <code>T</code>, the expected value type, and <code>E</code>, the error
(also called <em>unexpected</em>) value type. An expected is <em>never empty</em>: it always
holds either a <code>T</code> or an <code>E</code> &mdash; the biggest difference from
<code>optional</code>. The error type can be anything, ideally a class carrying rich details
(filename, line, column of a parse failure). Construction: implicitly from a
<code>T</code>; from an error via <code>std::unexpected&lt;E&gt;</code>; and a
<em>default-constructed</em> expected contains a default-constructed <code>T</code> &mdash;
i.e. it represents <em>success</em>, whereas a default-constructed optional represents
failure.</p>
<ul class="chapter-bullets">
  <li><strong>Members</strong> (all analogous to optional&rsquo;s except
  <code>error()</code>): <code>has_value()</code>/<code>operator bool</code>,
  <code>value()</code> (throws <code>bad_expected_access</code> on an error),
  <code>operator*</code>/<code>-&gt;</code> (UB on error), <code>error()</code> (UB on value),
  and <code>value_or()</code>.</li>
  <li><strong>Monadic operations:</strong> <code>and_then()</code>, <code>transform()</code>,
  <code>or_else()</code> &mdash; as for optional &mdash; plus
  <code>transform_error(F)</code>, which transforms the unexpected value when present.</li>
  <li><strong>Multiple error types:</strong> the error type can be a
  <code>std::variant</code> of custom error classes (e.g.
  <code>expected&lt;int, variant&lt;OutOfRange, InvalidArgument&gt;&gt;</code>).</li>
</ul>
<p><strong>When to use which.</strong> Use <code>expected</code> when an error is truly
unexpected and the expected should represent the exact reason, so the caller can handle it
appropriately. Use <code>optional</code> when it&rsquo;s acceptable that there is no value and
no reason is required &mdash; optional input parameters, or find-like returns where "not found"
is routine.</p>
""", [
    ('Note', """<p>Use expected when an error is unexpected, in which case the expected should
represent the exact reason for the error, so the caller can handle the error appropriately. Use
optional if it&rsquo;s acceptable that there is no value and without requiring any reason for a
missing value &mdash; for example for functions accepting optional input parameters or return
types of functions for which it is not unexpected that there is no value, such as find-related
functions.</p>"""),
]),

    (4, "Exceptions, Error Return Codes, and Expected", """
<p>There are three major options to handle errors in a function: throw an exception (Chapter
14), return an error code, or return an <code>expected</code>. The following table, based on the
official proposal paper for <code>std::expected</code> (P0323R12), summarizes them:</p>
<table class="booktable">
<tr><th></th><th>Exception</th><th>Error return code</th><th>Expected</th></tr>
<tr><td><strong>Visibility</strong></td>
<td>Not visible, unless you read the documentation or analyze the code.</td>
<td>Immediately visible from the prototype, but the return value is easy to ignore.</td>
<td>Immediately visible from the prototype; cannot be ignored as it contains the result.</td></tr>
<tr><td><strong>Details</strong></td>
<td>Contains as many details about the error as possible.</td>
<td>Often just a simple integer.</td>
<td>Contains as many details about the error as possible.</td></tr>
<tr><td><strong>Code noise</strong></td>
<td>Allows clean code with separate error handling.</td>
<td>Error handling is intertwined with the normal flow, making code harder to read and maintain.</td>
<td>Allows clean code; thanks to monadic operations, error handling is not intertwined with the normal flow.</td></tr>
</table>
""", []),

    (3, "Summary", """
<p>This chapter gave an overview of the additional vocabulary types of the Standard Library: the
<code>variant</code> and <code>any</code> data types, tuples (a generalization of pairs) with
their operations, the power of monadic operations for optionals, and
<code>expected</code> &mdash; a vocabulary type holding either a value or a detailed error.
This chapter concludes Part 3; the next part starts with more advanced topics: customizing and
extending the Standard Library.</p>
""", []),

    (3, "Exercises", """
<p>By solving the following exercises you can practice the material discussed in this chapter.
Solutions are available with the code download on the book&rsquo;s website
(www.wiley.com/go/proc++6e); if you are stuck, first reread parts of this chapter.</p>
<ul class="chapter-bullets">
  <li><strong>Exercise 24-1.</strong> Chapter 14 covers error codes vs exceptions. For this
  exercise, use error codes: write an <code>Error</code> class (stores a message, constructor to
  set it, getter), and a <code>getData(bool fail)</code> function returning a
  <code>vector</code> of data when <code>fail</code> is false, or an <code>Error</code>
  otherwise &mdash; without reference-to-non-const output parameters and without
  <code>std::expected</code>. Test in <code>main()</code>.</li>
  <li><strong>Exercise 24-2.</strong> Modify Exercise 24-1 to use C++23
  <code>std::expected</code> and see how much easier the solution is to read.</li>
  <li><strong>Exercise 24-3.</strong> <code>main(int argc, char** argv)</code> receives
  <code>name=value</code> command-line parameters. Write a function parsing one parameter into a
  <code>pair</code> of the name and a <code>variant&lt;bool, int, string&gt;</code> value
  (regex to split on <code>=</code> per Chapter 21; integer parsing per Chapter 2). Loop over
  all parameters in <code>main()</code> and print the parsed results using
  <code>holds_alternative()</code>.</li>
  <li><strong>Exercise 24-4.</strong> Modify Exercise 24-3 to output results with a visitor
  instead of <code>holds_alternative()</code>.</li>
  <li><strong>Exercise 24-5.</strong> Modify Exercise 24-4 to use tuples instead of
  pairs.</li>
</ul>
""", []),
]

FIGURES = {}

SUMMARY = (
    "Additional vocabulary types: variant (type-safe union of a fixed type set, monostate, "
    "index()/holds_alternative, get/get_if with bad_variant_access, visit with generic lambda "
    "or visitor class); any (any-type container, has_value/type/any_cast with bad_any_cast, "
    "no references -- pointers or reference_wrapper); tuple as a generalization of pair "
    "(get<i>/get<T>, tuple_element, tuple_size, CTAD with ref/cref, make_tuple, structured "
    "bindings, tie with ignore, tuple_cat, lexicographical comparisons, tie-based operator<=> "
    "for custom classes, make_from_tuple, apply); optional monadic operations (transform, "
    "and_then, or_else) for chained error-free processing; and expected<T,E> (never empty, "
    "unexpected<E>, members, monadic ops incl. transform_error, variant error types) with the "
    "exception vs error-code vs expected comparison."
)

EXERCISES = [
    "24-1: Error class + getData(bool fail) returning data or Error (no expected).",
    "24-2: Redo 24-1 with std::expected.",
    "24-3: Parse name=value args into pair<string, variant<bool,int,string>>.",
    "24-4: Output the parsed values with a visitor.",
    "24-5: Redo with tuples instead of pairs.",
]
