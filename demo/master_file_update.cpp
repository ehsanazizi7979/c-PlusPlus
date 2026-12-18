// ---------------------------------------------------------------------------
//  Companion program for Chapter 1 ("Complexity") of
//  Grady Booch, "Object-Oriented Analysis and Design with Applications".
//
//  The book uses one small problem twice:
//    Figure 1-3  the SAME task decomposed ALGORITHMICALLY  (structure chart)
//    Figure 1-4  the SAME task decomposed by OBJECTS        (Master File,
//                File of Updates, Update to Card, Master Record, Checksum)
//
//  This file implements both decompositions over identical input so you can
//  compare them. Chapter 1 contains no code listings of its own; this is
//  companion code written to make the chapter's argument executable.
//
//  Build:  g++ -std=c++17 -O2 -o master_file_update master_file_update.cpp
//  Run  :  ./master_file_update
// ---------------------------------------------------------------------------
#include <cctype>
#include <cstdlib>
#include <iomanip>
#include <iostream>
#include <map>
#include <sstream>
#include <string>
#include <vector>

// ---------------------------------------------------------------------------
//  Shared input. A card looks like   ACCT-102,400,<checksum>
//  The checksum is a simple rolling hash mod 97 over "ACCT-102,400".
// ---------------------------------------------------------------------------
static const std::vector<std::string> CARDS = {
    "ACCT-102,400,?",
    "ACCT-205,-75,?",
    "ACCT-311,1200,?",   // deliberately corrupted card (bad checksum)
    "ACCT-102,50,?",
    "ACCT-488,999,?",
};

static const std::map<std::string, long> OPENING_BALANCES = {
    {"ACCT-102", 1000}, {"ACCT-205", 2500}, {"ACCT-311", 300}, {"ACCT-777", 42},
};

static int checksumOf(const std::string& text) {
  int sum = 0;
  for (unsigned char c : text) sum = (sum * 31 + c) % 97;
  return sum;
}

static std::string cardFor(const std::string& body) {
  return body + "," + std::to_string(checksumOf(body));
}

static std::vector<std::string> wellFormedCards() {
  std::vector<std::string> cards;
  for (const auto& raw : CARDS) {
    const auto comma = raw.rfind(',');
    const std::string body = raw.substr(0, comma);
    if (raw == "ACCT-311,1200,?") {          // corrupt on purpose
      cards.push_back(body + "," + std::to_string(checksumOf(body) + 7));
    } else {
      cards.push_back(cardFor(body));
    }
  }
  return cards;
}

static std::string splitField(const std::string& s, std::size_t i) {
  std::size_t start = 0;
  for (std::size_t n = 0; n < i; ++n) {
    start = s.find(',', start);
    if (start == std::string::npos) return "";
    ++start;
  }
  const std::size_t stop = s.find(',', start);
  return s.substr(start, stop == std::string::npos ? std::string::npos : stop - start);
}

// ===========================================================================
//  A. THE ALGORITHMIC DECOMPOSITION  (Figure 1-3)
//     Each box in the structure chart becomes a procedure; every procedure
//     needs a pointer to the whole shared state, and every failure has to be
//     reported back up the call chain.
// ===========================================================================
namespace algorithmic {

struct SharedState {                       // "the master area" - everything
  std::map<std::string, long> master;
  std::vector<std::string> unmatched, output;
  int validCards = 0, rejectedCards = 0;
};

enum class Status { Ok = 0, BadChecksum = 1, NoMaster = 2 };

static Status validateChecksum(const std::string& card) {
  const std::string body = card.substr(0, card.rfind(','));
  const std::string tail = card.substr(card.rfind(',') + 1);
  const int expected = std::atoi(tail.c_str());
  return expected == checksumOf(body) ? Status::Ok : Status::BadChecksum;
}

static Status getUpdateCard(SharedState& st) { (void)st; return Status::Ok; }

static Status edit(const std::string& card, SharedState& st) {
  (void)st;
  return splitField(card, 0).empty() ? Status::NoMaster : Status::Ok;
}

static Status getSequencedCard(const std::string& card, SharedState& st) {
  (void)st;
  return validateChecksum(card);           // Get update card -> Seq check -> ...
}

static Status addChecksum(std::string& card) {   // "Add checksum"
  if (card.find('?') != std::string::npos) card = cardFor(card.substr(0, card.rfind(',')));
  return Status::Ok;
}

static Status putMasterRecord(SharedState& st, const std::string& key, long delta) {
  auto it = st.master.find(key);
  if (it == st.master.end()) {
    st.unmatched.push_back(key);
    return Status::NoMaster;
  }
  it->second += delta;
  st.output.push_back("  " + key + " -> " + std::to_string(it->second));
  return Status::Ok;
}

static Status matchAndUpdate(SharedState& st, const std::string& card) {
  const std::string key = splitField(card, 0);
  const long delta = std::atol(splitField(card, 1).c_str());
  Status s = putMasterRecord(st, key, delta);
  if (s != Status::Ok) st.unmatched.push_back(key);
  return s;
}

static void updateFile(SharedState& st, const std::vector<std::string>& cards) {
  std::cout << "[algorithmic] Update file (top of the structure chart)\n";
  for (std::string card : cards) {
    Status s = getUpdateCard(st);
    if (s != Status::Ok) { std::cout << "  !! abandoned whole run\n"; return; }
    s = getSequencedCard(card, st);
    if (s != Status::Ok) {                     // error must travel 3 levels up
      std::cout << "  !! bad checksum on " << splitField(card, 0)
                << ": status 1 propagates up the call chain "
                   "(Get sequenced card -> Edit -> Update file)\n"
                << "  !! Update file ABORTS: the remaining cards are never read\n";
      ++st.rejectedCards;
      return;                                  // <- everything after is lost
    }
    s = edit(card, st);
    if (s != Status::Ok) continue;
    addChecksum(card);
    matchAndUpdate(st, card);
    ++st.validCards;
  }
  std::cout << "  applied " << st.validCards << " card(s)\n";
}

}  // namespace algorithmic

