# -*- coding: utf-8 -*-
"""Summary content for Chapter 13 of Professional C++, 6th Edition (Marc Gregoire, Wiley 2024).
Same structure as previous chapters: (level, title, summary_html, [callouts]).
"""

INTRO = """
<p>This part summarizes <strong>Chapter 13, &ldquo;Demystifying C++ I/O&rdquo;</strong>
(pages 553&ndash;584) &mdash; the stream metaphor behind all C++ input/output. Streams are
data chutes with a direction (in/out), an associated source or destination, and a current
position. The chapter covers console streams (<code>cin</code>/<code>cout</code>) with their
member functions, error states and manipulators; object I/O (from <code>printf()</code>
limitations to custom <code>std::formatter</code> specializations); string streams and the
C++23 span-based streams; file streams with open modes, <code>seek()</code>/<code>tell()</code>,
stream linking, and bidirectional <code>fstream</code>; and finally the filesystem support
library for portable work with paths, directory entries, and directory iteration.</p>
<ul class="chapter-bullets">
<li>Streams: sources/destinations, buffering, error handling, manipulators</li>
<li>Input and output with objects (formatter specializations, custom manipulators)</li>
<li>String streams and C++23 span-based streams</li>
<li>File streams: modes, seeking, linking, bidirectional I/O</li>
<li>The filesystem support library: paths, directory entries, helpers, iteration</li>
</ul>
"""

