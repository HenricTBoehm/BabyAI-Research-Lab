#define _GNU_SOURCE
#include "linux_io.h"

#include <fcntl.h>
#include <string.h>
#include <sys/stat.h>
#include <sys/timerfd.h>
#include <unistd.h>

uint64_t boot_now(void)
{
    struct timespec time;
    if (clock_gettime(CLOCK_BOOTTIME, &time) < 0)
        return 0;
    return (uint64_t)time.tv_sec * NS + (uint64_t)time.tv_nsec;
}

bool arm_absolute(int timer, uint64_t due)
{
    struct itimerspec spec = { .it_value = { due / NS, due % NS } };
    return due && timerfd_settime(timer, TFD_TIMER_ABSTIME, &spec, NULL) == 0;
}

int read_text(int base, const char *name, char *buf, size_t size)
{
    int fd = openat(base, name, O_RDONLY | O_CLOEXEC | O_NOFOLLOW | O_NONBLOCK);
    if (fd < 0)
        return -1;
    size_t used = 0;
    while (used < size - 1) {
        ssize_t got = read(fd, buf + used, size - used - 1);
        if (got < 0)
            break;
        if (got == 0) {
            buf[used] = 0;
            close(fd);
            return (int)used;
        }
        used += (size_t)got;
    }
    close(fd);
    return -1;
}

bool number(const char *text, uint64_t *value)
{
    uint64_t result = 0;
    if (*text < '0' || *text > '9')
        return false;
    do {
        unsigned digit = *text++ - '0';
        if (result > (UINT64_MAX - digit) / 10)
            return false;
        result = result * 10 + digit;
    } while (*text >= '0' && *text <= '9');
    if (*text && strcmp(text, "\n"))
        return false;
    *value = result;
    return true;
}

bool counter(int base, const char *file, const char *key, uint64_t *value)
{
    char buf[256];
    if (read_text(base, file, buf, sizeof buf) < 0)
        return false;
    if (!key)
        return number(buf, value);

    size_t len = strlen(key);
    for (char *line = buf, *next; line && *line; line = next) {
        next = strchr(line, '\n');
        if (next)
            *next++ = 0;
        if (strncmp(line, key, len) == 0 && line[len] == ' ')
            return number(line + len + 1, value);
    }
    return false;
}

bool same_dir(int primary, int base, const char *name)
{
    struct stat expected, current;
    return fstat(primary, &expected) == 0 &&
           fstatat(base, name, &current, AT_SYMLINK_NOFOLLOW) == 0 &&
           S_ISDIR(expected.st_mode) && S_ISDIR(current.st_mode) &&
           expected.st_dev == current.st_dev && expected.st_ino == current.st_ino;
}

bool kill_group(int dir)
{
    int fd = openat(dir, "cgroup.kill", O_WRONLY | O_CLOEXEC | O_NOFOLLOW | O_NONBLOCK);
    if (fd < 0)
        return false;
    bool ok = write(fd, "1", 1) == 1;
    return close(fd) == 0 && ok;
}

bool save_new(int dir, const char *name, const char *bytes, size_t size)
{
    if (size > FILE_LIMIT)
        return false;
    int fd = openat(dir, name, O_WRONLY | O_CLOEXEC | O_NOFOLLOW | O_CREAT | O_EXCL, 0600);
    if (fd < 0)
        return false;
    bool ok = true;
    while (size) {
        ssize_t written = write(fd, bytes, size);
        if (written <= 0) {
            ok = false;
            break;
        }
        bytes += written;
        size -= (size_t)written;
    }
    if (fdatasync(fd) < 0 || fsync(dir) < 0)
        ok = false;
    return close(fd) == 0 && ok;
}
