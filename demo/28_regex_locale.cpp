// Demo 28 for Chapter 21 - String Localization and Regular Expressions
// Interactive regex + locale tour. g++ 12 compatible, deterministic output.

#include <algorithm>
#include <cctype>
#include <exception>
#include <iostream>
#include <locale>
#include <regex>
#include <sstream>
#include <string>
#include <vector>

using namespace std;

int main()
{
    cout << "=== Regex + Locale Tour ===\n\n";

    // --- 1. regex_match: date validation (interactive) ---
    cout << "-- 1. regex_match: validate a date --\n";
    const regex datePattern { R"(\d{4}/(?:0?[1-9]|1[0-2])/(?:0?[1-9]|[1-2][0-9]|3[0-1]))" };
    cout << "Enter a date (YYYY/M/D, 2025/6/21): " << flush;
    string input;
    getline(cin, input);
    cout << input << '\n'; // echo as a terminal would
    if (regex_match(input, datePattern)) {
        smatch m;
        regex_match(input, m, regex { R"((\d{4})/((?:0?[1-9]|1[0-2]))/((?:0?[1-9]|[1-2][0-9]|3[0-1])))" });
        cout << "  valid date; year=" << m[1].str() << " month=" << m[2].str()
             << " day=" << m[3].str() << '\n';
    } else {
        cout << "  '" << input << "' is not in YYYY/M/D format!\n";
    }
    cout << '\n';

    // --- 2. regex_search: extract comments ---
    cout << "-- 2. regex_search: extract a comment --\n";
    const string code { "int i { 1 }; // some comment here" };
    const regex commentPattern { R"(//\s*(.+)$)" };
    smatch m;
    if (regex_search(code, m, commentPattern)) {
        cout << "  code:   " << code << '\n'
             << "  prefix: " << m.prefix().str() << '\n'
             << "  comment: " << m[1].str() << '\n';
    }
    cout << '\n';

    // --- 3. regex_iterator: split into words ---
    cout << "-- 3. regex_iterator: iterate over words --\n";
    const string text { "Regular expressions are powerful!" };
    const regex wordPattern { R"([\w]+)" };
    cout << "  text: '" << text << "'\n  words:";
    for (sregex_iterator iter { begin(text), end(text), wordPattern }, end; iter != end; ++iter) {
        cout << " \"" << (*iter)[0].str() << '"';
    }
    cout << '\n';

    // --- 4. regex_token_iterator: submatch indices ---
    cout << "-- 4. regex_token_iterator: month and day groups --\n";
    const string date { "2025-6-21" };
    const regex datePattern2 { R"((\d{4})-(\d{1,2})-(\d{1,2}))" };
    sregex_token_iterator b { begin(date), end(date), datePattern2, { 2, 3 } }, e;
    cout << "  '" << date << "' -> month=" << b->str() << " day=" << (++b)->str() << '\n';

    // --- 5. regex_token_iterator: tokenize on delimiters (index -1) ---
    cout << "-- 5. tokenization on delimiters --\n";
    const string csv { "  one, two ; three ,four ; 5  " };
    const regex delim { R"(\s*[,;]\s*)" };
    sregex_token_iterator tb { begin(csv), end(csv), delim, -1 }, te;
    cout << "  '" << csv << "' -> fields:";
    for (; tb != te; ++tb) { cout << " '" << tb->str() << "'"; }
    cout << '\n';

    // --- 6. regex_replace: $1 / $2, no_copy, first_only ---
    cout << "-- 6. regex_replace --\n";
    const string str { "<body><h1>Header</h1><p>Some text</p></body>" };
    const regex re { R"(<h1>(.*)</h1><p>(.*)</p>)" };
    cout << "  $1/$2  : " << regex_replace(str, re, "H1=$1 and P=$2") << '\n'
         << "  no copy: " << regex_replace(str, re, "$1/$2", regex_constants::format_no_copy) << '\n'
         << "  first  : " << regex_replace(str, re, "X", regex_constants::format_first_only) << '\n';

    // --- 7. word-per-line via replace ---
    cout << "-- 7. word per line via regex_replace --\n";
    const regex words { R"((\w+))" };
    cout << regex_replace(text, words, "$1\n", regex_constants::format_no_copy);

    // --- 8. back reference + lookahead password check (interactive) ---
    cout << "\n-- 8. back reference and lookahead --\n";
    const regex backRef { R"((\d+)-.*-\1)" };
    for (const string& s : { string { "123-abc-123" }, string { "123-abc-1234" } }) {
        cout << "  " << (regex_match(s, backRef) ? "matches " : "no match") << " (\\d+)-.*-\\1  with '" << s << "'\n";
    }
    const regex password {
        R"((?=.*[a-z])(?=.*[A-Z])(?=.*[0-9])(?=.*[[:punct:]])(?=.{8,}).*)"
    };
    cout << "Enter a password (>=8 chars, upper+lower+digit+punct): " << flush;
    getline(cin, input);
    cout << input << '\n'; // echo as a terminal would
    cout << "  '" << input << "' is " << (regex_match(input, password) ? "a strong password!" : "too weak.") << '\n';

    // --- 9. locale: classification and conversion ---
    cout << "\n-- 9. locale: classification and conversion --\n";
    locale fr { locale::classic() };
    string frName { "classic C" };
    for (const char* name : { "fr-FR", "fr_FR", "fr_FR.UTF-8" }) {
        try {
            fr = locale { name };
            frName = name;
            break;
        } catch (const exception&) {
        }
    }
    if (frName == "classic C") {
        cout << "  French locale not installed here; classifying with classic 'C'\n";
    }
    const auto& ct { use_facet<ctype<wchar_t>>(fr) };
    cout << "  locale used: " << frName << '\n' << boolalpha
         << "  isupper(L'\\u00C9'): " << ct.is(ctype_base::upper, L'\u00C9') << '\n'
         << "  isupper(L'\\u00e9'): " << ct.is(ctype_base::upper, L'\u00e9') << '\n'
         << "  toupper(L'\\u00e9') = " << static_cast<unsigned int>(ct.toupper(L'\u00e9'))
         << " (a French locale gives 201 = \\u00C9)\n";

    // --- 10. locale: imbue a stream ---
    cout << "\n-- 10. locale: imbue --\n";
    locale us { locale::classic() };
    string usName { "classic C" };
    for (const char* name : { "en-US", "en_US", "en_US.UTF-8" }) {
        try {
            us = locale { name };
            usName = name;
            break;
        } catch (const exception&) {
        }
    }
    if (usName == "classic C") {
        cout << "  US English locale not installed here; imbuing with classic C\n";
    }
    cout << "  number 32767 with default locale:  " << 32767 << '\n';
    cout.imbue(us);
    cout << "  number 32767 with locale '" << usName << "': " << 32767 << '\n';

    return 0;
}
