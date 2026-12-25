#include "contract.h"

#include <assert.h>
#include <errno.h>
#include <setjmp.h>
#include <stddef.h>
#include <sys/types.h>

int k3a_worker_fixture(int argc, char **argv);

static unsigned forks, waits, reads, packets;
static int first_fork, extra_fork, extra_errno, gate_fd, child_wait, quit_code;
static unsigned char token;
static struct packet trace[4];
static jmp_buf quit;

pid_t __wrap_fork(void)
{
    if (forks++ == 0)
        return first_fork;
    assert(forks == 2);
    errno = extra_errno;
    return extra_fork;
}

ssize_t __wrap_write(int fd, const struct packet *p, size_t size)
{
    assert(fd == 1 && size == sizeof *p && packets < 4);
    trace[packets++] = *p;
    return (ssize_t)size;
}

ssize_t __wrap_read(int fd, unsigned char *buf, size_t size)
{
    assert(fd == gate_fd && size == 1 && reads++ == 0);
    *buf = token;
    return 1;
}

pid_t __wrap_waitpid(pid_t pid, int *status, int flags)
{
    assert(pid == first_fork && flags == 0 && waits++ == 0);
    *status = child_wait;
    return pid;
}

int __wrap_close(int fd)
{
    assert(fd == (first_fork ? 2 : 0));
    return 0;
}

pid_t __wrap_getpid(void) { return 100; }

_Noreturn void __wrap__exit(int status)
{
    quit_code = status;
    longjmp(quit, 1);
}

static int play(char *number, bool child)
{
    forks = waits = reads = packets = 0;
    first_fork = child ? 0 : 200;
    gate_fd = child ? 2 : 0;
    token = RELEASE;
    char *args[] = {"test", number, NULL};
    if (!setjmp(quit))
        return k3a_worker_fixture(2, args);
    return quit_code;
}

int main(void)
{
    assert(play("1", false) == 0 && forks == 1 && waits == 1 && reads == 1);
    assert(packets == 2 && trace[0].type == START_MAIN && trace[1].type == CHILD_WAIT);
    assert(play("1", true) == 0 && forks == 1 && waits == 0 && trace[0].type == START_CHILD);
    extra_fork = -1;
    extra_errno = EAGAIN;
    assert(play("2", false) == 0 && forks == 2 && waits == 1 && packets == 3);
    assert(trace[1].type == FORK_RESULT && trace[1].value == EAGAIN);
    extra_fork = 201;
    assert(play("2", false) == 75 && forks == 2 && waits == 0 && trace[1].value == 0);
    assert(play("3", false) == 0 && forks == 1 && waits == 0 && packets == 1);
    assert(play("3", true) == 73 && forks == 1 && waits == 0 && packets == 1);
    assert(play("03", false) == 64 && forks == 0);
}
