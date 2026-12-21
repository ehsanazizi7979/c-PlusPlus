// s22_strings.cpp — C-strings vs the Standard C++ string class (Lafore Ch.7)
#include <iostream>
#include <cstring>                 // C string functions: strlen, strcpy, strcat
#include <string>                  // the Standard C++ string class
using namespace std;

int main() {
  char s1[20] = "cat";            // C-string: characters + terminating '\0'
  char s2[20] = "fish";
  cout << "s1 = " << s1 << ", length = " << strlen(s1) << "\n";

  strcat(s1, s2);                 // append — YOU must keep s1 big enough
  cout << "s1 + s2 = " << s1 << "\n";

  char d[20];                     // the HARD way: copy character by character
  int j;
  for (j = 0; s1[j] != '\0'; j++) // stop at the null character
    d[j] = s1[j];
  d[j] = '\0';                    // ...and don't forget to write your own
  cout << "manual copy = " << d << "\n";

  string t = "cat";               // the EASY way: an object that manages itself
  t += "fish";                    // operator overloading — Chapter 8's preview
  cout << "string: " << t << ", length = " << t.length() << "\n";
  return 0;
}