SECTIONS = [
    (3, "Using Streams", """
<p>Streams are C++&rsquo;s refined, object-oriented alternative to C&rsquo;s
<code>printf()</code>/<code>scanf()</code> &mdash; flexible (console, files, strings, IoT/web
data), type safe, extensible to custom types, and error-aware. The chapter covers what streams
are, console I/O, and the filesystem support library. (The book itself uses
<code>print()</code>/<code>println()</code> for console output &mdash; easier to read and more
performant &mdash; but streams remain essential knowledge for files, strings, and legacy
code.)</p>
""", []),
    (4, "What Is a Stream, Anyway?", """
<p>A stream is a data chute with a <em>direction</em> and an associated <em>source</em>
(input) or <em>destination</em> (output); the <code>c</code> in <code>cin</code>/<code>cout</code>
stands for &ldquo;character,&rdquo; not &ldquo;console.&rdquo; <code>&lt;iostream&gt;</code>
predefines four stream instances:</p>
<p>Streams can be <strong>buffered</strong> (collect data and send it in blocks &mdash; better
performance, e.g. for files) or <strong>unbuffered</strong> (<code>cerr</code> writes
immediately); <code>flush()</code> forces buffered data out. Every stream also has a
<em>current position</em> &mdash; where the next read or write happens. Wide-character
versions (<code>wcin</code>, <code>wcout</code>, <code>wcerr</code>, <code>wclog</code>)
exist for languages with large character sets (Chapter 21). <code>std::print()</code>/
<code>println()</code> can target any stream as first argument.</p>
""", [('Note', "<p>Every input stream has an associated source. Every output stream has an "
     "associated destination. GUI applications have no console &mdash; a library should never "
     "assume the existence of <code>cout</code>, <code>cin</code>, <code>cerr</code>, or "
     "<code>clog</code>.</p>"),
     ('Note', """
<table class="booktable">
<tr><th>Stream</th><th>Description</th></tr>
<tr><td><code>cin</code></td><td>An input stream, reads data from the &ldquo;input console&rdquo;</td></tr>
<tr><td><code>cout</code></td><td>A buffered output stream, writes data to the &ldquo;output console&rdquo;</td></tr>
<tr><td><code>cerr</code></td><td>An unbuffered output stream, writes data to the &ldquo;error console,&rdquo; which is often the same as the &ldquo;output console&rdquo;</td></tr>
<tr><td><code>clog</code></td><td>A buffered version of <code>cerr</code></td></tr>
</table>
""")]),
    (4, "Stream Sources and Destinations", """
<p>Four common stream sources/destinations: <strong>consoles</strong> (interactive input,
user feedback), <strong>files</strong> (configuration, saved state, batch data &mdash;
subsuming <code>fprintf()</code>/<code>fscanf()</code> and friends), <strong>strings</strong>
(convenient, optimizable formatting &mdash; subsuming <code>sprintf()</code>/<code>sscanf()</code>),
and <strong>fixed buffer arrays</strong> (C++23 &mdash; the stream metaphor over any block of
memory). Printer or network streams are platform-dependent.</p>
""", []),
    (4, "Output with Streams", """
<p><code>&lt;ostream&gt;</code> defines output streams; <code>&lt;iostream&gt;</code> bundles
input and output and declares <code>cout</code>, <code>cin</code>, <code>cerr</code>,
<code>clog</code> and the wide versions.</p>
<p><strong>Basics.</strong> <code>operator&lt;&lt;</code> outputs basic types, strings, and
pointers; it returns a reference to the stream so calls chain. <code>\n</code> starts a new
line; <code>endl</code> starts a new line <em>and flushes</em> the buffer &mdash; avoid in
tight loops. <code>put()</code> and <code>write()</code> are raw output functions (one
character / a character array, no formatting).</p>
<p><strong>Buffering.</strong> Most output streams accumulate data and flush when an
<code>endl</code> is met, the stream is destructed, the buffer fills, <code>flush()</code> is
called explicitly, or input is requested from a linked input stream (<code>cin</code> flushes
<code>cout</code>).</p>
<p><strong>Errors.</strong> <code>good()</code>, <code>bad()</code> (fatal error),
<code>fail()</code> (last operation failed) inspect stream state; the stream&rsquo;s
<code>bool</code> conversion equals <code>!fail()</code>, and
<code>good() == (!fail() &amp;&amp; !eof())</code>. Streams can throw
<code>ios_base::failure</code> exceptions (with <code>what()</code>/<code>code()</code>) when
configured with <code>exceptions()</code>; <code>clear()</code> resets the error state.</p>
<p><strong>Manipulators</strong> change stream behavior: <code>boolalpha</code>/<code>noboolalpha</code>,
<code>hex</code>/<code>oct</code>/<code>dec</code>, <code>fixed</code>/<code>scientific</code>/<code>defaultfloat</code>,
<code>setprecision</code>, <code>setw</code> (only the next output!), <code>setfill</code>,
<code>showpoint</code>/<code>noshowpoint</code>, <code>put_money</code>, <code>put_time</code>,
<code>quoted</code>. Most stick until reset; equivalent member functions exist
(e.g. <code>precision()</code>) and return the previous value so it can be restored.</p>
""", [('Warning', "<p><code>endl</code> flushes the destination buffer, so use it "
     "judiciously in performance-critical code, such as tight loops.</p>")]),
    (4, "Input with Streams", """
<p><code>operator&gt;&gt;</code> reads into a variable, <strong>tokenizing on whitespace</strong>
(use <code>get()</code> to keep whitespace); it works with all basic types and chains across
types. A stream evaluates to <code>true</code> in a condition while error-free, so
<code>while (cin)</code> and <code>while (cin &gt;&gt; ch)</code> are the idiomatic loops;
<code>eof()</code> reports end-of-file (Ctrl+D on Unix, Ctrl+Z on Windows, then Enter). The
canonical error-handling loop reads tokens, checks <code>good()</code>/<code>eof()</code>/<code>fail()</code>,
uses <code>clear()</code> to recover and consumes the bad token.</p>
<p><strong>Member functions.</strong> <code>get()</code> returns the next character
(as <code>int</code>, to accommodate <code>char_traits&lt;char&gt;::eof()</code>) or fills a
<code>char&amp;</code>; <code>unget()</code> pushes the last character back up the chute
(check <code>fail()</code>), <code>putback(c)</code> pushes a given character back, and
<code>peek()</code> previews the next value without consuming it &mdash; the
<code>getReservationData()</code> examples show all three reading names with spaces.
<code>getline()</code> (member) and <code>std::getline()</code> (for <code>std::string</code>,
no buffer size needed) read a line, stripping the platform-dependent end-of-line sequence;
both take an optional delimiter (default <code>'\n'</code>) &mdash; e.g. <code>'@'</code> to
read multiple lines.</p>
<p><strong>Input manipulators</strong>: <code>boolalpha</code>/<code>noboolalpha</code>
(parse <code>&quot;true&quot;</code>/<code>&quot;false&quot;</code>), <code>dec</code>/<code>hex</code>/<code>oct</code>,
<code>skipws</code>/<code>noskipws</code>, <code>ws</code> (skip current whitespace run),
<code>get_money</code>, <code>get_time</code>, <code>quoted</code>. Input is locale-aware:
after <code>cin.imbue(locale { &quot;&quot; })</code>, <code>1,000</code> parses as 1000 for
U.S. English but <code>1.000</code> does for Dutch (Chapter 21).</p>
""", [('Note', "<p>Whitespace characters in C++ are space (' '), form feed ('\\f'), line feed "
     "('\\n'), carriage return ('\\r'), horizontal tab ('\\t'), and vertical tab ('\\v'). If you "
     "get confused between <code>&lt;&lt;</code> and <code>&gt;&gt;</code>: the angles point "
     "toward their destination &mdash; the stream for output, the variables for input.</p>")]),
    (4, "Input and Output with Objects", """
<p><code>printf()</code> cannot output custom types &mdash; a <code>printf(&quot;%m&quot;,
myMuffin)</code> call is a run-time error (the compiler may warn); the only C-style fix is a
cumbersome <code>output()</code> member function that interrupts the text flow. The modern
option is a custom <code>std::formatter</code> specialization (Chapter 2):
<code>template &lt;&gt; class std::formatter&lt;Muffin&gt;</code> with a <code>parse()</code>
abbreviated member template returning <code>begin(context)</code> (no format specifiers
supported) and a <code>format()</code> that uses <code>format_to()</code> &mdash; then
<code>println(&quot;The muffin is a {} -- yummy!&quot;, myMuffin)</code> just works. A third
option is overloading <code>operator&lt;&lt;</code>/<code>operator&gt;&gt;</code> for the class
(Chapter 15).</p>
""", []),
    (4, "Custom Manipulators", """
<p>Non-parameterized manipulators are trivial to write &mdash; a <code>tab()</code>
manipulator is just <code>ostream&amp; tab(ostream&amp; stream) { return stream &lt;&lt;
'\\t'; }</code>, used as <code>cout &lt;&lt; &quot;Test&quot; &lt;&lt; tab &lt;&lt; &quot;!&quot;
&lt;&lt; endl;</code>. Parameterized custom manipulators are much more involved
(<code>ios_base::xalloc()</code>, <code>iword()</code>, <code>pword()</code>,
<code>register_callback()</code>) and rarely needed.</p>
""", []),
    (3, "String Streams", """
<p>String streams apply stream semantics to strings &mdash; in-memory textual data with a
current read/write position. <code>std::ostringstream</code> writes to a string
(<code>str()</code> retrieves it); <code>std::istringstream</code> reads from one; both live
in <code>&lt;sstream&gt;</code> and behave like <code>ostream</code>/<code>istream</code>.
Useful for building text in GUI apps, passing partially-consumed streams to successive
functions, and parsing (streams tokenize built-in). The chapter&rsquo;s examples collect
quoted comma-separated tokens into an <code>ostringstream</code>, and populate a
<code>Muffin</code> from an <code>istringstream</code> with <code>quoted(description) &gt;&gt;
size &gt;&gt; boolalpha &gt;&gt; hasChips</code>.</p>
<p>Advantages over plain strings: they track the current position, support manipulators and
locales, and concatenating through a string stream is more performant than repeated string
concatenation.</p>
""", [('Note', "<p>Turning an object into a &ldquo;flattened&rdquo; type, like a string, is "
     "often called <em>marshaling</em>. Marshaling is useful for saving objects to disk or "
     "sending them across a network.</p>")]),
    (3, "Span-Based Streams", """
<p>C++23&rsquo;s <code>&lt;spanstream&gt;</code> brings the stream metaphor to any fixed
memory buffer &mdash; <code>ispanstream</code> (input), <code>ospanstream</code> (output), and
<code>spanstream</code> (both), the <code>char</code> instantiations of
<code>basic_ispanstream</code>/<code>basic_ospanstream</code>/<code>basic_spanstream</code>
(wide <code>wispanstream</code> etc. also exist). Constructors take an
<code>std::span</code> &mdash; a view over a contiguous memory block (read-only or writable,
unlike <code>string_view</code>; Chapter 18). An <code>ispanstream</code> parses
<code>&quot;11 2.222 Hello&quot;</code> out of a fixed buffer with <code>stream &gt;&gt; i
&gt;&gt; d &gt;&gt; str;</code>; an <code>ospanstream</code> writes formatted data straight
into a 32-byte buffer.</p>
""", []),
    (3, "File Streams", """
<p><code>std::ofstream</code>/<code>std::ifstream</code> (<code>&lt;fstream&gt;</code>) are
output/input file streams &mdash; and error handling is especially important here (network
share offline, disk full, missing permissions). The file stream constructor takes a filename
and an open mode; modes combine with <code>|</code>. <code>ifstream</code> always adds
<code>ios_base::in</code>, <code>ofstream</code> always adds <code>ios_base::out</code>.
Destructors close the file automatically. The classic example writes the program&rsquo;s
<code>argv</code> to <code>test.txt</code> after checking <code>good()</code>.</p>
""", [('Note', """
<table class="booktable">
<tr><th>Constant</th><th>Description</th></tr>
<tr><td><code>ios_base::app</code></td><td>Open, and go to the end before each write operation.</td></tr>
<tr><td><code>ios_base::ate</code></td><td>Open, and go to the end once immediately after opening.</td></tr>
<tr><td><code>ios_base::binary</code></td><td>Perform input and output in binary mode as opposed to text mode. See the next section.</td></tr>
<tr><td><code>ios_base::in</code></td><td>Open for input, start reading at the beginning.</td></tr>
<tr><td><code>ios_base::out</code></td><td>Open for output, start writing at the beginning, overwriting existing data.</td></tr>
<tr><td><code>ios_base::trunc</code></td><td>Option for <code>out</code>. Delete all existing data (truncate).</td></tr>
<tr><td><code>ios_base::noreplace</code></td><td>Option for <code>out</code>. Open in exclusive mode. Open will fail if the file already exists. (C++23)</td></tr>
</table>
""")]),
    (4, "Text Mode vs. Binary Mode", """
<p>By default files open in <strong>text mode</strong>: line endings are converted between the
OS convention (e.g. <code>\r\n</code> on Windows) and <code>\n</code> on every read/write. With
<code>ios_base::binary</code> the exact bytes pass through untouched.</p>
""", []),
    (4, "Jumping Around with seek() and tell()", """
<p>All input/output streams support random access. Input streams use <code>seekg()</code>
(g = get), output streams <code>seekp()</code> (p = put) &mdash; separate functions because
bidirectional streams keep separate read and write positions. Each has two overloads: an
absolute position (<code>std::streampos</code>), or an offset (<code>std::streamoff</code>,
bytes) relative to a predefined position. <code>tellg()</code>/<code>tellp()</code> return the
current <code>streampos</code> &mdash; e.g. to verify you are at the beginning. The
<code>test.out</code> sample program brings it together: write <code>54321</code>, verify the
marker at 5, <code>seekp(2, ios_base::beg)</code>, write <code>0</code> over the third digit,
reopen and confirm the value <code>54021</code>.</p>
""", [('Note', """
<table class="booktable">
<tr><th>Position</th><th>Description</th></tr>
<tr><td><code>ios_base::beg</code></td><td>The beginning of the stream</td></tr>
<tr><td><code>ios_base::end</code></td><td>The end of the stream</td></tr>
<tr><td><code>ios_base::cur</code></td><td>The current position in the stream</td></tr>
</table>
""")]),
    (4, "Linking Streams Together", """
<p><code>tie()</code> links streams for flush-on-access: call it on the <em>input</em> stream
with the address of the output stream (break with <code>nullptr</code>) &mdash; whenever data
is requested from the input stream, the linked output stream flushes. Output-to-output links
keep two related files synchronized (every write to one flushes the other). Naturally linked:
<code>cin</code>&harr;<code>cout</code> and <code>cerr</code>&rarr;<code>cout</code>;
<code>clog</code> is not linked.</p>
""", []),
    (4, "Read an Entire File", """
<p><code>getline()</code> with <code>'\0'</code> as delimiter reads an entire file into a
string in one call &mdash; as long as the file contains no NUL bytes.</p>
""", []),
    (3, "Bidirectional I/O", """
<p>Bidirectional streams derive from <code>iostream</code> (itself <code>istream</code> +
<code>ostream</code> &mdash; useful multiple inheritance) and support both
<code>&gt;&gt;</code> and <code>&lt;&lt;</code>. <code>fstream</code> is the bidirectional
file stream &mdash; ideal for in-place updates: the phone-book example
(<code>changeNumberForID()</code>) scans for an ID, then
<code>ioData.seekp(ioData.tellg())</code> switches to writing the new number at the read
position &mdash; only safe for fixed-size data. <code>stringstream</code> is the bidirectional
string stream.</p>
""", [('Note', "<p>Bidirectional streams have separate pointers for the read position and the "
     "write position. When switching between reading and writing, you need to seek the "
     "appropriate position.</p>")]),
    (3, "Filesystem Support Library", """
<p><code>&lt;filesystem&gt;</code> (<code>std::filesystem</code> namespace) provides portable
filesystem work: querying whether something is a file or directory, iterating directories,
manipulating paths, and file metadata (size, extension, times). The two core pieces are
<em>paths</em> and <em>directory entries</em>, plus a family of helper functions.</p>
""", []),
    (4, "Path", """
<p>A <code>std::filesystem::path</code> is absolute or relative and may include a filename;
raw string literals (<code>R&quot;(D:\Foo\Bar)&quot;</code>) avoid backslash escaping.
<code>string()</code> converts to the native format. <code>append()</code>/<code>operator/=</code>
add a component <em>inserting the platform path separator</em>, while
<code>concat()</code>/<code>operator+=</code> concatenate text with <em>no</em> separator.
A range-based <code>for</code> iterates path components (<code>C:</code>, <code>\</code>,
<code>Foo</code>, <code>Bar</code>). Decomposition helpers:
<code>root_name()</code>, <code>parent_path()</code>, <code>filename()</code>,
<code>stem()</code>, <code>extension()</code>, plus
<code>remove_filename()</code>, <code>replace_filename()</code>,
<code>has_extension()</code>, <code>is_absolute()</code>, <code>is_relative()</code>, and
more.</p>
""", [('Warning', "<p><code>append()</code> and <code>operator/=</code> automatically insert "
     "a platform-dependent path separator, while <code>concat()</code> and "
     "<code>operator+=</code> do not.</p>")]),
    (4, "Directory Entry", """
<p>A path may refer to nothing at all. To query an actual filesystem object, construct a
<code>directory_entry</code> from a path &mdash; it supports <code>exists()</code>,
<code>is_directory()</code>, <code>is_regular_file()</code>, <code>file_size()</code>,
<code>last_write_time()</code>, and more (e.g. checking and sizing
<code>c:/windows/win.ini</code>).</p>
""", []),
    (4, "Helper Functions", """
<p>A whole collection of free functions: <code>copy()</code>, <code>create_directory()</code>,
<code>exists()</code>, <code>file_size()</code>, <code>last_write_time()</code>,
<code>remove()</code>, <code>temp_directory_path()</code>, <code>space()</code> (query
capacity/free space of a filesystem), and more.</p>
""", []),
    (4, "Directory Iteration", """
<p><code>recursive_directory_iterator</code> walks all files and subdirectories: construct a
start iterator with the directory&rsquo;s <code>path</code>, a default-constructed end
iterator, then <code>*</code> dereferences to a <code>directory_entry</code> and
<code>++</code> advances (the end iterator must not be dereferenced).
<code>printDirectoryStructure()</code> prints an indented tree using
<code>iter.depth()</code>, <code>is_regular_file()</code>/<code>is_directory()</code> and
<code>file_size()</code>. A plain <code>directory_iterator</code> with manual recursion
(indexed depth) does the same.</p>
""", []),
    (3, "Summary", """
<p>The most important message of the chapter is the <em>concept</em> of a stream: data chutes
with direction, source/destination, current position, buffering, and error state &mdash; the
model behind nearly every modern I/O system. Console, string, span-based, file, and
bidirectional streams all share the same operators, member functions, and manipulators; the
filesystem support library adds portable paths, directory entries, helpers, and directory
iteration.</p>
""", []),
    (3, "Exercises", """
<p>Four exercises extend the Person/Database work: (1) add an <code>output()</code> member to
the <code>Person</code> class; (2) generalize it to write to any output stream &mdash;
console, string stream, and file with one function; (3) build a <code>Database</code> class
(<code>add()</code>, <code>save()</code>, <code>load()</code>, <code>clear()</code>,
<code>outputAll()</code>) that survives names with spaces; (4) rework the database to store
each person in its own <code>.person</code> file per directory using the filesystem support
library.</p>
""", []),
]

FIGURES = {}
