#define _GNU_SOURCE
#include "observer.h"

#include <assert.h>
#include <fcntl.h>
#include <linux/magic.h>
#include <signal.h>
#include <string.h>
#include <sys/stat.h>
#include <sys/statfs.h>
#include <sys/timerfd.h>
#include <sys/wait.h>

static uint64_t now, armed_until, populated, write_delay;
static struct notice message;
static bool matching, saved, status_error;
static unsigned tokens, kills, closed_permit;

uint64_t boot_now(void) { return now; }
bool arm_absolute(int fd, uint64_t due)
{
    assert(fd == 30);
    armed_until = due;
    return true;
}

bool same_dir(int primary, int base, const char *name)
{
    assert(primary == 31 && base == 32 && !strcmp(name, "k3a-synthetic"));
    return matching;
}

bool counter(int dir, const char *file, const char *key, uint64_t *value)
{
    assert(dir == 31);
    if (!strcmp(file, "pids.max") && !key)
        *value = 4;
    else if (!strcmp(file, "pids.current") && !key)
        *value = 1;
    else {
        assert(!strcmp(file, "cgroup.events") && !strcmp(key, "populated"));
        *value = populated;
    }
    return true;
}

bool kill_group(int dir)
{
    assert(dir == 31 && closed_permit);
    kills++;
    return true;
}

bool save_new(int dir, const char *name, const char *bytes, size_t size)
{
    assert(dir == 34 && !strcmp(name, "closure.txt") && size < FILE_LIMIT);
    assert(strstr(bytes, "id=synthetic\n") && strstr(bytes, "manifest=manifest.txt\n"));
    if (saved)
        return false;
    saved = true;
    now += write_delay;
    return true;
}

int __wrap_timerfd_create(int clock, int flags)
{
    assert(clock == CLOCK_BOOTTIME && flags == (TFD_NONBLOCK | TFD_CLOEXEC));
    return 30;
}

int __wrap_fstatfs(int fd, struct statfs *out)
{
    assert(fd == 31);
    out->f_type = CGROUP2_SUPER_MAGIC;
    return 0;
}

int __wrap_fstat(int fd, struct stat *out)
{
    assert(fd == 31 || fd == 33 || fd == 35);
    out->st_mode = fd == 31 ? S_IFDIR : S_IFIFO;
    out->st_dev = 4;
    out->st_ino = 5;
    return 0;
}

int __wrap_fcntl(int fd, int command, ...)
{
    assert((fd == 33 || fd == 35) && command == F_SETFL);
    return 0;
}

ssize_t __wrap_write(int fd, const unsigned char *buf, size_t len)
{
    assert(fd == 33 && len == 1 && *buf == (tokens ? CASE_ACK : ARMED));
    tokens++;
    return 1;
}

ssize_t __wrap_read(int fd, void *buf, size_t len)
{
    assert(fd == 35 && len == sizeof message);
    memcpy(buf, &message, len);
    return (ssize_t)len;
}

int __wrap_close(int fd)
{
    assert(fd == 33);
    closed_permit++;
    return 0;
}

int __wrap_waitid(idtype_t type, id_t id, siginfo_t *info, int flags)
{
    assert(type == P_PIDFD && id == 36 && flags == (WEXITED | WNOHANG));
    info->si_pid = 200;
    info->si_code = status_error ? CLD_KILLED : CLD_EXITED;
    info->si_status = status_error ? SIGKILL : 0;
    return 0;
}

static void start(struct watch *w)
{
    now = NS;
    matching = true;
    closed_permit = tokens = kills = 0;
    populated = write_delay = 0;
    saved = status_error = false;
    assert(watch_begin(w, "synthetic") && armed_until == 61 * NS);
    w->parent = 32;
    w->root = 31;
    w->permit = 33;
    w->evidence = 34;
    w->receipt = 35;
    w->coordinator = 36;
    assert(watch_arm(w));
    assert(!watch_arm(w));
}

static bool tell(struct watch *w, unsigned type, unsigned number)
{
    message = (struct notice){type, number, now};
    return watch_receipt(w);
}

static void success_path(struct watch *w)
{
    assert(tell(w, CASE_BEGIN, 1));
    assert(tell(w, CASE_DONE, 1));
    assert(tell(w, CASE_BEGIN, 2));
    assert(tell(w, CASE_DONE, 2));
    assert(tell(w, CASE_BEGIN, 3));
    now = armed_until;
    assert(watch_timeout(w) && kills == 0 && armed_until == now + A3_DISPATCH);
    assert(tell(w, A3_STOP, 3) && armed_until == now + 30 * NS);
    assert(tell(w, CASE_DONE, 3));
    assert(watch_reap(w) && closed_permit == 1 && kills == 0);
}

int main(void)
{
    struct watch w;
    bool eligible;
    start(&w);
    success_path(&w);
    assert(watch_close(&w, &eligible) && eligible);
    assert(!watch_close(&w, &eligible) && !eligible);

    start(&w);
    success_path(&w);
    matching = false;
    assert(watch_close(&w, &eligible) && !eligible);

    start(&w);
    success_path(&w);
    populated = 1;
    assert(watch_close(&w, &eligible) && !eligible);

    start(&w);
    success_path(&w);
    write_delay = 30 * NS;
    assert(!watch_close(&w, &eligible) && !eligible);

    start(&w);
    assert(!tell(&w, CASE_BEGIN, 2));
    assert(tell(&w, CASE_BEGIN, 1));
    now = armed_until;
    assert(watch_timeout(&w) && kills == 1 && armed_until == now + 30 * NS);
    assert(!watch_stop(&w) && !tell(&w, CASE_BEGIN, 2));
    status_error = true;
    assert(watch_reap(&w));
    assert(watch_close(&w, &eligible) && !eligible);

    start(&w);
    assert(tell(&w, CASE_BEGIN, 1) && tell(&w, CASE_DONE, 1));
    assert(tell(&w, CASE_BEGIN, 2) && tell(&w, CASE_DONE, 2));
    assert(tell(&w, CASE_BEGIN, 3));
    now = armed_until;
    assert(watch_timeout(&w));
    now = armed_until;
    assert(!tell(&w, A3_STOP, 3));
    assert(watch_timeout(&w) && kills == 1);
}
