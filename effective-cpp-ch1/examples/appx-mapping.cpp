// Appendix B - Item mappings between the second and third editions.
// The appendix maps INFORMATION, not text: two Items can share only a
// conclusion (2nd ed. 18 -> 3rd ed. 23) yet still be the same guidance.
// Original re-implementation of the lookup tables as data.
#include <iostream>
#include <map>
#include <string>
#include <vector>

// 2nd ed. Item -> 3rd ed. Item(s); empty means "no counterpart".
const std::map<int, std::string> secondToThird = {
    {1,"2"},   {2,"-"},   {3,"-"},   {4,"-"},   {5,"16"},  {6,"13"},  {7,"49"},
    {8,"51"},  {9,"52"},  {10,"50"}, {11,"14"}, {12,"4"},  {13,"4"},  {14,"7"},
    {15,"10"}, {16,"12"}, {17,"11"}, {18,"23"}, {19,"24"}, {20,"22"}, {21,"3"},
    {22,"20"}, {23,"21"}, {24,"-"},  {25,"-"},  {26,"-"},  {27,"6"},  {28,"-"},
    {29,"28"}, {30,"28"}, {31,"21"}, {32,"26"}, {33,"30"}, {34,"31"}, {35,"32"},
    {36,"34"}, {37,"36"}, {38,"37"}, {39,"27"}, {40,"38"}, {41,"41"}, {42,"39,44"},
    {43,"40"}, {44,"-"},  {45,"5"},  {46,"18"}, {47,"4"},  {48,"53"}, {49,"54"},
    {50,"-"},
};

// A few 3rd ed. titles so the destination means something here:
const std::map<int, std::string> thirdTitles = {
    {2,"prefer consts to #defines"},      {3,"prefer const to #defines (cont.)"},
    {4,"make sure objects are initialized"}, {5,"know what functions C++ writes"},
    {6,"explicitly disallow unwanted functions"}, {7,"virtual dtors in polymorphic bases"},
    {13,"objects to manage resources"},  {16,"same form in new and delete"},
    {18,"interfaces easy to use correctly"}, {23,"non-member non-friend functions"},
    {27,"minimize casting"},             {49,"new-handler"},
    {51,"adhere to new/delete conventions"}, {52,"placement delete pairing"},
    {53,"compiler warnings"},            {54,"standard library + TR1"},
};

int main() {
    int dropped = 0, merged = 0, moved = 0;
    for (const auto& [k, v] : secondToThird) {
        if (v == "-")            ++dropped;
        else if (v.find(',') != std::string::npos) ++merged;
        else                     ++moved;
    }
    std::cout << "50 second-edition Items: " << moved << " moved to one third-edition Item, "
              << merged << " split across several, " << dropped << " dropped.\n";

    for (int q : {39, 18, 42, 50}) {
        const std::string& dest = secondToThird.at(q);
        std::cout << "2nd ed. Item " << q << " -> ";
        if (dest == "-") std::cout << "no third-edition counterpart\n";
        else {
            std::cout << "3rd ed. Item(s) " << dest;
            size_t pos = 0;
            while (pos != std::string::npos) {          // annotate each target
                size_t comma = dest.find(',', pos);
                int n = std::stoi(dest.substr(pos, comma - pos));
                auto t = thirdTitles.find(n);
                if (t != thirdTitles.end()) std::cout << "  [" << n << ": " << t->second << "]";
                pos = (comma == std::string::npos) ? comma : comma + 1;
            }
            std::cout << "\n";
        }
    }
    std::cout << "the tables map information, not text: 2nd ed. 18 and 3rd ed. 23\n"
                 "share a conclusion reached by different reasoning.\n";
}
