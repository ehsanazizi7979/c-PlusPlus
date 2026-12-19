#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build chapter1.html — the self-contained study summary of
Professional C++, 6th Edition (Marc Gregoire, Wiley 2024).

Currently covers Chapters 1-18. Embeds each chapter's figures
(base64) and every code listing extracted from the book PDF, plus a
live-demo panel backed by demo_server.py /run.
"""
import base64
import html
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import ch1_content  # noqa: E402
import ch2_content  # noqa: E402
import ch3_content  # noqa: E402
import ch4_content  # noqa: E402
import ch5_content  # noqa: E402
import ch6_content  # noqa: E402
import ch7_content  # noqa: E402
import ch8_content  # noqa: E402
import ch9_content  # noqa: E402
import ch10_content  # noqa: E402
import ch11_content  # noqa: E402
import ch12_content  # noqa: E402
import ch13_content  # noqa: E402
import ch14_content  # noqa: E402
import ch15_content  # noqa: E402
import ch16_content  # noqa: E402
import ch17_content  # noqa: E402
import ch18_content  # noqa: E402
import ch19_content  # noqa: E402
import ch20_content  # noqa: E402
import ch21_content  # noqa: E402
import ch22_content  # noqa: E402
import ch23_content  # noqa: E402
import ch24_content  # noqa: E402
import ch25_content  # noqa: E402
import ch26_content  # noqa: E402
import ch27_content  # noqa: E402
import ch28_content  # noqa: E402
import ch29_content  # noqa: E402
import ch30_content  # noqa: E402
import ch31_content  # noqa: E402
import ch32_content  # noqa: E402
import ch33_content  # noqa: E402
import ch34_content  # noqa: E402
import ch35_content  # noqa: E402
import ch36_content  # noqa: E402
import ch37_content  # noqa: E402
import ch38_content  # noqa: E402
import ch39_content  # noqa: E402

CHAPTERS = [
    ("ch1", "1", "A Crash Course in C++ and the Standard Library",
     "Book pages 55\u2013138", "Ch 1 \u00b7 Crash Course", "work/ch1", ch1_content),
    ("ch2", "2", "Working with Strings and String Views",
     "Book pages 139\u2013170", "Ch 2 \u00b7 Strings & Views", "work/ch2", ch2_content),
    ("ch3", "3", "Coding with Style",
     "Book pages 171\u2013194", "Ch 3 \u00b7 Coding with Style", "work/ch3", ch3_content),
    ("ch4", "4", "Designing Professional C++ Programs",
     "Book pages 197\u2013228", "Ch 4 \u00b7 Program Design", "work/ch4", ch4_content),
    ("ch5", "5", "Designing with Classes",
     "Book pages 229\u2013248", "Ch 5 \u00b7 Designing with Classes", "work/ch5", ch5_content),
    ("ch6", "6", "Designing for Reuse",
     "Book pages 249\u2013270", "Ch 6 \u00b7 Designing for Reuse", "work/ch6", ch6_content),
    ("ch7", "7", "Memory Management",
     "Book pages 273\u2013310", "Ch 7 \u00b7 Memory Management", "work/ch7", ch7_content),
    ("ch8", "8", "Gaining Proficiency with Classes and Objects",
     "Book pages 311\u2013346", "Ch 8 \u00b7 Classes & Objects", "work/ch8", ch8_content),
    ("ch9", "9", "Mastering Classes and Objects",
     "Book pages 347\u2013408", "Ch 9 \u00b7 Mastering Classes", "work/ch9", ch9_content),
    ("ch10", "10", "Discovering Inheritance Techniques",
     "Book pages 409\u2013472", "Ch 10 \u00b7 Inheritance", "work/ch10", ch10_content),
    ("ch11", "11", "Modules, Header Files, and Miscellaneous Topics",
     "Book pages 473\u2013502", "Ch 11 \u00b7 Modules & Headers", "work/ch11", ch11_content),
    ("ch12", "12", "Writing Generic Code with Templates",
     "Book pages 503\u2013552", "Ch 12 \u00b7 Templates & Concepts", "work/ch12", ch12_content),
    ("ch13", "13", "Demystifying C++ I/O",
     "Book pages 553\u2013584", "Ch 13 \u00b7 I/O & Filesystem", "work/ch13", ch13_content),
    ("ch14", "14", "Handling Errors",
     "Book pages 585\u2013628", "Ch 14 \u00b7 Error Handling", "work/ch14", ch14_content),
    ("ch15", "15", "Overloading C++ Operators",
     "Book pages 629\u2013670", "Ch 15 \u00b7 Operator Overloading", "work/ch15", ch15_content),
    ("ch16", "16", "Overview of the C++ Standard Library",
     "Book pages 671\u2013704", "Ch 16 \u00b7 Standard Library Overview", "work/ch16", ch16_content),
    ("ch17", "17", "Understanding Iterators and the Ranges Library",
     "Book pages 705\u2013734", "Ch 17 \u00b7 Iterators & Ranges", "work/ch17", ch17_content),
    ("ch18", "18", "Standard Library Containers",
     "Book pages 735\u2013812", "Ch 18 \u00b7 Standard Library Containers", "work/ch18", ch18_content),
    ("ch19", "19", "Function Pointers, Function Objects, and Lambda Expressions",
     "Book pages 813\u2013841", "Ch 19 \u00b7 Function Pointers & Lambdas", "work/ch19", ch19_content),
    ("ch20", "20", "Mastering Standard Library Algorithms",
     "Book pages 843\u2013881", "Ch 20 \u00b7 Mastering Algorithms", "work/ch20", ch20_content),
    ("ch21", "21", "String Localization and Regular Expressions",
     "Book pages 883\u2013912", "Ch 21 \u00b7 String Localization and Regex", "work/ch21", ch21_content),
    ("ch22", "22", "Date and Time Utilities",
     "Book pages 913\u2013930", "Ch 22 \u00b7 Date and Time Utilities", "work/ch22", ch22_content),
    ("ch23", "23", "Random Number Facilities",
     "Book pages 931\u2013941", "Ch 23 \u00b7 Random Number Facilities", "work/ch23", ch23_content),
    ("ch24", "24", "Additional Vocabulary Types",
     "Book pages 943\u2013957", "Ch 24 \u00b7 Additional Vocabulary Types", "work/ch24", ch24_content),
    ("ch25", "25", "Customizing and Extending the Standard Library",
     "Book pages 961\u2013995", "Ch 25 \u00b7 Customizing and Extending the Standard Library", "work/ch25", ch25_content),
    ("ch26", "26", "Advanced Templates",
     "Book pages 997\u20131036", "Ch 26 \u00b7 Advanced Templates", "work/ch26", ch26_content),
    ("ch27", "27", "Multithreaded Programming with C++",
     "Book pages 1037\u20131092", "Ch 27 \u00b7 Multithreaded Programming with C++", "work/ch27", ch27_content),
    ("ch28", "28", "Maximizing Software Engineering Methods",
     "Book pages 1095\u20131116", "Ch 28 \u00b7 Maximizing Software Engineering Methods", "work/ch28", ch28_content),
    ("ch29", "29", "Writing Efficient C++",
     "Book pages 1117\u20131143", "Ch 29 \u00b7 Writing Efficient C++", "work/ch29", ch29_content),
    ("ch30", "30", "Becoming Adept at Testing",
     "Book pages 1145\u20131167", "Ch 30 \u00b7 Becoming Adept at Testing", "work/ch30", ch30_content),
    ("ch31", "31", "Conquering Debugging",
     "Book pages 1169\u20131205", "Ch 31 \u00b7 Conquering Debugging", "work/ch31", ch31_content),
    ("ch32", "32", "Incorporating Design Techniques and Frameworks",
     "Book pages 1207\u20131230", "Ch 32 \u00b7 Design Techniques & Frameworks", "work/ch32", ch32_content),
    ("ch33", "33", "Applying Design Patterns",
     "Book pages 1231\u20131262", "Ch 33 \u00b7 Design Patterns", "work/ch33", ch33_content),
    ("ch34", "34", "Developing Cross-Platform and Cross-Language Applications",
     "Book pages 1263\u20131287", "Ch 34 \u00b7 Cross-Platform & Cross-Language",
     "work/ch34", ch34_content),
    ("ch35", "35", "Appendix A: C++ Interviews",
     "Book pages 1291\u20131315", "Appendix A \u00b7 C++ Interviews",
     "work/ch35", ch35_content),
    ("ch36", "36", "Appendix B: Annotated Bibliography",
     "Book pages 1317\u20131328", "Appendix B \u00b7 Annotated Bibliography",
     "work/ch36", ch36_content),
    ("ch37", "37", "Appendix C: Standard Library Header Files",
     "Book pages 1329\u20131338", "Appendix C \u00b7 Standard Library Header Files",
     "work/ch37", ch37_content),
    ("ch38", "38", "Appendix D: Introduction to UML",
     "Book pages 1287\u20131292", "Appendix D \u00b7 Introduction to UML",
     "work/ch38", ch38_content),
    ("ch39", "39", "Index",
     "Book pages 1293\u20131326", "Index \u00b7 Book Pages 1293\u20131326",
     "work/ch39", ch39_content),
]

# ---------------------------------------------------------------- classification
OUTPUT_PATTERNS = [
    re.compile(r"^(warning|error)\b", re.I),
    re.compile(r"(warning|error) C\d+"),
    re.compile(r"is deprecated"),
    re.compile(r"^There are \d+ ways"),
    re.compile(r"^int:\nMax int value"),
    re.compile(r"^5\nException caught"),
    re.compile(r"not all control paths return a value"),
    # Chapter 25 program outputs
    re.compile(r"^Found \d+ matching elements"),
    re.compile(r"^digraph Graph1"),
    # Chapter 2 program outputs
    re.compile(r"^Is the following a tab character"),
    re.compile(r"^Parsed value:"),
    re.compile(r"^Numbers: 1 and 2\."),
    re.compile(r"^\s*Default: Key 1"),
    # Chapter 7 program outputs
    re.compile(r"^Detected memory leaks!"),
    re.compile(r"^==\d+=="),
    re.compile(r"^Simple constructor called!"),
    # Chapter 8 program outputs
    re.compile(r"^cell \d+:"),
    re.compile(r"^Foo::m_value"),
    # Chapter 9 program outputs
    re.compile(r"^Iteration \d+"),
    re.compile(r"^Normal constructor"),
    re.compile(r"^Before exchange"),
    re.compile(r"^'Spreadsheet"),
    # Chapter 10 program outputs
    re.compile(r"^This is \w+'s version"),
    re.compile(r"^m_string (allocated|deallocated)"),
    re.compile(r"^Woof!"),
    re.compile(r"^(Gasoline tank|Batteries charged)"),
    re.compile(r"^(BaseStatic|DerivedStatic)"),
    re.compile(r"^(Normal|Efficient) estimator"),
    re.compile(r"^(Base|Derived)'s go"),
    re.compile(r"^Shy "),
    re.compile(r"^class Foo: Hello logger"),
    re.compile(r"^3Foo: Hello logger"),
    re.compile(r"^Weight: "),
    re.compile(r"overriding virtual function"),
    # Chapter 12 program outputs
    re.compile(r"^<source>:\d+"),
    # Chapter 20 program outputs
    re.compile(r"^Enter a number \(0 to stop\)"),
    re.compile(r"^Populate the vector:"),
    re.compile(r"^Enter elements for set 1:"),
    re.compile(r"^First element not"),
    # Chapter 21 program outputs
    re.compile(r"=== Regex \+ Locale Tour ==="),
    # Chapter 22 program outputs
    re.compile(r"=== Chrono Tour ==="),
    # Chapter 23 program outputs
    re.compile(r"=== Random Numbers Tour ==="),
    # Chapter 24 program outputs
    re.compile(r"=== Vocabulary Types Tour ==="),
    # Chapter 29 program outputs
    re.compile(r"^Starting loop using"),
    re.compile(r"^index\s+%time"),
    re.compile(r"^> "),
    re.compile(r"^Assertion failed"),
    re.compile(r"^Enter a file name"),
    re.compile(r"^\(gdb\)"),
    re.compile(r"^Reading symbols from"),
    # Chapter 33 program outputs
    re.compile(r"^Sedan: "),
    re.compile(r"^(Toyota|Ford)\n"),
    re.compile(r"^Logger constructor"),
    re.compile(r"^modified\("),
    re.compile(r"^<b><p>"),
    re.compile(r"^Shape::handleMessage"),
    re.compile(r"^20\d\d-\d\d-\d\d \d\d:"),
    # Chapter 34 program outputs
    re.compile(r"^ptr size is "),
    re.compile(r"^Written by C#"),
    re.compile(r"^Hello from Java!"),
    re.compile(r"^Login: "),
]

def is_output_block(text):
    for p in OUTPUT_PATTERNS:
        if p.search(text):
            return True
    return False

# ---------------------------------------------------------------- highlighting
KEYWORDS = set("""
alignas alignof and and_eq asm auto bitand bitor bool break case catch char char8_t char16_t
char32_t class compl concept const consteval constexpr constinit const_cast continue co_await
co_return co_yield decltype default delete do double dynamic_cast else enum explicit export extern
false float for friend goto if inline int long mutable namespace new noexcept not not_eq nullptr
operator or or_eq private protected public register reinterpret_cast requires return short signed
sizeof static static_assert static_cast struct switch template this thread_local throw true try
typedef typeid typename union unsigned using virtual void volatile wchar_t while xor xor_eq
import module export
""".split())

STDLIB = set("""
std string string_view vector array pair optional variant any expected span tuple map set multimap
multiset unordered_map unordered_set deque list forward_list stack queue priority_queue bitset
cout cin cerr clog endl print println format basic_string nullopt size_t byte numeric_limits
initializer_list logic_error invalid_argument runtime_error exception bad_optional_access
format_error strong_ordering weak_ordering partial_ordering to_underlying as_const is_eq is_neq
is_lt is_lteq is_gt is_gteq push_back emplace_back has_value value_or move forward make_unique
unique_ptr shared_ptr weak_ptr make_shared string_view getline to_string stoi stol stoul stoll
stoull stof stod stold to_chars from_chars to_chars_result from_chars_result chars_format errc
make_format_args vprint_unicode vprint_nonunicode vformat formatter format_to substr find replace
starts_with ends_with contains compare c_str data remove_prefix remove_suffix rfind append
locale strcpy strcat strlen strcmp sizeof npos
""".split())

TOKEN_RE = re.compile(
    r"""
    (?P<comment>//[^\n]*|/\*.*?\*/)
  | (?P<string>"(?:[^"\\\n]|\\.)*"|'(?:[^'\\\n]|\\.)*')
  | (?P<preproc>\#\s*\w+)
  | (?P<word>[A-Za-z_]\w*)
  | (?P<number>\b(?:0[xXbB][0-9A-Fa-f']+|\d[\d'']*(?:\.\d*)?(?:[eE][+-]?\d+)?)(?:f|F|u8|u|U|l|L|ll|LL|uz|F16|F32|F64|F128|BF16|bf16)?\b)
  | (?P<op>[{}()\[\];,]|[+\-*/%=<>!&|^~?:.]+)
    """,
    re.S | re.X,
)

def highlight(code):
    out = []
    pos = 0
    for m in TOKEN_RE.finditer(code):
        if m.start() > pos:
            out.append(html.escape(code[pos:m.start()]))
        kind = m.lastgroup
        txt = m.group(0)
        esc = html.escape(txt)
        if kind == "comment":
            out.append(f'<span class="c-com">{esc}</span>')
        elif kind == "string":
            out.append(f'<span class="c-str">{esc}</span>')
        elif kind == "preproc":
            out.append(f'<span class="c-pre">{esc}</span>')
        elif kind == "number":
            out.append(f'<span class="c-num">{esc}</span>')
        elif kind == "word":
            if txt in KEYWORDS:
                out.append(f'<span class="c-kw">{esc}</span>')
            elif txt in STDLIB:
                out.append(f'<span class="c-std">{esc}</span>')
            else:
                out.append(esc)
        else:
            out.append(esc)
        pos = m.end()
    out.append(html.escape(code[pos:]))
    return "".join(out)

# ---------------------------------------------------------------- data
def figure_uri(path):
    with open(os.path.join(ROOT, path), "rb") as f:
        b64 = base64.b64encode(f.read()).decode()
    return "data:image/png;base64," + b64

def load_demos():
    meta = [
        ("01_hello", "Ch1 \u00b7 Hello, World!", "The chapter's first program (p. 5-6)."),
        ("02_operators", "Ch1 \u00b7 Operators & precedence", "The \u201cfigure out the output\u201d program plus both parenthesizations (p. 20)."),
        ("03_optional", "Ch1 \u00b7 std::optional", "getData() returning a value or nothing (p. 40-41)."),
        ("04_separate_odds_evens", "Ch1 \u00b7 separateOddsAndEvens()", "The final vector + result-struct version (p. 68-69)."),
        ("05_employee_records", "Ch1 \u00b7 Employee Records System", "The full chapter capstone: Employee + Database + menu UI (p. 76-85). Try it with the sample input!"),
        ("06_string_basics", "Ch2 \u00b7 std::string basics", "Concatenation, comparison, memory, operations, s literals, raw strings (p. 90-96)."),
        ("07_string_view", "Ch2 \u00b7 std::string_view", "extractExtension() over strings, C strings, and raw buffers \u2014 zero copies (p. 100-102)."),
        ("08_numeric_conversions", "Ch2 \u00b7 Numeric conversions", "to_string/stoi plus <charconv> perfect round-tripping (p. 96-100)."),
        ("09_formatting", "Ch2 \u00b7 Formatting specifiers", "width, fill, align, sign, #, type, precision, 0 and ranges (p. 108-113)."),
        ("10_self_documenting", "Ch3 \u00b7 Self-documenting code", "Constants vs magic numbers, isEven() naming, decomposition (p. 125-135)."),
        ("11_chess_design", "Ch4 \u00b7 Chess design in action", "The chapter's chess design as runnable code: ChessBoard abstraction, ChessPiece hierarchy, the Figure 4.8 TakeTurn sequence (p. 200-225)."),
        ("12_multi_associative_array", "Ch5 \u00b7 AssociativeArray vs MultiAssociativeArray", "The chapter's worked example made runnable: the one-value-per-key overwrite problem, the has-a design of Figure 5.6, and why is-a would break the Liskov substitution principle (p. 238-242)."),
        ("13_extensible_shapes", "Ch6 \u00b7 Extensible shapes (Open/Closed)", "The chapter's extensibility example made runnable: the Square/Circle/Renderer design that must be edited for every new shape, replaced by an abstract Shape interface -- then a Triangle extends the system without touching Renderer (p. 258-260)."),
        ("14_smart_pointers", "Ch7 \u00b7 Smart pointers in action", "Chapter 7's memory story made runnable: a Simple object that announces construction/destruction, then unique_ptr sole ownership, shared_ptr reference counting (two owners, one free), and weak_ptr observing after the resource is gone -- no delete anywhere (p. 296-305)."),
        ("15_object_lifecycle", "Ch8 \u00b7 Object life cycle traced", "Chapter 8's SpreadsheetCell made observable: constructor, copy constructor, operator=, and destructor announce themselves -- stack destruction in reverse order, copy constructor vs operator= (declarations copy, assignments assign), self-assignment protection, and smart-pointer cleanup (p. 321-343)."),
        ("16_move_semantics", "Ch9 \u00b7 Move semantics traced", "Chapter 9's Spreadsheet with a dynamic grid that logs every special-member call: temporaries are MOVED (shallow hand-off of the pointer, source reset), never copied -- move constructor via std::move(), move into a vector with reallocation, and move assignment (p. 359-371)."),
        ("17_inheritance", "Ch10 \u00b7 Polymorphic SpreadsheetCell", "Chapter 10's abstract SpreadsheetCell hierarchy made runnable: pure virtual members, sibling StringSpreadsheetCell and DoubleSpreadsheetCell classes, a heterogeneous vector processed uniformly through base-class pointers, and virtual destruction (p. 432-438)."),
        ("18_misc_topics", "Ch11 \u00b7 Macros, static & varargs", "Chapter 11's legacy toolbox made observable: SQUARE macro pitfalls (textual substitution, double evaluation of arguments), #if/#elif conditional compilation, function-local static initialization, and C-style va_list variable-length argument lists (p. 488-500)."),
        ("19_templates", "Ch12 \u00b7 Templates & concepts", "Chapter 12's Grid class template made runnable: non-type parameters with defaults, member function templates converting between Grid types, a function template with a concept-constrained overload, and a custom Incrementable concept on auto (p. 505-549)."),
        ("20_io_streams", "Ch13 \u00b7 I/O & filesystem", "Chapter 13's stream toolbox made runnable: output manipulators, ostringstream building and istringstream parsing with quoted, file streams with open modes, and seekp/seekg/tellp random access -- the book's 54321 to 54021 seek test (p. 557-578)."),
        ("21_error_handling", "Ch14 \u00b7 Error handling", "Chapter 14's exception toolbox made runnable: a custom FileError hierarchy with what(), catching by reference-to-const, catch ordering, nested exceptions with throw_with_nested, bare-throw rethrow without slicing, and source_location in a custom exception (p. 590-613)."),
        ("22_operator_overloading", "Ch15 \u00b7 Operator overloading", "Chapter 15's SpreadsheetCell toolbox made runnable: unary minus, prefix and postfix increment with the dummy-int hack, nesting stream insertion/extraction, an explicit conversion operator, operator[] with const read-only access, and a Squarer functor (p. 641-653)."),
        ("23_standard_library", "Ch16 \u00b7 Standard Library overview", "Chapter 16's toolbox tour made runnable: std::numbers constants and cmp_greater safe mixed signed/unsigned comparisons, popcount/countl_one/bit_ceil from <bit>, the default container vector with sort/binary_search/accumulate, map vs unordered_map, a priority_queue, and a string_view (p. 671-677)."),
        ("24_iterators_ranges", "Ch17 \u00b7 Iterators & ranges", "Chapter 17's iterator and ranges toolbox made runnable: explicit iteration with distance(), ostream_iterator and back_inserter adapters, reverse iterators finding the last match, move_iterator construction, ranges::sort with a projection on a Person class, and a lazy views::iota/filter/transform/take pipeline with views::split (p. 706-731)."),
        ("25_containers", "Ch18 \u00b7 Standard Library containers", "Chapter 18's container families made runnable: vector insert/erase/capacity, deque at both ends, list sort/unique/remove, forward_list splice_after with before_begin, array through a span, queue/priority_queue/stack adapters, map/multimap/set with find/equal_range, unordered_map bucket stats, and bitset bitwise operators (p. 739-807)."),
        ("26_functional", "Ch19 \u00b7 Function pointers & lambdas", "Chapter 19's callback toolbox made runnable: findMatches() with function pointers and matchers, a pointer to a member function, the IsLargerThan functor, standard arithmetic/transparent/comparison functors with a heterogeneous set lookup and a min-first priority queue, bind/bind_front/not_fn with std::ref, std::function storing different functors, and lambdas: captures by value/reference, mutable, move capture with unique_ptr, generic and templated lambdas with a requires clause, lambdas as parameters and return values, stateless lambda to function pointer, recursion via std::function, std::invoke on functions and member functions, and erase_if() with a predicate (p. 814-841)."),
        ("27_algorithms", "Ch20 \u00b7 Standard Library algorithms", "Chapter 20's algorithm tour made runnable: find/find_if with function, functor and lambda callbacks, accumulate sums and products, the search family (find_if_not, adjacent_find, find_first_of, search, find_end, search_n) with a Boyer-Moore searcher, equal/mismatch/lexicographical_compare and all_of/any_of/none_of, count_if with captures, generate/transform/copy family, move/replace/erase_if and the remove-erase idiom, unique/shuffle/sample/reverse, shift_left/shift_right, for_each/for_each_n, partition_copy/partition, sort and nth_element, lower_bound/binary_search, set algorithms and merge, min/max/minmax/clamp, iota/reduce/inner_product/transform_reduce/exclusive_scan/partial_sum, and ranges::find/generate/for_each with views::filter (p. 845-880)."),
        ("28_regex_locale", "Ch21 \u00b7 String Localization and Regular Expressions",
         "Chapter 21's regex and locale tour made runnable: regex_match date validation with "
         "capture-group extraction, regex_search comment extraction with prefix()/suffix(), "
         "regex_iterator word splitting, regex_token_iterator over chosen submatch indices and "
         "-1 delimiter tokenization, regex_replace with $1/$2, format_no_copy and "
         "format_first_only, word-per-line replacement, back-reference and lookahead password "
         "validation, and locale-aware character classification/conversion plus stream imbue "
         "(p. 883-912)."),
        ("29_date_time", "Ch22 \u00b7 Date and Time Utilities",
         "Chapter 22's chrono tour made runnable: ratio compile-time rational numbers "
         "(add/compare/SI aliases), duration arithmetic and unit conversion with "
         "duration_cast, predefined duration types and literals, hh_mm_ss splitting, "
         "steady_clock timing, time_point arithmetic and time_point_cast, date "
         "construction with the 2020y/June/22d syntax and weekday calculation, "
         "serial-vs-field date arithmetic (the average-year surprise), and interactive "
         "regex + year_month_day date validation (p. 913-930)."),
        ("30_random_numbers", "Ch23 \u00b7 Random Number Facilities",
         "Chapter 23's random number tour made runnable: srand()/rand() same-seed "
         "reproducibility and RAND_MAX, random_device entropy, fixed-seed mt19937/"
         "minstd_rand/subtract_with_carry engine sequences, a shuffle_order_engine "
         "adapter, uniform_int_distribution with bind() + generate(), passing "
         "generators as std::function and auto, statistics for uniform/normal/bernoulli/"
         "binomial/poisson/exponential/discrete distributions, ASCII histograms of the "
         "uniform vs normal shapes from Figures 23.1/23.2, and an interactive dice loop "
         "in the style of Exercise 23-1 (p. 931-941)."),
        ("31_vocabulary_types", "Ch24 \u00b7 Additional Vocabulary Types",
         "Chapter 24's vocabulary type tour made runnable: variant with monostate, "
         "index/holds_alternative, get/get_if with bad_variant_access and visit with "
         "lambda and visitor; any with any_cast and reassignment; pair and tuple with "
         "get<N>/get<T>, tuple_element/tuple_size, CTAD, ref/cref references, "
         "structured bindings, tie with ignore, tuple_cat, comparisons, tie-based "
         "operator<=>, make_from_tuple and apply; the optional monadic chain and "
         "std::expected (emulated for -std=c++20) reproducing the book's parseInteger "
         "results; and an Exercise 24-3 style name=value parser into "
         "pair<string, variant<bool,int,string>> (p. 943-957)."),
        ("32_customizing_stdlib", "Ch25 \u00b7 Customizing and Extending the Standard Library",
         "Chapter 25's case studies made runnable: a constrained find_all() algorithm "
         "(forward_iterator + output_iterator + indirect_unary_predicate concepts) and its "
         "modernized form with sentinels and projections reproducing the book's exact outputs; "
         "a Standard Library-style directed_graph<T> with graph_node adjacency lists, "
         "insert/insert_edge/erase/erase_edge, operator==, get_adjacent_nodes_values, a "
         "bidirectional const iterator with reverse iterators via std::reverse_iterator, "
         "begin/end/cbegin/cend, pair<iterator,bool> insert, initializer_list and range "
         "interfaces (CTAD-friendly), at() bounds checking, and a to_dot() printer emitting "
         "the book's DOT output verbatim; plus Exercises 25-1 transform_if, 25-2 "
         "generate_fibonacci (loop-free, via std::generate), 25-3 find(), and 25-4 "
         "contains() (p. 961-995)."),
        ("33_advanced_templates", "Ch26 \u00b7 Advanced Templates",
         "Chapter 26's advanced template techniques made runnable: a concept-constrained "
         "Grid with template template and non-type parameters; class template partial "
         "specialization (const char* and a Grid<U*> owning unique_ptr cells with deep-copy "
         "semantics reproducing the book's 3/3/6 output); Find() emulating function partial "
         "specialization with overloads; template recursion in NDGrid, Factorial<6> = 720, "
         "Loop<3> unrolling, and TuplePrint three ways (class recursion, default-N function "
         "recursion, index_sequence + folding); variadic processValues with perfect "
         "forwarding, constexpr if, mixin class packs, and fold expressions (sumValues, "
         "allEven/anyEven with empty-pack identities); type traits (tag dispatch with "
         "true_type/false_type, is_same_v, conditional + is_nothrow_move_assignable, "
         "hand-rolled my_remove_pointer, enable_if/SFINAE checkType and its requires-clause "
         "replacement, conjunction_v/disjunction_v/negation_v), static_assert; plus all six "
         "exercises: KeyValuePair partial specialization, compile-time Fibonacci with "
         "template recursion and a variable template, a non-recursive consteval Fibonacci, "
         "fold-based push_back_values/insert_values, and trait-checked multiply() in "
         "non-abbreviated and abbreviated forms (p. 997-1036)."),
        ("34_multithreading", "Ch27 \u00b7 Multithreaded Programming with C++",
         "Chapter 27's threading library made runnable, deterministic by design (threads "
         "record results in per-thread buffers printed after join/get(), never interleaved): "
         "launching threads with a free function, functor, lambda, and member pointer "
         "(Calculator 21*2 = 42); thread-local vs shared counters; jthread cancellation with "
         "stop_token and cooperative completion; exception_ptr capture and rethrow across "
         "threads; atomic<int> 10x100 = 1000 with compare_exchange_strong atomicallyMultiply, "
         "and Exercise 27-6 atomicMin; atomic wait/notify; std::call_once initializing shared "
         "resources exactly once; lock_guard, osyncstream, and a 200ms timed_mutex try; a "
         "condition-variable producer/consumer queue; a latch joining three workers; barriers "
         "with Exercise 27-5's robot iteration protocol (main waits until all robots started, "
         "prepares each iteration, then releases them); counting_semaphore proven at four "
         "concurrent holders and a binary_semaphore capped at one; promise, packaged_task, "
         "async, exceptions through futures, and shared_future with two waiters; the "
         "multithreaded Logger processing 20 entries; a one-worker thread pool; a minimal "
         "coroutine generator; and Exercise 27-4's parallel Fibonacci "
         "(Fib(4, 9, 14, 17) = 3, 34, 377, 1597, sum 2011) (p. 1037-1092)."),
        ("35_software_engineering", "Ch28 \u00b7 Maximizing Software Engineering Methods",
         "Chapter 28 is about process, not code, so this demo makes the chapter's two "
         "concrete mechanisms runnable and deterministic: a miniature in-memory version "
         "control system exercising exactly the book's terminology (repository, working "
         "copy, commit/revisions, label or tag, branch for a release, conflict and manual "
         "resolve when both branches changed main.cpp, merge back into trunk, revert to "
         "the tagged v1.0 revision, and the full history log), and a scripted Scrum "
         "simulation: a prioritized product backlog broken into sprint backlogs over "
         "three 2-week sprints, the daily standup's three questions, ASCII burn-down "
         "charts of remaining hours, sprint reviews with stakeholder demos, and sprint "
         "retrospectives for continuous improvement, closing with a quick reference of "
         "the life cycle models (waterfall, sashimi, spiral-like, agile), methodologies "
         "(Scrum, UP, RUP, XP, Software Triage), and the three kinds of version control "
         "(p. 1095-1116)."),
        ("36_efficiency", "Ch29 \u00b7 Writing Efficient C++",
         "Chapter 29's efficiency lessons made measurable with deterministic counters "
         "(wall-clock timings are not reproducible): hidden temporary objects counted "
         "per construction/destruction around SpreadsheetCell-style operator+ calls "
         "(aThirdCell = myCell + 5.6 builds two temporaries), the book's object pool "
         "with placement new, a shared_ptr custom deleter returning objects to the free "
         "list, and the doubling chunk growth (5, 10, ...) proven with 30 acquisitions "
         "and zero outstanding objects, the NameDB profiling case run as both designs "
         "with exact work counters -- the vector design's 1,000,000 linear-search entry "
         "visits versus the map redesign's 30,471 key comparisons, mirroring gprof's "
         "14.06s to 0.21s finding and the Visual C++ drill-down that showed "
         "nameExists() and incrementNameCount() dominating -- plus rank lookups and "
         "Mark Unreachable Code's default: unreachable() switch (p. 1117-1143)."),
        ("37_testing", "Ch30 \u00b7 Becoming Adept at Testing",
         "A runnable unit test suite for ObjectPool \u2014 the chapter's six tests plus a "
         "regression test and factorial property tests (p. 1145-1167)."),
        ("38_debugging", "Ch31 \u00b7 Conquering Debugging",
         "The chapter's debugging story: the RingBuffer trace, the fixed "
         "ArticleCitations::readFile on both test files, and the m_numCitations = -1 root "
         "cause (p. 1169-1205)."),
        ("39_design", "Ch32 \u00b7 Design Techniques & Frameworks",
         "Design techniques in action: copy-and-swap strong exception safety, an RAII "
         "guard, the double dispatch truth table, a CRTP mixin, and the sum lambda "
         "(p. 1207-1230)."),
        ("40_patterns", "Ch33 \u00b7 Applying Design Patterns",
         "Design patterns in action: a strategy-injected logger, car and product "
         "factories, a logger adapter, a game-player proxy, a variadic Event observer, "
         "HTML decorators, the mouse-event handler chain, and a true singleton logger "
         "(p. 1231-1262)."),
        ("41_crossplatform", "Ch34 \u00b7 Cross-Platform & Cross-Language",
         "Cross-platform and cross-language techniques made runnable: every "
         "standard and cstdint integer size, pointer vs uintptr_t sizes, "
         "std::endian detection and the byte layout of 513, 16/32-bit endian "
         "swapping (Exercise 34-2), a C-style handles-and-free() networking "
         "library wrapped in RAII HostRecord/WebHost classes, and the userlog "
         "password-encryption script driving an extern-C encryptString "
         "(p. 1263-1287)."),
        ("42_interview", "Appendix A \u00b7 C++ Interviews",
         "The appendix's interview topics made runnable: the Gwenyth "
         "reference-member constructor fix, the reviewed Buggy class, "
         "std::string vs C-style strings, unique_ptr cleanup, a Fraction "
         "operator overload, const/constexpr/mutable, the remove-erase idiom, "
         "optional/variant, and a seeded deterministic pseudorandom generator "
         "(p. 1291-1315)."),
        ("43_bibliography", "Appendix B \u00b7 Annotated Bibliography",
         "The appendix's reading list as a runnable catalog: reference "
         "entries with authors, titles, and years grouped by category and "
         "sorted with STL algorithms, a year-based filter, and per-category "
         "counts (p. 1317-1328)."),
        ("44_header_inventory", "Appendix C \u00b7 Standard Library Header Files",
         "The appendix's header catalog as a runnable inventory: the 107 "
         "C++23 Standard Library headers in the appendix's eight categories, "
         "the C subset, the nine headers added with C++23, and the C headers "
         "removed since C++20 (p. 1329-1338)."),
        ("45_uml_notation", "Appendix D \u00b7 Introduction to UML",
         "The appendix's UML vocabulary as a runnable catalog: visibility "
         "marks, the six class relationship kinds with their visual notation, "
         "and multiplicity notation applied to the appendix's own examples "
         "(p. 1287-1292)."),
        ("46_index_lookup", "Index \u00b7 Book Pages 1293\u20131326",
         "The index's job as a small runnable program: an inverted index "
         "over a verbatim slice of the book's own index entries with "
         "page-range expansion, prefix lookup, and per-letter statistics "
         "(p. 1293-1326)."),
    ]
    demos = []
    for name, title, desc in meta:
        src = open(os.path.join(ROOT, "demo", name + ".cpp")).read()
        out_path = os.path.join(ROOT, "work/bin", "out_" + name.split("_")[0] + ".txt")
        out = open(out_path).read() if os.path.exists(out_path) else ""
        stdin = ""
        if name == "05_employee_records":
            stdin = "1\nJohn\nDoe\n1\nJane\nSmith\n3\n1000\n5000\n2\n1002\n4\n5\n6\n0\n"
        demos.append({"id": name, "title": title, "desc": desc, "source": src,
                      "expected": out, "stdin": stdin})
    return demos

# ---------------------------------------------------------------- html pieces
def render_code_block(b, page):
    if is_output_block(b["text"]):
        label = f"Program output &middot; book p.&nbsp;{page}"
        kind = "out"
    else:
        label = f"C++ code &middot; book p.&nbsp;{page}"
        kind = "code"
    body = highlight(b["text"])
    return (
        f'<figure class="listing {kind}">'
        f'<figcaption><span class="tag">{label}</span>'
        f'<button class="copy" type="button">Copy</button></figcaption>'
        f'<pre><code>{body}</code></pre></figure>'
    )

def render_callouts(callouts):
    return "".join(
        f'<div class="callout {k.lower()}"><span class="kind">{k}</span><div>{h}</div></div>'
        for k, h in callouts
    )

def slugify(title):
    s = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
    return s or "x"

def build():
    content_parts = []
    toc_parts = []
    total_blocks = 0

    for chkey, chnum, chtitle, chpages, chshort, workdir, mod in CHAPTERS:
        blocks = json.load(open(os.path.join(ROOT, workdir, "code_blocks.json")))
        total_blocks += len(blocks)
        by_section = {}
        for b in blocks:
            by_section.setdefault(b["section"], []).append(b)
        used = set()

        # chapter divider + intro
        toc_parts.append(f'<h2 class="toc-chapter">{html.escape(chshort)}</h2>')
        toc_parts.append(f'<a class="lv3" href="#{chkey}-intro">{html.escape(chtitle)}</a>')
        content_parts.append(
            f'<section id="{chkey}-intro" class="chapter-divider">'
            f'<div class="ch-kicker">Chapter {chnum}</div>'
            f'<h2 class="ch-title">{html.escape(chtitle)}</h2>'
            f'<div class="ch-pages">{html.escape(chpages)}</div>'
            f'<div class="summary">{mod.INTRO}</div></section>'
        )

        counter = {}
        for level, title, summary, callouts in mod.SECTIONS:
            sid = slugify(title)
            counter[sid] = counter.get(sid, 0) + 1
            if counter[sid] > 1:
                sid += f"-{counter[sid]}"
            sid = f"{chkey}-{sid}"
            blks = by_section.get(title, [])
            used.add(title)
            figs = mod.FIGURES.get(title, [])
            parts = [f'<section id="{sid}" class="sec lv{level}">']
            parts.append(f'<h{level+1} class="sec-title">{html.escape(title)}</h{level+1}>')
            parts.append(f'<div class="summary">{summary}</div>')
            parts.append(render_callouts(callouts))
            for fpath, cap in figs:
                parts.append(
                    f'<figure class="bookfig"><img src="{figure_uri(fpath)}" alt="{html.escape(cap)}" loading="lazy">'
                    f'<figcaption>{html.escape(cap)} <span class="credit">(from the book)</span></figcaption></figure>'
                )
            for b in blks:
                parts.append(render_code_block(b, b["page"]))
            parts.append("</section>")
            content_parts.append("".join(parts))
            if level <= 4:
                toc_parts.append(f'<a class="lv{level}" href="#{sid}">{html.escape(title)}</a>')

        unknown = set(by_section) - used
        if unknown:
            print(f"WARNING [{chkey}]: code blocks in unknown sections:", unknown)

    demos = load_demos()
    demos_json = json.dumps(demos).replace("</", "<\\/")

    html_doc = TEMPLATE
    html_doc = html_doc.replace("__TOC__", "\n".join(toc_parts))
    html_doc = html_doc.replace("__CONTENT__", "\n".join(content_parts))
    html_doc = html_doc.replace("__DEMOS_JSON__", demos_json)
    html_doc = html_doc.replace("__BLOCKCOUNT__", str(total_blocks))
    out_path = os.path.join(ROOT, "chapter1.html")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(html_doc)
    print("wrote", out_path, os.path.getsize(out_path) // 1024, "KB,",
          total_blocks, "code panels,", len(demos), "demo examples")

# ---------------------------------------------------------------- template
TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Professional C++ (6e) — Chapters 1–39 Summary: from Crash Course to the Complete Index</title>
<style>
:root{
  --bg:#f6f7fb; --panel:#ffffff; --ink:#1c2333; --muted:#5b6472; --line:#e4e7ee;
  --accent:#1d4ed8; --accent2:#0e7490; --code-bg:#101827; --code-ink:#e6edf7;
  --com:#93a1b5; --str:#9ae6a0; --num:#f6c177; --pre:#c4b5fd; --kw:#7cc7ff; --std:#f39bc4;
  --warn-bg:#fff7e6; --warn-line:#f0b429; --note-bg:#eef4ff; --note-line:#5b8def;
  --tip-bg:#e9f9ef; --tip-line:#3fae62; --out-bg:#0b1220;
}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{margin:0;background:var(--bg);color:var(--ink);
  font:16px/1.65 "Segoe UI",system-ui,-apple-system,"Helvetica Neue",Arial,sans-serif}
a{color:var(--accent);text-decoration:none}
a:hover{text-decoration:underline}
.layout{display:flex;min-height:100vh}
/* sidebar */
.sidebar{width:300px;flex:0 0 300px;position:sticky;top:0;height:100vh;overflow-y:auto;
  background:#111a2e;color:#c9d4e8;padding:22px 16px 40px}
.sidebar h2{font-size:12px;letter-spacing:.14em;text-transform:uppercase;color:#8fa3c4;margin:18px 0 8px}
.sidebar h2.toc-chapter{color:#e8b755;border-top:1px solid #2a3a5c;padding-top:14px}
.sidebar .brand{font-size:17px;font-weight:700;color:#fff;line-height:1.35}
.sidebar .brand small{display:block;font-weight:400;color:#9db1cf;font-size:12px;margin-top:6px}
.sidebar a{display:block;color:#c9d4e8;padding:5px 10px;border-radius:7px;font-size:13.5px;line-height:1.4}
.sidebar a:hover{background:#1d2b47;text-decoration:none;color:#fff}
.sidebar a.lv3{font-weight:700;margin-top:6px;color:#fff}
.sidebar a.lv4{padding-left:22px;color:#aebbd4}
.sidebar a.active{background:#24406e;color:#fff}
.sidebar .demo-link{margin-top:18px;display:block;background:#1d4ed8;color:#fff;text-align:center;
  padding:10px;border-radius:9px;font-weight:600}
.toc-toggle{display:none;width:100%;margin-top:14px;background:#1d2b47;color:#fff;border:1px solid #33507f;
  border-radius:9px;padding:11px;font-size:14px;font-weight:600;cursor:pointer}
/* floating jump button — reach the live demo from anywhere */
.float-demo{position:fixed;right:22px;bottom:22px;z-index:60;display:none;
  background:linear-gradient(135deg,#1d4ed8,#0e7490);color:#fff;text-decoration:none;
  padding:14px 22px;border-radius:999px;font-size:15px;font-weight:700;
  box-shadow:0 12px 32px rgba(29,78,216,.5)}
.float-demo:hover{text-decoration:none;filter:brightness(1.12)}
.float-demo.show{display:inline-block}
/* main */
.main{flex:1;min-width:0;padding:0 44px 90px}
.hero{margin:26px 0 10px;background:linear-gradient(135deg,#16233f,#1d3a6e 55%,#0e7490);
  color:#fff;border-radius:18px;padding:34px 38px;box-shadow:0 16px 40px rgba(23,43,90,.25)}
.hero .kicker{font-size:12.5px;letter-spacing:.18em;text-transform:uppercase;opacity:.85}
.hero h1{margin:10px 0 6px;font:700 30px/1.25 Georgia,"Times New Roman",serif}
.hero .subtitle{font-size:17px;opacity:.92}
.hero .meta{margin-top:16px;display:flex;flex-wrap:wrap;gap:10px}
.hero .chip{background:rgba(255,255,255,.14);border:1px solid rgba(255,255,255,.22);
  border-radius:999px;padding:5px 13px;font-size:12.5px}
.chapter-divider{margin:34px 0 8px;padding:26px 30px;border-radius:16px;color:#fff;
  background:linear-gradient(120deg,#0f2b52,#155e75);box-shadow:0 12px 30px rgba(15,43,82,.25)}
.chapter-divider .ch-kicker{font-size:12px;letter-spacing:.2em;text-transform:uppercase;opacity:.85}
.chapter-divider .ch-title{font:700 26px/1.3 Georgia,"Times New Roman",serif;margin:8px 0 4px}
.chapter-divider .ch-pages{font-size:13px;opacity:.8;margin-bottom:10px}
.chapter-divider .summary{color:#e7eefb}
.chapter-divider .summary code{background:rgba(255,255,255,.14);border-color:rgba(255,255,255,.2);color:#dceafe}
.chapter-divider .chapter-bullets{columns:2;gap:26px}
@media (max-width:1080px){.chapter-divider .chapter-bullets{columns:1}}
.card{background:var(--panel);border:1px solid var(--line);border-radius:14px;padding:22px 26px;
  margin:22px 0;box-shadow:0 3px 14px rgba(24,39,75,.05)}
.intro p{margin:.7em 0}
.chapter-bullets{columns:2;gap:26px;margin:.6em 0 .2em;padding-left:1.1em}
.chapter-bullets li{margin:.35em 0;break-inside:avoid}
section.sec{margin:30px 0 10px;scroll-margin-top:18px}
.sec-title{font:700 24px/1.3 Georgia,"Times New Roman",serif;margin:26px 0 10px;
  padding-bottom:8px;border-bottom:2px solid var(--line)}
.lv4 .sec-title{font-size:20px;color:#22304d}
.lv5 .sec-title{font-size:17px;font-family:inherit;color:#31415f;border-bottom:1px dashed var(--line)}
.summary{color:#28324a}
.summary code{background:#eef1f7;border:1px solid #dde3ee;border-radius:5px;padding:.08em .38em;
  font:13.5px/1.5 "Cascadia Code","JetBrains Mono",Consolas,monospace;color:#0f3d8c}
/* callouts */
.callout{display:flex;gap:12px;border-radius:10px;padding:12px 16px;margin:14px 0;font-size:14.8px;
  border:1px solid var(--line);border-left-width:5px}
.callout .kind{font-size:11px;font-weight:800;letter-spacing:.1em;padding:3px 8px;height:fit-content;
  border-radius:5px;color:#fff;flex:0 0 auto}
.callout.note{background:var(--note-bg);border-left-color:var(--note-line)}
.callout.note .kind{background:var(--note-line)}
.callout.warning{background:var(--warn-bg);border-left-color:var(--warn-line)}
.callout.warning .kind{background:#c98a08}
.callout.tip{background:var(--tip-bg);border-left-color:var(--tip-line)}
.callout.tip .kind{background:var(--tip-line)}
.callout code{background:rgba(255,255,255,.65);border-radius:4px;padding:.05em .35em;font-size:13px}
/* code listings */
.listing{margin:16px 0;border-radius:11px;overflow:hidden;background:var(--code-bg);
  box-shadow:0 6px 18px rgba(15,23,42,.18)}
.listing figcaption{display:flex;justify-content:space-between;align-items:center;
  background:#1b2740;color:#9fb2d4;font-size:11.5px;letter-spacing:.06em;text-transform:uppercase;
  padding:7px 14px}
.listing.out figcaption{background:#232f27;color:#a7d8b2}
.listing pre{margin:0;padding:15px 18px;overflow-x:auto}
.listing code{font:13px/1.62 "Cascadia Code","JetBrains Mono",Consolas,"Courier New",monospace;
  color:var(--code-ink);white-space:pre}
.listing.out{background:var(--out-bg)}
.listing.out code{color:#b9f6c5}
.copy{background:#2c3e63;color:#cfe0ff;border:0;border-radius:6px;padding:3px 10px;font-size:11px;
  cursor:pointer;letter-spacing:.04em}
.copy:hover{background:#3b5288}
.c-com{color:var(--com);font-style:italic}
.c-str{color:var(--str)}
.c-num{color:var(--num)}
.c-pre{color:var(--pre)}
.c-kw{color:var(--kw);font-weight:600}
.c-std{color:var(--std)}
/* figures */
.bookfig{margin:22px auto;text-align:center;max-width:640px}
.bookfig img{max-width:100%;border:1px solid var(--line);border-radius:10px;background:#fff;
  padding:8px;box-shadow:0 8px 22px rgba(24,39,75,.08)}
.bookfig figcaption{font-size:13.5px;color:var(--muted);margin-top:8px}
.credit{opacity:.75;font-style:italic}
ol.exercises li{margin:.55em 0}
/* live demo */
#live-demo{scroll-margin-top:18px}
.demo-grid{display:grid;grid-template-columns:1fr 1fr;gap:18px}
@media (max-width:1080px){.demo-grid{grid-template-columns:1fr}}
.demo-row{margin:12px 0}
.demo-row label{display:block;font-size:12px;font-weight:700;letter-spacing:.08em;
  text-transform:uppercase;color:var(--muted);margin-bottom:6px}
select,textarea{width:100%;border:1px solid var(--line);border-radius:9px;padding:10px 12px;
  font:13px/1.55 "Cascadia Code","JetBrains Mono",Consolas,monospace;color:var(--ink);background:#fbfcfe}
textarea{resize:vertical}
#demo-code{min-height:320px}
#demo-stdin{min-height:74px}
.runbar{display:flex;align-items:center;gap:12px;margin:8px 0}
.btn{background:var(--accent);color:#fff;border:0;border-radius:9px;padding:10px 22px;
  font-size:15px;font-weight:650;cursor:pointer;box-shadow:0 6px 16px rgba(29,78,216,.3)}
.btn:hover{background:#1e40af}
.btn:disabled{opacity:.55;cursor:wait}
.hint{font-size:12.5px;color:var(--muted)}
#demo-out{background:var(--out-bg);color:#b9f6c5;border-radius:11px;padding:14px 16px;
  font:12.8px/1.6 "Cascadia Code","JetBrains Mono",Consolas,monospace;white-space:pre-wrap;
  min-height:150px;max-height:430px;overflow:auto;border:1px solid #24324f}
#demo-out .err{color:#ff9d9d}
#demo-out .meta{color:#8fa6cc}
.demo-note{font-size:14px;background:#f2f6ff;border:1px solid #d7e2fb;border-radius:10px;
  padding:12px 16px;margin:14px 0}
.verified{margin-top:10px}
.verified summary{cursor:pointer;font-size:13px;color:var(--muted)}
.verified pre{background:#0b1220;color:#b9f6c5;border-radius:9px;padding:12px 14px;overflow:auto;
  font:12.2px/1.55 "Cascadia Code",Consolas,monospace;max-height:300px}
footer{text-align:center;color:var(--muted);font-size:13px;margin-top:60px}
@media (max-width:920px){
  .layout{flex-direction:column}
  .sidebar{position:relative;width:100%;flex:none;height:auto;max-height:none;overflow:visible}
  .toc-toggle{display:block}
  .toc-body{display:none}
  .sidebar.open .toc-body{display:block}
  .main{padding:0 18px 60px}
  .hero{padding:24px 22px}
  .hero h1{font-size:23px}
  .float-demo{right:14px;bottom:14px;padding:12px 18px;font-size:14px}
}
</style>
</head>
<body>
<div class="layout">
  <nav class="sidebar" id="toc">
    <div class="brand">Professional C++, 6th Edition
      <small>Marc Gregoire &middot; Wiley 2024 &middot; Study Summary</small></div>
    <a class="demo-link" href="#live-demo">&#9654;&#65039; Live demo &mdash; run the code</a>
    <button class="toc-toggle" id="toc-toggle">&#9776; Table of contents &#9662;</button>
    <div class="toc-body" id="toc-body">
    <h2>Summary &amp; annotated code</h2>
    __TOC__
    <h2>Enjoy!</h2>
    <a href="#live-demo" class="lv4">Run 39 examples with real g++</a>
    <a href="#ch8-summary" class="lv4">Final summary (Ch8)</a>
    <a href="#ch9-summary" class="lv4">Final summary (Ch9)</a>
    <a href="#ch10-summary" class="lv4">Final summary (Ch10)</a>
    <a href="#ch11-summary" class="lv4">Final summary (Ch11)</a>
    <a href="#ch12-summary" class="lv4">Final summary (Ch12)</a>
    <a href="#ch13-summary" class="lv4">Final summary (Ch13)</a>
    <a href="#ch14-summary" class="lv4">Final summary (Ch14)</a>
    <a href="#ch15-summary" class="lv4">Final summary (Ch15)</a>
    <a href="#ch16-summary" class="lv4">Final summary (Ch16)</a>
    <a href="#ch17-summary" class="lv4">Final summary (Ch17)</a>
    <a href="#ch18-summary" class="lv4">Final summary (Ch18)</a>
    <a href="#ch19-summary" class="lv4">Final summary (Ch19)</a>
    <a href="#ch20-summary" class="lv4">Final summary (Ch20)</a>
    <a href="#ch21-summary" class="lv4">Final summary (Ch21)</a>
    <a href="#ch22-summary" class="lv4">Final summary (Ch22)</a>
    <a href="#ch23-summary" class="lv4">Final summary (Ch23)</a>
    <a href="#ch24-summary" class="lv4">Final summary (Ch24)</a>
    <a href="#ch25-summary" class="lv4">Final summary (Ch25)</a>
    <a href="#ch26-summary" class="lv4">Final summary (Ch26)</a>
    <a href="#ch27-summary" class="lv4">Final summary (Ch27)</a>
    <a href="#ch28-summary" class="lv4">Final summary (Ch28)</a>
    <a href="#ch29-summary" class="lv4">Final summary (Ch32)</a>
    <a href="#ch1-exercises" class="lv4">Ch1 exercises</a>
    <a href="#ch2-exercises" class="lv4">Ch2 exercises</a>
    <a href="#ch3-exercises" class="lv4">Ch3 exercises</a>
    <a href="#ch4-exercises" class="lv4">Ch4 exercises</a>
    <a href="#ch5-exercises" class="lv4">Ch5 exercises</a>
    <a href="#ch6-exercises" class="lv4">Ch6 exercises</a>
    <a href="#ch7-exercises" class="lv4">Ch7 exercises</a>
    <a href="#ch8-exercises" class="lv4">Ch8 exercises</a>
    <a href="#ch9-exercises" class="lv4">Ch9 exercises</a>
    <a href="#ch10-exercises" class="lv4">Ch10 exercises</a>
    <a href="#ch11-exercises" class="lv4">Ch11 exercises</a>
    <a href="#ch12-exercises" class="lv4">Ch12 exercises</a>
    <a href="#ch13-exercises" class="lv4">Ch13 exercises</a>
    <a href="#ch14-exercises" class="lv4">Ch14 exercises</a>
    <a href="#ch15-exercises" class="lv4">Ch15 exercises</a>
    <a href="#ch16-exercises" class="lv4">Ch16 exercises</a>
    <a href="#ch17-exercises" class="lv4">Ch17 exercises</a>
    <a href="#ch18-exercises" class="lv4">Ch18 exercises</a>
    <a href="#ch19-exercises" class="lv4">Ch19 exercises</a>
    <a href="#ch20-exercises" class="lv4">Ch20 exercises</a>
    <a href="#ch21-exercises" class="lv4">Ch21 exercises</a>
    <a href="#ch22-exercises" class="lv4">Ch22 exercises</a>
    <a href="#ch23-exercises" class="lv4">Ch23 exercises</a>
    <a href="#ch24-exercises" class="lv4">Ch24 exercises</a>
    <a href="#ch25-exercises" class="lv4">Ch25 exercises</a>
    <a href="#ch26-exercises" class="lv4">Ch26 exercises</a>
    <a href="#ch27-exercises" class="lv4">Ch27 exercises</a>
    <a href="#ch28-exercises" class="lv4">Ch28 exercises</a>
    <a href="#ch29-exercises" class="lv4">Ch32 exercises</a>
    </div>
  </nav>
  <main class="main">
    <header class="hero">
      <div class="kicker">Study summary &middot; annotated code &middot; live demo</div>
      <h1>Professional C++ &mdash; Chapters 1&ndash;39</h1>
      <div class="subtitle">From &ldquo;Hello, World&rdquo; and the Employee Records System to
        <code style="color:#cfe3ff">std::string</code>, the formatting library,
        professional program design, designing with classes, designing for reuse,
        memory management, classes &amp; objects in depth, mastering classes,
        modules &amp; header files, templates &amp; concepts, handling errors, overloading C++ operators, an overview of the C++ Standard Library, iterators &amp; the ranges library, the Standard Library containers, function pointers, function objects &amp; lambda expressions, mastering the Standard Library algorithms, string localization and regular expressions, date and time utilities, random number facilities, and additional vocabulary types &mdash;
        with the book&rsquo;s own
        figures and code listings embedded on this page.</div>
      <div class="meta">
        <span class="chip">&#128218; Professional C++ (6th Edition)</span>
        <span class="chip">&#9998;&#65039; Marc Gregoire</span>
        <span class="chip">&#128196; Book pages 55&ndash;1378</span>
        <span class="chip">&#9889; C++23 (with pre-C++23 fallbacks)</span>
        <span class="chip">&#128200; __BLOCKCOUNT__ code &amp; output panels embedded</span>
        <span class="chip">&#128444;&#65039; 112 book figures embedded</span>
        <span class="chip">&#9654;&#65039; 46 runnable demo examples</span>
      </div>
    </header>
    __CONTENT__

    <section id="live-demo" class="card">
      <h2 class="sec-title">&#9654;&#65039; Live Demo &mdash; Compile &amp; Run Real C++</h2>
      <div class="demo-note">
        This demo server compiles your code with <strong>real g++ (GCC 12)</strong> in the sandbox and shows
        actual program output. The book&rsquo;s listings use C++23 modules (<code>import std;</code>) and
        <code>std::println()</code>/<code>std::format()</code>; on this GCC&nbsp;12 toolchain the runnable
        versions use exactly the fallbacks the book describes for older compilers: <code>#include</code>
        headers + I/O streams (see <a href="#ch1-i-o-streams">I/O Streams</a>, Ch. 1) and
        <code>&lt;iomanip&gt;</code>-style formatting (Ch. 2). Edit the code below and press
        <strong>Run</strong> (or Ctrl+Enter).
      </div>
      <div class="demo-grid">
        <div>
          <div class="demo-row">
            <label for="demo-select">Example from the chapters</label>
            <select id="demo-select"></select>
          </div>
          <div class="demo-row">
            <label for="demo-code">C++ source (editable)</label>
            <textarea id="demo-code" spellcheck="false"></textarea>
          </div>
          <div class="demo-row">
            <label for="demo-stdin">Standard input (piped to the program)</label>
            <textarea id="demo-stdin" spellcheck="false" placeholder="optional input, e.g. menu choices for the Employee Records System"></textarea>
          </div>
          <div class="runbar">
            <button class="btn" id="demo-run">Run &#9654;</button>
            <span class="hint">g++ -std=c++20 &middot; 5&nbsp;s timeout &middot; output capped at 32&nbsp;KB</span>
          </div>
        </div>
        <div>
          <div class="demo-row">
            <label>Console output</label>
            <div id="demo-out"><span class="meta">Press Run to compile and execute the selected example.</span></div>
          </div>
          <details class="verified">
            <summary>Verified output from the sandbox (captured when this page was built)</summary>
            <pre id="demo-expected"></pre>
          </details>
        </div>
      </div>
    </section>

    <footer>
      Summary, embedded figures &amp; code extracted from <em>Professional C++</em>, 6th Edition
      (Marc Gregoire, Wiley 2024), Chapters 1&ndash;39 &mdash; for study purposes.
      Built from the PDF in this repository.
    </footer>
  </main>
</div>
<a class="float-demo" id="float-demo" href="#live-demo">&#9654;&#65039; Live demo &mdash; run the code</a>
<script type="application/json" id="demo-data">__DEMOS_JSON__</script>
<script>
// ---------- TOC highlighting ----------
const tocLinks = [...document.querySelectorAll('.sidebar a[href^="#ch"]')];
const byId = new Map(tocLinks.map(a => [a.getAttribute('href').slice(1), a]));
const obs = new IntersectionObserver(entries => {
  for (const e of entries) {
    if (e.isIntersecting) {
      tocLinks.forEach(a => a.classList.remove('active'));
      const link = byId.get(e.target.id);
      if (link) { link.classList.add('active'); }
    }
  }
}, {rootMargin:'-15% 0px -75% 0px'});
document.querySelectorAll('section[id]').forEach(s => obs.observe(s));

// ---------- floating "Live demo" button (visible once you scroll) ----------
const floatBtn = document.getElementById('float-demo');
window.addEventListener('scroll', () => {
  floatBtn.classList.toggle('show', window.scrollY > 700);
}, {passive:true});

// ---------- mobile TOC toggle ----------
const tocToggle = document.getElementById('toc-toggle');
const sidebar = document.getElementById('toc');
tocToggle.addEventListener('click', () => sidebar.classList.toggle('open'));
document.querySelectorAll('.sidebar a[href^="#"]').forEach(a => {
  a.addEventListener('click', () => sidebar.classList.remove('open'));
});

// ---------- copy buttons ----------
document.querySelectorAll('.copy').forEach(btn => {
  btn.addEventListener('click', () => {
    const code = btn.closest('figure').querySelector('code').innerText;
    navigator.clipboard.writeText(code).then(() => {
      btn.textContent = 'Copied!';
      setTimeout(() => btn.textContent = 'Copy', 1200);
    });
  });
});

// ---------- live demo ----------
const DEMOS = JSON.parse(document.getElementById('demo-data').textContent);
const sel = document.getElementById('demo-select');
const codeTa = document.getElementById('demo-code');
const stdinTa = document.getElementById('demo-stdin');
const outEl = document.getElementById('demo-out');
const expEl = document.getElementById('demo-expected');
const runBtn = document.getElementById('demo-run');

for (const d of DEMOS) {
  const o = document.createElement('option');
  o.value = d.id; o.textContent = d.title + ' — ' + d.desc;
  sel.appendChild(o);
}
function loadDemo(id) {
  const d = DEMOS.find(x => x.id === id) || DEMOS[0];
  codeTa.value = d.source;
  stdinTa.value = d.stdin || '';
  expEl.textContent = d.expected || '(no capture)';
}
sel.addEventListener('change', () => loadDemo(sel.value));
loadDemo(DEMOS[0].id);

async function runDemo() {
  runBtn.disabled = true;
  outEl.innerHTML = '<span class="meta">Compiling with g++ ...</span>';
  try {
    const res = await fetch('/run', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({source: codeTa.value, stdin: stdinTa.value})
    });
    const j = await res.json();
    let htmlStr = '';
    if (j.compile_stderr) htmlStr += '<span class="err">Compiler messages:\n' + esc(j.compile_stderr) + '\n</span>';
    if (j.stdout) htmlStr += esc(j.stdout);
    if (j.stderr) htmlStr += '<span class="err">' + esc(j.stderr) + '</span>';
    htmlStr += '<span class="meta">\n--- exit code: ' + j.exit_code + ' (compile ' + (j.compiled ? 'OK' : 'FAILED') + ') ---</span>';
    outEl.innerHTML = htmlStr || '<span class="meta">(no output)</span>';
  } catch (err) {
    outEl.innerHTML = '<span class="err">Request failed: ' + esc(String(err)) + '</span>';
  } finally {
    runBtn.disabled = false;
  }
}
function esc(s){ return s.replace(/[&<>]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;'}[c])); }
runBtn.addEventListener('click', runDemo);
document.addEventListener('keydown', e => {
  if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') runDemo();
});
</script>
</body>
</html>
"""

if __name__ == "__main__":
    build()