// ===========================================================================
//  B. THE OBJECT-ORIENTED DECOMPOSITION  (Figure 1-4)
//     Checksum, Master Record, Update to Card, File of Updates, Master File.
//     Each object owns its state and its behavior, so a defective card is a
//     local problem: the object says "I am not valid" and the file moves on.
// ===========================================================================
namespace oo {

class Checksum {
 public:
  explicit Checksum(int value = 0) : value_(value) {}
  static Checksum of(const std::string& text) { return Checksum(checksumOf(text)); }
  int value() const { return value_; }
  bool validates(const std::string& text) const { return value_ == checksumOf(text); }
 private:
  int value_;
};

class MasterRecord {
 public:
  MasterRecord(std::string key, long balance) : key_(std::move(key)), balance_(balance) {}
  const std::string& key() const { return key_; }
  long balance() const { return balance_; }
  void apply(long delta) { balance_ += delta; }          // Add / Update
  std::string reformat() const {                          // Reformat
    return key_ + " -> " + std::to_string(balance_);
  }
 private:
  std::string key_;
  long balance_;
};

class UpdateToCard {
 public:
  enum class State { Formatted, NotValid };
  explicit UpdateToCard(const std::string& raw) : raw_(raw) {
    key_ = splitField(raw, 0);
    delta_ = std::atol(splitField(raw, 1).c_str());
    const std::string body = raw.substr(0, raw.rfind(','));
    checksum_ = Checksum(std::atoi(raw.substr(raw.rfind(',') + 1).c_str()));
    state_ = (Checksum::of(body).value() == checksum_.value()) ? State::Formatted
                                                               : State::NotValid;
  }
  bool isValid() const { return state_ == State::Formatted; }
  const std::string& key() const { return key_; }
  long delta() const { return delta_; }
  const std::string& raw() const { return raw_; }
 private:
  std::string raw_, key_;
  long delta_ = 0;
  Checksum checksum_;
  State state_ = State::NotValid;
};

class FileOfUpdates {
 public:
  void add(const std::string& card) { cards_.push_back(card); }
  // "Get Formatted Update": the file hands out Update to Card objects.
  std::vector<UpdateToCard> getFormattedUpdate() const {
    std::vector<UpdateToCard> formatted;
    for (const auto& raw : cards_) formatted.emplace_back(raw);
    return formatted;
  }
  std::size_t size() const { return cards_.size(); }
 private:
  std::vector<std::string> cards_;
};

class MasterFile {
 public:
  void put(const MasterRecord& record) {  // Create / Put
    records_.insert_or_assign(record.key(), record);
  }
  // The whole update is one message to one object.
  void updateFrom(const FileOfUpdates& file) {
    for (const auto& card : file.getFormattedUpdate()) {
      if (!card.isValid()) {
        std::cout << "  " << card.key() << " rejected by its own Update to Card "
                     "(Is Valid = false); other cards unaffected\n";
        ++rejected_;
        continue;
      }
      if (!match(card)) ++unmatched_;
    }
  }
  bool match(const UpdateToCard& card) {
    auto it = records_.find(card.key());
    if (it == records_.end()) {
      std::cout << "  " << card.key() << " unmatched -> written to new master area\n";
      return false;
    }
    it->second.apply(card.delta());
    std::cout << "  " << it->second.reformat() << "\n";
    ++applied_;
    return true;
  }
  void report() const {
    std::cout << "  applied " << applied_ << ", rejected " << rejected_
              << ", unmatched " << unmatched_ << "\n";
  }
  const std::map<std::string, MasterRecord>& records() const { return records_; }
 private:
  std::map<std::string, MasterRecord> records_;
  int applied_ = 0, rejected_ = 0, unmatched_ = 0;
};

}  // namespace oo

int main() {
  const std::vector<std::string> cards = wellFormedCards();

  std::cout << "Cards in the file of updates:\n";
  for (const auto& c : cards) std::cout << "  " << c << "\n";

  std::cout << "\n=== Fig 1-3 style: algorithmic decomposition ===\n";
  algorithmic::SharedState state;
  state.master = OPENING_BALANCES;
  algorithmic::updateFile(state, cards);
  std::cout << "  master file after the run (" << state.master.size() << " records):\n";
  for (const auto& kv : state.master)
    std::cout << "    " << kv.first << " = " << kv.second << "\n";
  std::cout << "  state is left half-updated: the two cards before the bad one landed,\n"
               "  the three cards after it were silently lost.\n";

  std::cout << "\n=== Fig 1-4 style: object-oriented decomposition ===\n";
  oo::FileOfUpdates file;
  for (const auto& c : cards) file.add(c);
  oo::MasterFile master;
  for (const auto& kv : OPENING_BALANCES) master.put(oo::MasterRecord(kv.first, kv.second));
  std::cout << "  Master File << Update(fileOfUpdates)\n";
  master.updateFrom(file);
  master.report();
  std::cout << "  master file after the run (" << master.records().size() << " records):\n";
  for (const auto& kv : master.records())
    std::cout << "    " << kv.second.reformat() << "\n";

  std::cout << "\nNotice: identical input, identical intent. The algorithmic run stops at\n"
               "the first defective card and loses the three good cards behind it;\n"
               "the object-oriented run isolates the defect inside one object and\n"
               "continues. That difference is what Chapter 1 is about.\n";
  return 0;
}
