// Ch.12 - objects that read and write themselves; << and >> overloads (pp. 604-618)
#include <iostream>
#include <fstream>
#include <string>
using namespace std;

class Player {
    string name;
    int score;
public:
    Player(string n = "", int s = 0) : name(n), score(s) {}

    // self-writing object (p. 604): the object serializes ITSELF to any stream
    void write(ostream& os) const { os << name << ' ' << score << '\n'; }
    // self-reading object (p. 604): and parses itself back from any stream
    void read(istream& is) { is >> name >> score; }
    void show() const { cout << name << " scored " << score << endl; }

    // overloads (p. 616): ONE pair of operators, cout AND files (p. 618)
    friend ostream& operator<<(ostream& os, const Player& p) {
        return os << "[" << p.name << ":" << p.score << "]";
    }
    friend istream& operator>>(istream& is, Player& p) {
        string token;
        is >> token;                        // reads "[Nadia:100]"
        if (token.size() > 2 && token[0] == '[' && token.back() == ']') {
            token = token.substr(1, token.size() - 2);
            size_t colon = token.find(':');
            p.name = token.substr(0, colon);
            p.score = stoi(token.substr(colon + 1));
        }
        return is;
    }
};

int main() {
    Player a("Nadia", 100), b("Otto", 88);

    cout << "to cout via operator<<: " << a << " " << b << endl;

    {   // write BOTH objects to a file - same operators, different stream (p. 618)
        ofstream out("players.txt");
        a.write(out);  b.write(out);        // self-writing form
        out << a << ' ' << b << endl;       // operator form
        out.close();
    }
    {   // read them back
        ifstream in("players.txt");
        Player c, d;
        c.read(in);  d.read(in);            // self-reading form
        cout << "self-read back: "; c.show(); d.show();
        Player e, f;
        in >> e >> f;                       // operator form (parses [name:score])
        cout << "operator>> read: " << e << " " << f << endl;
        in.close();
    }
    remove("players.txt");
    return 0;
}
