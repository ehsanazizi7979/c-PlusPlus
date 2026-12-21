// Ch.12 - disk file I/O: formatted write/read, eof, file pointers (pp. 583-601)
#include <iostream>
#include <fstream>
#include <string>
using namespace std;

int main() {
    // ---- write a text file (formatted file I/O, p. 583) ----
    {
        ofstream out("score.txt");          // ios::out: creates (or TRUNCATES!) (p. 583)
        if (!out) { cout << "cannot create score.txt" << endl; return 1; }
        out << "Alice 95" << endl << "Bob 87" << endl << "Carol 91" << endl;
        out.close();                        // close flushes and disconnects (p. 591)
    }

    // ---- read it back with an eof loop (p. 588) ----
    ifstream in("score.txt");
    if (!in) { cout << "cannot open score.txt" << endl; return 1; }
    string name; int score;
    cout << "file contents:" << endl;
    while (in >> name >> score)             // extraction fails at EOF -> loop ends
        cout << "  " << name << " " << score << endl;
    cout << "eof bit now: " << in.eof() << " (set by the failed read past the end)" << endl;
    in.close();

    // ---- file pointers: seekg / tellg for random access (pp. 597-601) ----
    ifstream rnd("score.txt");
    string line;
    getline(rnd, line);                     // first record
    streampos p2 = rnd.tellg();             // tellg(): where am I? (p. 601)
    cout << "after line 1, tellg() = " << p2 << endl;
    getline(rnd, line);
    cout << "record at that position: " << line << endl;
    rnd.seekg(0, ios::end);                 // seekg(): jump to the end (p. 598)
    cout << "seekg(end), tellg() = " << rnd.tellg() << " bytes total" << endl;
    rnd.close();
    remove("score.txt");                    // tidy up
    return 0;
}
