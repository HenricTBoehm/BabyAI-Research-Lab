#include "contract.h"

#include <errno.h>
#include <stdlib.h>
#include <sys/wait.h>
#include <unistd.h>

/* 0: main gate; 1: binary status stream; 2: child gate. */
static void report(uint32_t type, int32_t value)
{
    struct packet message = {type, value};
    if (write(1, &message, sizeof message) != sizeof message)
        _exit(70);
}

static void gate(int fd)
{
    unsigned char token;
    if (read(fd, &token, 1) != 1 || token != RELEASE)
        _exit(71);
}

int main(int argc, char **argv)
{
    if (argc != 2 || argv[1][0] < '1' || argv[1][0] > '3' || argv[1][1])
        return 64;

    char number = argv[1][0];
    pid_t child = fork();
    if (child < 0)
        return 72;
    if (child == 0) {
        close(0);
        report(START_CHILD, getpid());
        gate(2);
        _exit(number == '3' ? 73 : 0);
    }

    close(2);
    report(START_MAIN, getpid());
    gate(0);
    if (number == '3')
        return 0;
    if (number == '2') {
        pid_t extra = fork(); /* Exactly one attempt while the child is gated. */
        int result = errno;
        if (extra == 0)
            _exit(74);
        report(FORK_RESULT, extra < 0 ? result : 0);
        if (extra >= 0 || result != EAGAIN)
            return 75;
    }

    int status;
    if (waitpid(child, &status, 0) != child)
        return 76;
    report(CHILD_WAIT, status);
    return status == 0 ? 0 : 77;
}
