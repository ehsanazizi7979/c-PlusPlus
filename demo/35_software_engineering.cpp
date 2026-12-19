// Demo 35: Maximizing Software Engineering Methods (Chapter 28)
// This chapter contains no code listings; it is about process. This demo makes the
// chapter's two most concrete mechanisms runnable and deterministic:
//   1) a miniature in-memory version control system exercising exactly the terms
//      from the book's "Version Control" section (repository, working copy, commit,
//      revision, tag, branch, conflict/resolve, revert);
//   2) a scripted Scrum sprint (planning, board, burn-down chart, review, retrospective)
//      following the book's Scrum process description.
// g++ -std=c++20 -O0 -Wall -Wextra
#include <algorithm>
#include <iostream>
#include <map>
#include <string>
#include <vector>
using namespace std;

// =====================================================================
// Part 1: miniature version control (the chapter's terminology, made real)
// =====================================================================
struct Commit {
    int id;
    string message;
    map<string, string> snapshot;  // file name -> contents
    string tag;                    // label or tag (optional)
};

class Repository {
public:
    // Check out: create a working copy from the repository.
    void checkOut()
    {
        m_workingCopy = m_history[headIndex()].snapshot;
        cout << "check out: working copy created from revision " << m_history[headIndex()].id << ".\n";
    }

    // Commit / check in: push local changes to the repository as a new revision.
    void commit(const string& message)
    {
        int id { static_cast<int>(m_history.size()) + 1 };
        m_history.push_back(Commit { id, message, m_workingCopy, "" });
        m_headId = id;
        m_branches[m_currentBranch] = id;
        cout << "commit: revision " << id << " \"" << message << "\" on branch "
             << m_currentBranch << ".\n";
    }

    // Label or tag: attach a human-readable label to a revision.
    void tag(int revision, const string& label)
    {
        m_history[revision - 1].tag = label;
        cout << "tag: revision " << revision << " labeled \"" << label << "\".\n";
    }

    // Branch: develop multiple versions side by side.
    void branch(const string& name)
    {
        m_branches[name] = m_history[headIndex()].id;
        cout << "branch: \"" << name << "\" created at revision " << m_history[headIndex()].id << ".\n";
    }

    void switchBranch(const string& name)
    {
        m_currentBranch = name;
        m_headId = m_branches[name];
        m_workingCopy = m_history[headIndex()].snapshot;
        cout << "switch: now on branch \"" << name << "\" at revision " << m_headId << ".\n";
    }

    // Merge (update/sync + conflict and resolve): bring another branch into the
    // current one. Files changed to different contents on both sides conflict;
    // the caller supplies the resolution for each conflicting file.
    void merge(const string& fromBranch, const map<string, string>& resolutions)
    {
        const Commit& theirs { m_history[m_branches[fromBranch] - 1] };
        vector<string> conflicts, merged;
        for (const auto& [file, content] : theirs.snapshot) {
            auto it = m_workingCopy.find(file);
            if (it == m_workingCopy.end()) {
                m_workingCopy[file] = content;
                merged.push_back(file);
            } else if (it->second != content) {
                auto res = resolutions.find(file);
                if (res != resolutions.end()) {
                    m_workingCopy[file] = res->second;
                    conflicts.push_back(file);
                }
            }
        }
        cout << "merge: branch \"" << fromBranch << "\" into \"" << m_currentBranch << "\"";
        if (!merged.empty()) {
            cout << "; auto-merged";
            for (const auto& f : merged) { cout << " " << f; }
        }
        cout << ".\n";
        if (!conflicts.empty()) {
            cout << "conflict: ";
            for (size_t i { 0 }; i < conflicts.size(); ++i) {
                cout << conflicts[i] << (i + 1 < conflicts.size() ? ", " : "");
            }
            cout << " changed differently on both branches.\n";
            cout << "resolve: conflicts resolved manually (kept the merged version).\n";
        }
    }

    // Revert: roll the working copy back to a labeled revision.
    void revertToTag(const string& label)
    {
        for (const auto& c : m_history) {
            if (c.tag == label) {
                m_workingCopy = c.snapshot;
                cout << "revert: working copy rolled back to tagged revision " << c.id
                     << " (\"" << label << "\").\n";
                return;
            }
        }
        cout << "revert: tag not found.\n";
    }

    void edit(const string& file, const string& content) { m_workingCopy[file] = content; }

    const string& working(const string& file) const { return m_workingCopy.at(file); }

    // Repository: history of all commits with metadata.
    void log() const
    {
        cout << "log (repository history):\n";
        for (const auto& c : m_history) {
            cout << "  revision " << c.id << ": \"" << c.message << "\"";
            if (!c.tag.empty()) { cout << "  [tag: " << c.tag << "]"; }
            cout << "\n";
        }
    }

private:
    size_t headIndex() const { return static_cast<size_t>(m_headId) - 1; }
    vector<Commit> m_history;
    map<string, string> m_workingCopy;
    map<string, int> m_branches;
    string m_currentBranch { "trunk" };
    int m_headId { 0 };
};

