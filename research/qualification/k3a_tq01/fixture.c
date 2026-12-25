/* Inert source: build and execution are outside the preparation authorization.
 * The launcher supplies only /dev/null (0..2), parent/child gates (3, 5)
 * and the shared status pipe (4).
 */
#define _GNU_SOURCE
#include <errno.h>
#include <stdbool.h>
#include <string.h>
#include <sys/mman.h>
#include <sys/resource.h>
#include <sys/types.h>
#include <sys/wait.h>
#include <unistd.h>

enum { GATE = 3, REPORT = 4, CHILD_GATE = 5 };
#define MIB ((size_t)1024 * 1024)

static void report(char value)
{
    if (write(REPORT, &value, 1) != 1)
        _exit(70);
}

static void take(int gate, char expected)
{
    char value;
    if (read(gate, &value, 1) != 1 || value != expected)
        _exit(71);
}

static void reap(pid_t child)
{
    int status;
    if (waitpid(child, &status, 0) != child ||
        !WIFEXITED(status) || WEXITSTATUS(status) != 0)
        _exit(72);
}

static void check_address_space(void)
{
    struct rlimit limit;
    if (getrlimit(RLIMIT_AS, &limit) != 0 ||
        limit.rlim_cur != 128 * MIB || limit.rlim_max != 128 * MIB)
        _exit(73);

    void *small = mmap(NULL, MIB, PROT_NONE,
                      MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
    if (small == MAP_FAILED || munmap(small, MIB) != 0)
        _exit(74);
    void *large = mmap(NULL, 128 * MIB, PROT_NONE,
                      MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
    if (large != MAP_FAILED || errno != ENOMEM)
        _exit(75);
    report('M');
}

int main(int argc, char **argv)
{
    if (argc != 2)
        return 64;
    bool limit = strcmp(argv[1], "limit") == 0;
    bool tail = strcmp(argv[1], "tail") == 0;
    if (!limit && !tail && strcmp(argv[1], "plain") != 0)
        return 64;

    report('R');
    take(GATE, 'G');
    if (!limit && !tail) {
        report('X');
        return 0;
    }

    if (limit)
        check_address_space();
    pid_t child = fork();
    if (child < 0)
        return 76;
    if (child == 0) {
        if (close(GATE) != 0)
            _exit(79);
        report('C');
        take(CHILD_GATE, 'C');
        _exit(0);
    }
    if (close(CHILD_GATE) != 0)
        _exit(79);

    if (tail) {
        report('T');
        return 0;
    }

    /* Send P only after binding the first child and both effective ceilings. */
    take(GATE, 'P');
    pid_t excess = fork();
    if (excess == 0)
        _exit(77);
    if (excess > 0) {
        int status;
        (void)waitpid(excess, &status, 0);
        return 77;
    }
    if (errno != EAGAIN)
        return 78;
    report('L');
    reap(child);
    report('X');
    return 0;
}
