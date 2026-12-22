// cryptanalysis.cpp — companion program for Chapter 10 ("Artificial
// Intelligence: Cryptanalysis") of Grady Booch, Object-Oriented Analysis and
// Design with Applications, 3rd ed. (pp. 413-448).
//
// The chapter contains no listings. This program makes its arguments concrete:
//
//   1. what a single substitution cipher is, and how big its key space is  (§10.1)
//   2. the human solution the book records, replayed step by step          (§10.1)
//   3. the blackboard: which objects exist, at which level of analysis     (§10.2)
//   4. the thirteen knowledge sources, their level and chaining direction  (§10.2)
//   5. the controller choosing among hints by the priority rules           (§10.3)
//   6. the Action log that makes the system introspective                  (§10.4)
//
// Build:  g++ -std=c++17 -O2 -Wall -Wextra -o demo/cryptanalysis demo/cryptanalysis.cpp

#include <algorithm>
#include <iomanip>
#include <iostream>
#include <map>
#include <string>
#include <vector>

namespace {

constexpr int kWidth = 76;

void rule(char c = '-') { std::cout << std::string(kWidth, c) << "\n"; }

void heading(const std::string& text) {
  std::cout << "\n";
  rule('=');
  std::cout << text << "\n";
  rule('=');
}

std::string pad(const std::string& s, std::size_t n) {
  return s.size() >= n ? s : s + std::string(n - s.size(), ' ');
}

// ---------------------------------------------------------------- §10.1
// "One of the most basic kinds of cryptographic algorithms, employed since the
// time of the Romans, is called a substitution cipher."

std::string shift(const std::string& text, int by) {
  std::string out;
  for (char c : text) {
    if (c >= 'A' && c <= 'Z')
      out += static_cast<char>('A' + (c - 'A' + by + 26) % 26);
    else if (c >= 'a' && c <= 'z')
      out += static_cast<char>('a' + (c - 'a' + by + 26) % 26);
    else
      out += c;
  }
  return out;
}

void cipherAndKeyspace() {
  heading("10.1  A substitution cipher, and the size of its key space");

  const std::string plain = "CLOS is an object-oriented programming language";
  const std::string cipher = shift(plain, 1);
  std::cout << "plaintext : " << plain << "\n";
  std::cout << "ciphertext: " << cipher << "\n";
  std::cout << "and back  : " << shift(cipher, -1) << "\n\n";

  std::cout << "The book's jumbled substitution (C stands for O), with a hint:\n";
  std::cout << "  PDG TBCER CQ TCK AL S NGELCH QZBBR SBAJG\n";
  std::cout << "  hint: the letter C represents the plaintext letter O\n\n";

  // 26! as a decimal string, computed exactly.
  std::vector<int> digits{1};                 // little-endian
  for (int f = 2; f <= 26; ++f) {
    int carry = 0;
    for (int& d : digits) {
      int v = d * f + carry;
      d = v % 10;
      carry = v / 10;
    }
    while (carry) {
      digits.push_back(carry % 10);
      carry /= 10;
    }
  }
  std::cout << "26! = ";
  for (auto it = digits.rbegin(); it != digits.rend(); ++it) std::cout << *it;
  std::cout << "\n     = about 4.03 x 10^26 possible mappings, so an exhaustive search\n";
  std::cout << "       is senseless: we must assume, follow the assumption to its\n";
  std::cout << "       consequences, and backtrack when it contradicts something else.\n";
}

// ---------------------------------------------------------------- §10.1
// The nine steps the book records while solving one cryptogram, including the
// retraction at step 7. Each step is an (assumption, reason) pair - the raw
// material of the blackboard model.

struct Step {
  std::string action;    // what was assumed or retracted
  std::string reason;    // why
  std::string board;     // the blackboard after the step
};

void humanSolution() {
  heading("10.1  The recorded solution of Q AZWS DSSC KAS DXZNN DASNN");

  const std::vector<Step> steps = {
      {"W -> V", "given: the hint says W represents V", "Q AZVS DSSC KAS DXZNN DASNN"},
      {"Q -> A", "a one-letter first word is probably A or I", "A AZVS DSSC KAS DXZNN DASNN"},
      {"S -> E", "the third word needs a vowel and has a double letter", "A AZVE DEEC KAE DXZNN DAENN"},
      {"A -> H, K -> T", "a three-letter word ending in E is likely THE", "A HZVE DEEC THE DXZNN DHENN"},
      {"Z -> I", "the second word needs a vowel; only I gives a word", "A HIVE DEEC THE DXINN DHENN"},
      {"D -> S, C -> N", "the third word should be a verb: SEEN, not DEER", "A HIVE SEEN THE SXINN SHENN"},
      {"retract Q -> A, Z -> I", "hives cannot see: the second word's vowel was wrong", "I HAVE SEEN THE SXANN SHENN"},
      {"Z -> A, N -> L", "the last word's double letters form a word with LL", "I HAVE SEEN THE SXALL SHELL"},
      {"X -> M", "S?ALL in a noun phrase is an adjective: SMALL", "I HAVE SEEN THE SMALL SHELL"},
  };

  std::cout << pad("step", 6) << pad("action", 28) << "why\n";
  rule();
  for (std::size_t i = 0; i < steps.size(); ++i) {
    std::cout << pad(std::to_string(i + 1), 6) << pad(steps[i].action, 28)
              << steps[i].reason << "\n";
    std::cout << "      board: " << steps[i].board << "\n";
  }
  rule();

  // Verify the claimed solution against the mapping the steps imply.
  const std::map<char, char> cipherToPlain = {
      {'Q','I'},{'A','H'},{'Z','A'},{'W','V'},{'S','E'},
      {'D','S'},{'C','N'},{'K','T'},{'X','M'},{'N','L'}};
  const std::string cipher = "Q AZWS DSSC KAS DXZNN DASNN";
  std::string solved;
  for (char c : cipher) {
    auto it = cipherToPlain.find(c);
    solved += (c == ' ' || it == cipherToPlain.end()) ? c : it->second;
  }
  std::cout << "mapping gives: " << solved << "\n";
  std::cout << "matches the book's answer: "
            << (solved == "I HAVE SEEN THE SMALL SHELL" ? "yes" : "NO") << "\n\n";

  std::cout << "Three observations the book draws from this:\n";
  std::cout << "  1. many different sources of knowledge were applied (grammar,\n";
  std::cout << "     spelling, vowels);\n";
  std::cout << "  2. the assumptions were recorded in one central place, and the\n";
  std::cout << "     knowledge applied to them;\n";
  std::cout << "  3. the reasoning was opportunistic - sometimes general to specific\n";
  std::cout << "     (a three-letter word ending in E is THE), sometimes specific to\n";
  std::cout << "     general (?EE? is DEER, BEER or SEEN, but the word must be a verb).\n";
  std::cout << "\nThose three observations are the blackboard model: knowledge sources, a\n";
  std::cout << "shared blackboard, and opportunistic control.\n";
}

// ---------------------------------------------------------------- §10.2
// Blackboard objects, by level of analysis.

void blackboard() {
  heading("10.2  What sits on the blackboard");

  struct Obj { std::string name; std::string level; std::string responsibility; };
  const std::vector<Obj> objects = {
      {"Sentence", "sentence", "a complete cryptogram; denotes a list of words"},
      {"Word", "word", "a single word; denotes a list of letters, knows its neighbours"},
      {"CipherLetter", "letter", "a single letter of a word"},
      {"Assumption", "any", "an assumption made by a knowledge source"},
      {"Alphabet", "letter", "the plaintext and ciphertext alphabets and the mapping"},
  };

  std::cout << pad("class", 16) << pad("level", 10) << "state it keeps\n";
  rule();
  for (const auto& o : objects)
    std::cout << pad(o.name, 16) << pad(o.level, 10) << o.responsibility << "\n";
  rule();
  std::cout << "All five are things that may be placed on a blackboard, which is\n";
  std::cout << "exactly what distinguishes them from knowledge sources and\n";
  std::cout << "controllers. Hence the superclass: BlackboardObject.\n\n";

  std::cout << "BlackboardObject defines two operations, and only two:\n";
  std::cout << "  register   add the object to the blackboard\n";
  std::cout << "  resign     remove the object from the blackboard\n";
  std::cout << "\nThey live on the object, not on the blackboard, for the same reason an\n";
  std::cout << "object draws itself in a window: the class has the knowledge and the\n";
  std::cout << "responsibility to carry the operation out.\n";

  std::cout << "\nTwo behaviours are mixed in where they are needed:\n";
  std::cout << "  Dependent    references to interested knowledge sources + notify()\n";
  std::cout << "  Affirmation  make()/retract(), plus ciphertext()/plaintext() lookups\n";
  std::cout << "A CipherLetter is a BlackboardObject and a Dependent and an\n";
  std::cout << "Affirmation - three independent properties, combined.\n";

  // Occupancy of a solved board.
  const std::string cipher = "Q AZWS DSSC KAS DXZNN DASNN";
  int words = 0, letters = 0;
  for (std::size_t i = 0; i < cipher.size(); ++i) {
    if (cipher[i] != ' ') {
      ++letters;
      if (i == 0 || cipher[i-1] == ' ') ++words;
    }
  }
  rule();
  std::cout << "one board, mid-solution: 1 Sentence, " << words << " Words, "
            << letters << " CipherLetters, 1 Alphabet, plus every Assumption\n";
  std::cout << "ever made (kept, so knowledge sources can learn from rejected ones).\n";
}

// ---------------------------------------------------------------- §10.2/10.3
// The thirteen knowledge sources, the four intermediate classes, and the
// direction each one reasons in.

struct KnowledgeSource {
  std::string name;
  std::string parent;
  std::string knows;
  std::string chaining;   // forward, backward, or both
};

const std::vector<KnowledgeSource>& sources() {
  static const std::vector<KnowledgeSource> ks = {
      {"SentenceStructureKnowledgeSource", "Sentence", "grammar: noun and verb phrases", "both"},
      {"SolvedKnowledgeSource", "Sentence", "whether the cryptogram is solved, or stuck", "backward"},
      {"WordStructureKnowledgeSource", "Word", "vowel positions, the shape of each part of speech", "both"},
      {"SmallWordKnowledgeSource", "Word", "one-, two-, three- and four-letter words", "both"},
      {"PatternMatchingKnowledgeSource", "Word", "words matching a pattern such as ?E~{A E I O U}", "backward"},
      {"CommonPrefixKnowledgeSource", "String", "beginnings such as re, anti, un", "forward"},
      {"CommonSuffixKnowledgeSource", "String", "endings such as ly, ing, es, ed", "both"},
      {"DoubleLetterKnowledgeSource", "String", "doubles such as tt, ll, ss", "both"},
      {"LegalStringKnowledgeSource", "String", "legal and illegal strings: qu, not zg", "forward"},
      {"DirectSubstitutionKnowledgeSource", "Letter", "hints given in the problem statement", "forward"},
      {"VowelKnowledgeSource", "Letter", "which letters are vowels", "both"},
      {"ConsonantKnowledgeSource", "Letter", "which letters are consonants", "both"},
      {"LetterFrequencyKnowledgeSource", "Letter", "the probability of each letter appearing", "backward"},
  };
  return ks;
}

void knowledgeSources() {
  heading("10.2  Thirteen knowledge sources, four shapes");

  const auto& ks = sources();
  int sentence = 0, word = 0, string = 0, letter = 0;
  for (const auto& k : ks) {
    if (k.parent == "Sentence") ++sentence;
    else if (k.parent == "Word") ++word;
    else if (k.parent == "String") ++string;
    else ++letter;
  }

  std::cout << pad("knowledge source", 38) << pad("level", 10) << "chaining\n";
  rule();
  for (const auto& k : ks)
    std::cout << pad(k.name, 38) << pad(k.parent, 10) << k.chaining << "\n";
  rule();
  std::cout << "Sentence " << sentence << "   Word " << word << "   String " << string
            << "   Letter " << letter << "   (13 total)\n\n";

  std::cout << "Each is a candidate class: it has state (its knowledge), class-specific\n";
  std::cout << "behavior (a suffix source reacts to a suspected ending), and identity\n";
  std::cout << "(it exists independently of every other source).\n\n";

  std::cout << "Forward-chaining  specific assertions -> a general assertion\n";
  std::cout << "                  a phoneme stream becomes a word\n";
  std::cout << "Backward-chaining a hypothesis is formed, then verified from assertions\n";
  std::cout << "                  sentence structure wants a verb, then filters words\n";
  std::cout << "Control is opportunistic precisely because either direction may win.\n";
}

// ---------------------------------------------------------------- §10.3
// The controller selects among the hints knowledge sources post on it.

struct Hint {
  std::string source;
  std::string kind;     // assertion or assumption
  int priority;         // from the book's rules
  std::string text;
};

void controller() {
  heading("10.3  The controller chooses whose hint to process");

  std::vector<Hint> hints = {
      {"DirectSubstitutionKnowledgeSource", "assertion", 1, "W is V"},
      {"PatternMatchingKnowledgeSource", "assumption", 2, "S?ALL is SMALL"},
      {"SentenceStructureKnowledgeSource", "assumption", 3, "the third word should be a verb"},
      {"SmallWordKnowledgeSource", "assumption", 4, "Q is A or I"},
  };

  std::cout << "Rules, from the chapter:\n";
  std::cout << "  1. an Assertion outranks an Assumption\n";
  std::cout << "  2. the SolvedKnowledgeSource provides the most useful hints\n";
  std::cout << "  3. PatternMatching outranks SentenceStructure\n\n";

  auto byPriority = [](const Hint& a, const Hint& b) { return a.priority < b.priority; };
  auto show = [](const std::vector<Hint>& hs) {
    std::cout << pad("order", 7) << pad("source", 38) << pad("kind", 12) << "hint\n";
    rule();
    int n = 1;
    for (const auto& h : hs)
      std::cout << pad(std::to_string(n++), 7) << pad(h.source, 38) << pad(h.kind, 12)
                << h.text << "\n";
    rule();
  };

  std::cout << "Mid-solution, four sources are holding up a hand:\n\n";
  std::sort(hints.begin(), hints.end(), byPriority);
  show(hints);

  Hint endgame{"SolvedKnowledgeSource", "assertion", 0, "the sentence is solved"};
  hints.push_back(endgame);
  std::sort(hints.begin(), hints.end(), byPriority);
  std::cout << "\nAt the end, SolvedKnowledgeSource posts its hint - and rule 2 puts it\n";
  std::cout << "straight at the head of the queue:\n\n";
  show(hints);
  std::cout << "\nThe controller never polls: a source raises its hand by calling addHint(),\n";
  std::cout << "and the controller calls on the most promising hand. The rules are a\n";
  std::cout << "policy rather than a property of any source, because policy is the part\n";
  std::cout << "most likely to be tuned once the system meets real cryptograms.\n";

  // The five states the controller can be in, and the transitions between them.
  std::cout << "\nstates: Initializing -> Selecting -> Evaluating -> Solved\n";
  std::cout << "                                  \\-> Stuck\n";
  std::cout << "within Selecting:  Creating Strategy -> Processing Hint -> Selecting KS\n";
  std::cout << "within Evaluating: Updating Blackboard -> Connecting (objects added)\n";
  std::cout << "                                       -> Backtracking (assumption retracted)\n";
}

// ---------------------------------------------------------------- §10.4
// Introspection: an Action records who did what, when, and why.

struct Action {
  int when;
  std::string who;
  std::string what;
  std::string why;
};

void introspection() {
  heading("10.4  Making the system introspective");

  const std::vector<Action> log = {
      {1, "Controller", "activate DirectSubstitutionKnowledgeSource", "highest priority hint: an assertion"},
      {2, "DirectSubstitutionKS", "assume W is V", "the problem statement says so"},
      {3, "Controller", "activate SmallWordKnowledgeSource", "a one-letter word is an easy target"},
      {4, "SmallWordKS", "assume Q is A", "one-letter words are A or I"},
      {5, "DoubleLetterKS", "assume S is E", "the third word needs a vowel"},
      {6, "Controller", "activate SentenceStructureKS", "the verb hint now outranks the rest"},
      {7, "SentenceStructureKS", "retract Z is I", "hives cannot see: a contradiction"},
      {8, "PatternMatchingKS", "assert X is M", "S?ALL admits only SMALL"},
      {9, "SolvedKS", "assert solved", "every word has an assertion"},
  };

  std::cout << pad("when", 6) << pad("who", 24) << pad("what", 46) << "why\n";
  rule();
  for (const auto& a : log)
    std::cout << pad("t" + std::to_string(a.when), 6) << pad(a.who, 24)
              << pad(a.what, 46) << a.why << "\n";
  rule();
  std::cout << "Five kinds of operation record an Action: stating an assumption,\n";
  std::cout << "retracting one, activating a knowledge source, evaluating rules, and\n";
  std::cout << "registering a hint. They live in two places only - the controller's\n";
  std::cout << "state machine and the assumption mechanism - so the change is tedious\n";
  std::cout << "but architecturally free: \"the most important discovery is that adding\n";
  std::cout << "this new behavior requires no significant architectural change.\"\n\n";

  std::cout << "Now the three new requirements of the chapter's last page:\n";
  struct Change { std::string what; std::string cost; };
  const std::vector<Change> changes = {
      {"decipher a language other than English", "rewrite the rules in each knowledge source; the Alphabet class does not care which characters it maps"},
      {"support transposition ciphers too", "add knowledge sources; reuse InferenceEngine and the assumption mechanism"},
      {"learn from experience", "have the controller ask for a hint when stuck, and record it with the Action log"},
  };
  for (const auto& c : changes) {
    std::cout << "  - " << c.what << "\n";
    std::cout << "    " << c.cost << "\n";
  }
  std::cout << "\nNone of the three alters an existing key abstraction. That is the same\n";
  std::cout << "test Chapter 8 and Chapter 9 applied: the change stops at a boundary\n";
  std::cout << "somebody chose in advance.\n";
}

}  // namespace

int main() {
  std::cout << "Chapter 10 — Artificial intelligence: companion program\n";
  std::cout << "Booch, Object-Oriented Analysis and Design with Applications, 3rd ed., pp. 413-448\n";

  cipherAndKeyspace();
  humanSolution();
  blackboard();
  knowledgeSources();
  controller();
  introspection();

  std::cout << "\n";
  rule('=');
  std::cout << "Three elements of the blackboard framework: the blackboard, the\n";
  std::cout << "knowledge sources, and a controller that mediates among them.\n";
  std::cout << "\"We are able to reuse a proven architectural pattern as the foundation\n";
  std::cout << "of our design\" - reuse in the large.\n";
  rule('=');
  return 0;
}
