// Item 23 - Prefer non-member non-friend functions to member functions.
#include <iostream>

namespace WebBrowserStuff {
class WebBrowser {
public:
    void clearCache()    { std::cout << "    cache cleared\n"; }
    void clearHistory()  { std::cout << "    history cleared\n"; }
    void removeCookies() { std::cout << "    cookies removed\n"; }
    // deliberately NO clearEverything member: every member increases
    // the number of functions that can touch private parts
};
void clearBrowser(WebBrowser& wb) {        // non-member, non-friend
    wb.clearCache();
    wb.clearHistory();
    wb.removeCookies();
}
}  // namespace WebBrowserStuff

// clients extend the same namespace without touching the class:
namespace WebBrowserStuff {
void clearBookmarks(WebBrowser& wb) {
    (void)wb;
    std::cout << "    bookmarks cleared (added by a client!)\n";
}
}

int main() {
    WebBrowserStuff::WebBrowser wb;
    std::cout << "convenience functionality as non-member non-friend:\n";
    WebBrowserStuff::clearBrowser(wb);
    WebBrowserStuff::clearBookmarks(wb);
    std::cout << "payoff: +0 functions with private access, headers splittable\n"
                 "by feature (like <vector> vs <algorithm>), namespace extensible.\n";
}
