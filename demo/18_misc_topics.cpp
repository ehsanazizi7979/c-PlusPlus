// Demo 18: Modules, Header Files, and Miscellaneous Topics (Chapter 11)
// The chapter's "legacy toolbox" made observable: preprocessor macro pitfalls
// (textual substitution, double evaluation), conditional compilation,
// function-local static variables, and C-style variable-length argument lists.
#include <cstdarg>
#include <cstdio>

// --- Preprocessor macros: textual substitution pitfalls ---
#define SQUARE(x) ((x) * (x))          // parenthesized: safe
#define BAD_SQUARE(x) (x * x)          // the book's trap

int expensiveCalls { 0 };
int expensiveNumber()
{
    ++expensiveCalls;
    return 7;
}

// --- Conditional compilation ---
#define DEBUG_LEVEL 2

void compileTimeChecks()
{
#if DEBUG_LEVEL == 0
    printf("DEBUG_LEVEL 0: release build\n");
#elif DEBUG_LEVEL == 1
    printf("DEBUG_LEVEL 1: logging enabled\n");
#else
    printf("DEBUG_LEVEL %d: custom level\n", DEBUG_LEVEL);
#endif
#ifdef SQUARE
    printf("SQUARE macro is defined\n");
#endif
}

// --- static variable in a function: initialization happens once ---
void performTask()
{
    static bool initialized { false };
    if (!initialized) {
        printf("initializing\n");
        initialized = true;
    }
    printf("task performed\n");
}

// --- C-style variable-length argument lists ---
bool debug { false };

void debugOut(const char* str, ...)
{
    if (debug) {
        va_list ap;
        fflush(stdout);   // keep merged transcript in order (book writes to stderr)
        va_start(ap, str);
        vfprintf(stderr, str, ap);
        va_end(ap);
    }
}

void printInts(unsigned num, ...)
{
    va_list ap;
    va_start(ap, num);
    printf("printInts(%u):", num);
    for (unsigned i { 0 }; i < num; ++i) {
        printf(" %d", va_arg(ap, int));
    }
    va_end(ap);
    printf("\n");
}

int main()
{
    printf("SQUARE(5) = %d\n", SQUARE(5));
    printf("SQUARE(2 + 3) = %d\n", SQUARE(2 + 3));
    printf("BAD_SQUARE(2 + 3) = %d  (not 25!)\n", BAD_SQUARE(2 + 3));

    int result { SQUARE(expensiveNumber()) };
    printf("SQUARE(expensiveNumber()) = %d, calls = %d (evaluated twice)\n",
           result, expensiveCalls);

    compileTimeChecks();

    performTask();
    performTask();

    debug = true;
    debugOut("debug: value %d and text %s\n", 42, "hello");
    printInts(5, 5, 4, 3, 2, 1);
    return 0;
}