void demoVersionControl()
{
    cout << "=== Part 1: version control terminology, made runnable ===\n\n";
    Repository repo;
    repo.edit("main.cpp", "int main() { /* v0 */ }");
    repo.edit("util.h", "// util v0");
    repo.commit("Initial import");              // revision 1
    repo.edit("main.cpp", "int main() { /* v1: feature X */ }");
    repo.commit("Add feature X");               // revision 2
    repo.tag(2, "v1.0");                        // label or tag
    repo.checkOut();

    repo.branch("release-1.0");                 // branch for a released version
    repo.switchBranch("release-1.0");
    repo.edit("main.cpp", "int main() { /* v1: feature X, hotfix */ }");
    repo.commit("Hotfix on release branch");    // revision 3

    repo.switchBranch("trunk");
    repo.edit("main.cpp", "int main() { /* v2: feature Y */ }");
    repo.commit("Add feature Y on trunk");      // revision 4

    // Merge back: both branches changed main.cpp since the fork -> conflict.
    repo.merge("release-1.0", { { "main.cpp", "int main() { /* v2: feature Y + hotfix */ }" } });
    repo.commit("Merge release-1.0 into trunk"); // revision 5

    repo.revertToTag("v1.0");
    cout << "working copy of main.cpp after revert: " << repo.working("main.cpp") << "\n\n";
    repo.log();
}

// =====================================================================
// Part 2: a scripted Scrum sprint (the chapter's process, made runnable)
// =====================================================================
struct UserStory {
    string name;
    int estimateHours;
};

void demoScrum()
{
    cout << "\n=== Part 2: a Scrum sprint simulation ===\n\n";

    // Product backlog: prioritized user stories (the product owner keeps/removes stories).
    vector<UserStory> productBacklog {
        { "Search dialog", 24 }, { "Export to CSV", 16 }, { "Login screen", 20 },
        { "Dark mode", 12 },     { "Plugin API", 40 },     { "Offline cache", 30 },
    };
    const int sprintCapacityHours { 40 };  // the team commits to what fits

    cout << "product backlog (prioritized user stories):\n";
    for (const auto& s : productBacklog) {
        cout << "  - " << s.name << " (" << s.estimateHours << "h)\n";
    }
    cout << "\nsprint length: 2 weeks (10 working days), capacity " << sprintCapacityHours
         << "h per sprint.\n";
    cout << "daily standup (three questions for every team member):\n";
    cout << "  1. What did you do yesterday to help the team reach the sprint goal?\n";
    cout << "  2. What will you do today to help the team reach the sprint goal?\n";
    cout << "  3. Do you see any obstacles that hamper you or the team?\n\n";

    size_t next { 0 };
    for (int sprint { 1 }; sprint <= 3 && next < productBacklog.size(); ++sprint) {
        // Sprint planning: put stories on the sprint backlog until capacity is reached.
        vector<UserStory> sprintBacklog;
        int remaining { sprintCapacityHours };
        while (next < productBacklog.size() && productBacklog[next].estimateHours <= remaining) {
            sprintBacklog.push_back(productBacklog[next]);
            remaining -= productBacklog[next].estimateHours;
            ++next;
        }
        cout << "--- Sprint " << sprint << " planning ---\n";
        cout << "sprint backlog:\n";
        int total { 0 };
        for (const auto& s : sprintBacklog) {
            cout << "  [To Do] " << s.name << " (" << s.estimateHours << "h)\n";
            total += s.estimateHours;
        }
        cout << "sprint goal: deliver " << sprintBacklog.size()
             << " stories (" << total << "h planned of " << sprintCapacityHours << "h).\n\n";

        // Burn-down chart: days of the sprint (x) vs remaining development hours (y).
        cout << "burn-down chart (remaining hours per day):\n";
        const int days { 10 };
        const int perDay { (total + days - 1) / days };
        for (int day { 1 }; day <= days; ++day) {
            int left { max(0, total - perDay * day) };
            cout << "  day " << (day < 10 ? " " : "") << day << " |";
            for (int bar { 0 }; bar < left / 2; ++bar) { cout << '#'; }
            cout << ' ' << left << "h left\n";
        }

        // Sprint review: demo the results to stakeholders; retrospective: improve.
        cout << "\nsprint review: demo of";
        for (const auto& s : sprintBacklog) { cout << " [" << s.name << "]"; }
        cout << " shipped to stakeholders.\n";
        cout << "sprint retrospective: what went well / what could be improved / "
                "start, continue, or stop doing (continuous improvement).\n";
    }

    cout << "\nAll stories shipped; deciding early on the final release date "
            "prevents feature creep.\n";
}

// =====================================================================
// Part 3: quick reference of the chapter's models and methodologies
// =====================================================================
void quickReference()
{
    cout << "\n=== Part 3: quick reference ===\n\n";
    cout << "Life cycle models:\n";
    cout << "  Waterfall:    Planning > Design > Implementation > Unit Testing > "
            "Subsystem Testing > Integration Testing > Evaluation\n";
    cout << "  Sashimi:      same stages, but successive stages overlap\n";
    cout << "  Spiral-like:  Discovery > Evaluation > Analysis > Development (iterate)\n";
    cout << "  Agile:        flexible process (Agile Manifesto, 2001)\n";
    cout << "Methodologies:\n";
    cout << "  Scrum:        sprints (2-4 weeks), product owner / Scrum master / team, "
            "daily Scrum, review, retrospective\n";
    cout << "  UP:           Inception > Elaboration > Construction > Transition\n";
    cout << "  RUP:          UP as a software product with tools (Rational/IBM)\n";
    cout << "  XP:           12 principles in 4 categories (pair programming, TDD, "
            "continuous integration, collective ownership, ...)\n";
    cout << "  Triage:       must-have / should-have / nice-to-have lists for "
            "death-march projects\n";
    cout << "Version control kinds: local, client/server, distributed.\n";
}

int main()
{
    demoVersionControl();
    demoScrum();
    quickReference();
    cout << "\nDemo finished.\n";
    return 0;
}
