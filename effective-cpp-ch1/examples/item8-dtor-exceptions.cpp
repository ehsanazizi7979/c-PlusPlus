// Item 8 - Prevent exceptions from leaving destructors.
#include <iostream>
#include <stdexcept>

class DBConnection {
public:
    static DBConnection create() {
        std::cout << "    [db] connection opened\n";
        return DBConnection();
    }
    void close() {
        std::cout << "    [db] closing...\n";
        if (!canClose) throw std::runtime_error("close failed");
        std::cout << "    [db] closed\n";
    }
    void failNextClose() { canClose = false; }
private:
    bool canClose = true;
};

class DBConn {
public:
    explicit DBConn(const DBConnection& c) : db(c), closed(false) {}
    void close() {              // clients get FIRST crack at the error
        db.close();
        closed = true;
    }
    void makeCloseFail() { db.failNextClose(); }
    ~DBConn() {
        if (!closed) {          // backup close for clients who didn't call it
            try {
                db.close();
            } catch (const std::exception& e) {
                std::cout << "    [dtor] exception caught and SWALLOWED: "
                          << e.what() << "\n";
                // alternatives: log + std::abort(). What is NOT an option:
                // letting the exception escape the destructor.
            }
        }
    }
private:
    DBConnection db;
    bool closed;
};

int main() {
    std::cout << "1) client calls close() and reacts to the failure:\n";
    {
        DBConn dbc(DBConnection::create());
        dbc.makeCloseFail();
        try {
            dbc.close();
        } catch (const std::exception& e) {
            std::cout << "    [client] caught: " << e.what() << " -> handled\n";
        }
    }   // dtor's backup close fails too -> caught inside the dtor

    std::cout << "2) client forgets to close; dtor backup swallows:\n";
    {
        DBConn dbc(DBConnection::create());
        dbc.makeCloseFail();
    }
    std::cout << "program still alive: no exception ever left a destructor\n";
}
