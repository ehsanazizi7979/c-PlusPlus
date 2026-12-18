// Demo 41: Chapter 34 — Developing Cross-Platform and Cross-Language Applications.
// Integer/pointer sizes, byte order detection and swapping (Ex. 34-2), a C-style
// API wrapped in RAII C++ classes (Shifting Paradigms), extern "C" linkage, and
// the userlog password-encryption script logic driven through main()-style I/O.
#include <bit>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <iostream>
#include <memory>
#include <string>
#include <string_view>
#include <utility>
#include <vector>
using namespace std;

// --------------------------------------------- architecture: sizes
void showSizes()
{
    cout << "Integer sizes (bytes):\n";
    cout << "  char=" << sizeof(char) << " short=" << sizeof(short)
         << " int=" << sizeof(int) << " long=" << sizeof(long)
         << " long long=" << sizeof(long long) << '\n';
    cout << "  int8_t=" << sizeof(int8_t) << " int16_t=" << sizeof(int16_t)
         << " int32_t=" << sizeof(int32_t) << " int64_t=" << sizeof(int64_t) << '\n';
    cout << "  int_fast8_t=" << sizeof(int_fast8_t) << " int_least8_t=" << sizeof(int_least8_t)
         << " intmax_t=" << sizeof(intmax_t) << " intptr_t=" << sizeof(intptr_t) << '\n';
    cout << "Pointer size: " << sizeof(void*) << " bytes, "
         << "uintptr_t size: " << sizeof(uintptr_t) << " bytes\n";
}

// --------------------------------------------- architecture: byte order
void showByteOrder()
{
    switch (endian::native) {
        case endian::little: cout << "Native ordering is little-endian.\n"; break;
        case endian::big:    cout << "Native ordering is big-endian.\n"; break;
    }
    unsigned short myShort { 513 };   // 0x0201
    const unsigned char* bytes { reinterpret_cast<const unsigned char*>(&myShort) };
    cout << "513 in memory as bytes: [" << static_cast<int>(bytes[0])
         << ", " << static_cast<int>(bytes[1]) << "]\n";
}

uint16_t swap16(uint16_t value)
{
    return static_cast<uint16_t>((value << 8) | (value >> 8));
}

uint32_t swap32(uint32_t value)
{
    return (value << 24) | ((value & 0x0000FF00u) << 8)
         | ((value & 0x00FF0000u) >> 8) | (value >> 24);
}

// ------------------------------------- shifting paradigms: C-style library
// Simulated C-style networking library with handles and manual memory management.
struct HostHandle { string name; };
struct ConnectionHandle { string hostName; };

extern "C" HostHandle* lookupHostByName(const char* hostName)
{
    if (strlen(hostName) == 0) { return nullptr; }
    return new HostHandle { hostName };
}

extern "C" void freeHostHandle(HostHandle* host) { delete host; }

extern "C" ConnectionHandle* connectToHost(HostHandle* host)
{
    if (!host) { return nullptr; }
    return new ConnectionHandle { host->name };
}

extern "C" void closeConnection(ConnectionHandle* connection) { delete connection; }

extern "C" char* retrieveWebPage(ConnectionHandle* connection, const char* page)
{
    if (!connection) { return nullptr; }
    string content { "<html><body>Welcome to " + connection->hostName + page + "</body></html>" };
    char* result { new char[content.size() + 1] };
    strcpy(result, content.c_str());
    return result;
}

extern "C" void freeWebPage(char* page) { delete[] page; }

// Object-oriented RAII wrappers (the chapter's HostRecord / WebHost).
class HostRecord final {
public:
    explicit HostRecord(const string& host)
        : m_hostHandle { lookupHostByName(host.c_str()), freeHostHandle }
    { }
    HostHandle* get() const noexcept { return m_hostHandle.get(); }
private:
    unique_ptr<HostHandle, decltype(&freeHostHandle)> m_hostHandle;
};

class WebHost final {
public:
    explicit WebHost(const string& host);
    string getPage(const string& page);
private:
    unique_ptr<ConnectionHandle, decltype(&closeConnection)> m_connection
        { nullptr, closeConnection };
};

WebHost::WebHost(const string& host)
{
    HostRecord hostRecord { host };
    if (hostRecord.get()) {
        m_connection = { connectToHost(hostRecord.get()), closeConnection };
    }
}

string WebHost::getPage(const string& page)
{
    string resultAsString;
    if (m_connection) {
        unique_ptr<char[], decltype(&freeWebPage)> result {
            retrieveWebPage(m_connection.get(), page.c_str()),
            freeWebPage };
        resultAsString = result.get();
    }
    return resultAsString;
}

// ------------------------------------- calling C++ from scripts: encryptString
extern "C" int encryptString(const char* input, char* output, int bufferSize)
{
    // Toy "encryption": reverse the string (deterministic, no crypto needed).
    int length { static_cast<int>(strlen(input)) };
    if (length + 1 > bufferSize) { return -1; }
    for (int i { 0 }; i < length; ++i) { output[i] = input[length - 1 - i]; }
    output[length] = '\0';
    return 0;
}

int main()
{
    showSizes();
    showByteOrder();

    cout << "Endian conversion (Exercise 34-2):\n";
    cout << "  swap16(0x0201) = 0x" << hex << swap16(0x0201) << dec << '\n';
    cout << "  swap32(0x04030201) = 0x" << hex << swap32(0x04030201u) << dec << '\n';
    cout << "  swap16(swap16(12345)) = " << swap16(swap16(12345)) << '\n';

    cout << "C-style library wrapped in RAII C++ classes:\n";
    WebHost myHost { "www.example.com" };
    cout << "  " << myHost.getPage("/index.html") << '\n';

    cout << "userlog password encryption (script calling C++):\n";
    vector<string> userlog {
        "Login: bucky-bo",
        "Password: feldspar",
        "bucky-bo> mail",
        "bucky-bo has no mail",
        "bucky-bo> exit",
    };
    for (const auto& line : userlog) {
        if (line.starts_with("Password: ")) {
            char buffer[64];
            string password { line.substr(10) };
            if (encryptString(password.c_str(), buffer, static_cast<int>(sizeof(buffer))) != 0) {
                cerr << "encryption failed\n";
                return 1;
            }
            cout << "  Password: " << buffer << '\n';
        } else {
            cout << "  " << line << '\n';
        }
    }
    return 0;
}
