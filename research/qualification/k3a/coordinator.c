#define _GNU_SOURCE
#include "linux_io.h"

#include <errno.h>
#include <fcntl.h>
#include <grp.h>
#include <inttypes.h>
#include <linux/magic.h>
#include <linux/sched.h>
#include <poll.h>
#include <signal.h>
#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/prctl.h>
#include <sys/resource.h>
#include <sys/stat.h>
#include <sys/statfs.h>
#include <sys/syscall.h>
#include <sys/timerfd.h>
#include <sys/wait.h>
#include <unistd.h>

enum { ROOT = 3, EVIDENCE, WORKER, AUTHORITY, RECEIPT };

struct run {
    const char *id, *path, *coordinator_sha, *worker_sha;
    uint64_t t0;
    uid_t uid;
    gid_t gid;
    int timer;
    bool started, stop;
};

struct identity {
    pid_t pid;
    int fd;
    uint64_t start;
};

struct sample {
    struct protocol protocol;
    struct identity main, child;
    unsigned char stream[STREAM_LIMIT];
    size_t read, parsed;
    char log[16384];
    size_t used;
    int leaf, status[2], gates[2][2];
    uint64_t began, due, cleanup, pids_before;
    bool eof, main_reaped, child_exited, child_reaped, killed, residual, a2_verified;
    bool overflow, log_overflow, empty;
};

static void record(struct sample *s, const char *format, ...)
{
    size_t available = sizeof s->log - s->used;
    va_list args;
    va_start(args, format);
    int n = vsnprintf(s->log + s->used, available, format, args);
    va_end(args);
    if (n < 0 || (size_t)n >= available) {
        s->log_overflow = true;
        return;
    }
    s->used += (size_t)n;
}

static bool exact(int base, const char *file, const char *expected)
{
    char buf[128];
    return read_text(base, file, buf, sizeof buf) >= 0 && !strcmp(buf, expected);
}

static bool equals(int base, const char *file, const char *key, uint64_t expected)
{
    uint64_t seen;
    return counter(base, file, key, &seen) && seen == expected;
}

static bool limit(pid_t pid, int resource, rlim_t wanted)
{
    struct rlimit limits;
    return prlimit(pid, resource, NULL, &limits) == 0 &&
           limits.rlim_cur == wanted && limits.rlim_max == wanted;
}

static bool member(pid_t pid, const char *root, const char *leaf)
{
    char path[64], expected[640], buf[640];
    snprintf(path, sizeof path, "/proc/%d/cgroup", pid);
    snprintf(expected, sizeof expected, "0::%s/%s\n", root, leaf);
    return read_text(AT_FDCWD, path, buf, sizeof buf) >= 0 && !strcmp(buf, expected);
}

static bool pidfd_ready(int fd)
{
    struct pollfd p = {fd, POLLIN, 0};
    return poll(&p, 1, 0) == 1 && (p.revents & POLLIN);
}

static bool authority_live(void)
{
    struct pollfd p = {AUTHORITY, POLLIN, 0};
    return poll(&p, 1, 0) == 0;
}

static bool wait_token(const struct run *r, uint64_t due, unsigned char token)
{
    unsigned char received;
    struct pollfd fds[] = {{AUTHORITY, POLLIN, 0}, {r->timer, POLLIN, 0}};
    if (!arm_absolute(r->timer, due) || poll(fds, 2, -1) <= 0 ||
        fds[0].revents != POLLIN || fds[1].revents)
        return false;
    uint64_t now = boot_now();
    return interval_ok(1, now, due) && read(AUTHORITY, &received, 1) == 1 &&
           received == token && authority_live();
}

static bool notify(uint64_t type, unsigned number, uint64_t now)
{
    struct notice message = {type, number, now};
    return now && write(RECEIPT, &message, sizeof message) == sizeof message;
}

static bool pgone(pid_t pid)
{
    char path[64];
    struct stat status;
    snprintf(path, sizeof path, "/proc/%d", pid);
    return stat(path, &status) < 0 && errno == ENOENT;
}

static bool start_time(pid_t pid, uint64_t *start)
{
    char path[64], statline[4096];
    snprintf(path, sizeof path, "/proc/%d/stat", pid);
    if (read_text(AT_FDCWD, path, statline, sizeof statline) < 0)
        return false;
    char *fields = strrchr(statline, ')');
    if (!fields || fields[1] != ' ')
        return false;
    char *rest, *field = strtok_r(fields + 2, " ", &rest);
    for (unsigned n = 3; field && n < 22; n++)
        field = strtok_r(NULL, " ", &rest);
    return field && number(field, start) && *start;
}

static bool proc_identity(const struct run *r, struct identity *id, pid_t parent)
{
    uint64_t start;
    if (!start_time(id->pid, &start) || (id->start && id->start != start))
        return false;
    char path[64], status[8192], *rest;
    snprintf(path, sizeof path, "/proc/%d/status", id->pid);
    if (read_text(AT_FDCWD, path, status, sizeof status) < 0)
        return false;
    unsigned ppid = 0, threads = 0, nnp = 0, seen = 0, tracer = 0;
    unsigned uid[4], gid[4], groups = 0;
    unsigned long long caps;
    for (char *line = strtok_r(status, "\n", &rest); line; line = strtok_r(NULL, "\n", &rest)) {
        if (sscanf(line, "PPid: %u", &ppid) == 1)
            seen |= 1;
        else if (sscanf(line, "Threads: %u", &threads) == 1)
            seen |= 2;
        else if (sscanf(line, "NoNewPrivs: %u", &nnp) == 1)
            seen |= 4;
        else if (sscanf(line, "Uid: %u %u %u %u", uid, uid + 1, uid + 2, uid + 3) == 4)
            seen |= 8;
        else if (sscanf(line, "Gid: %u %u %u %u", gid, gid + 1, gid + 2, gid + 3) == 4)
            seen |= 16;
        else if (sscanf(line, "TracerPid: %u", &tracer) == 1)
            seen |= 32;
        else if (sscanf(line, "CapEff: %llx", &caps) == 1 && caps == 0)
            seen |= 64;
        else if (sscanf(line, "CapPrm: %llx", &caps) == 1 && caps == 0)
            seen |= 128;
        else if (sscanf(line, "CapAmb: %llx", &caps) == 1 && caps == 0)
            seen |= 256;
        else if (!strncmp(line, "Groups:", 7) && sscanf(line + 7, "%u", &groups) != 1)
            seen |= 512;
    }
    if (seen != 1023 || ppid != (unsigned)parent || threads != 1 || nnp != 1 || tracer)
        return false;
    for (unsigned i = 0; i < 4; i++)
        if (uid[i] != r->uid || gid[i] != r->gid)
            return false;
    if (!limit(id->pid, RLIMIT_AS, AS_LIMIT) || !limit(id->pid, RLIMIT_CORE, 0) ||
        pidfd_ready(id->fd))
        return false;
    id->start = start;
    return true;
}

static bool gate(int fd)
{
    unsigned char token = RELEASE;
    return write(fd, &token, 1) == 1;
}

static bool release_before(int fd, uint64_t due)
{
    return interval_ok(1, boot_now(), due) && authority_live() && gate(fd);
}

static void exec_worker(const struct run *r, const struct sample *s)
{
    /* Copy above all fixed targets before replacing 0..3. */
    int fds[] = {s->gates[0][0], s->status[1], s->gates[1][0], WORKER};
    for (unsigned i = 0; i < 4; i++) {
        fds[i] = fcntl(fds[i], F_DUPFD_CLOEXEC, 10);
        if (fds[i] < 0)
            _exit(80);
    }
    if (dup3(fds[0], 0, 0) < 0 || dup3(fds[1], 1, 0) < 0 ||
        dup3(fds[2], 2, 0) < 0 || dup3(fds[3], 3, O_CLOEXEC) < 0 ||
        close_range(4, ~0U, 0) < 0 || setgroups(0, NULL) < 0 ||
        setresgid(r->gid, r->gid, r->gid) < 0 ||
        setresuid(r->uid, r->uid, r->uid) < 0 ||
        prctl(PR_SET_NO_NEW_PRIVS, 1, 0, 0, 0) < 0)
        _exit(81);
    char argument[] = {(char)('0' + s->protocol.number), 0};
    char *const argv[] = {"k3a-worker", argument, NULL};
    char *const env[] = {NULL};
    execveat(3, "", argv, env, AT_EMPTY_PATH);
    _exit(82);
}

static bool spawn(struct run *r, struct sample *s)
{
    if (pipe2(s->status, O_CLOEXEC) < 0 ||
        pipe2(s->gates[0], O_CLOEXEC | O_NONBLOCK) < 0 ||
        pipe2(s->gates[1], O_CLOEXEC | O_NONBLOCK) < 0)
        return false;
    /* Only the status reader is nonblocking; worker gates block on reads. */
    if (fcntl(s->status[0], F_SETFL, O_NONBLOCK) < 0 ||
        fcntl(s->gates[0][0], F_SETFL, 0) < 0 ||
        fcntl(s->gates[1][0], F_SETFL, 0) < 0)
        return false;
    struct clone_args args = {
        .flags = CLONE_INTO_CGROUP | CLONE_PIDFD, .exit_signal = SIGCHLD,
        .pidfd = (uintptr_t)&s->main.fd, .cgroup = (uint64_t)s->leaf
    };
    uint64_t now = boot_now();
    if (!now || now >= s->due || r->stop || !authority_live())
        return false;
    pid_t pid = syscall(SYS_clone3, &args, sizeof args);
    if (pid == 0)
        exec_worker(r, s);
    if (pid < 0)
        return false;
    r->started = true;
    s->main.pid = pid;
    close(s->status[1]);
    close(s->gates[0][0]);
    close(s->gates[1][0]);
    s->status[1] = s->gates[0][0] = s->gates[1][0] = -1;
    record(s, "clone pid=%d at=%" PRIu64 "\n", pid, boot_now());
    return true;
}

static bool drain(struct sample *s)
{
    while (!s->eof && !s->overflow) {
        unsigned char excess;
        size_t left = sizeof s->stream - s->read;
        ssize_t n = read(s->status[0], left ? s->stream + s->read : &excess, left ? left : 1);
        if (n < 0)
            return errno == EAGAIN;
        if (n == 0) {
            s->eof = true;
            record(s, "EOF at=%" PRIu64 " bytes=%zu\n", boot_now(), s->read);
            return true;
        }
        if (!left) {
            s->overflow = true;
            record(s, "stream_overflow at=%" PRIu64 "\n", boot_now());
            return false;
        }
        s->read += (size_t)n;
    }
    return !s->overflow;
}

static bool in_leaf(const struct run *r, struct sample *s, const char *leaf)
{
    return member(s->main.pid, r->path, leaf) && member(s->child.pid, r->path, leaf) &&
           equals(s->leaf, "pids.current", NULL, 2) &&
           equals(ROOT, "pids.current", NULL, 3) &&
           equals(s->leaf, "pids.max", NULL, 2);
}

static bool packets(const struct run *r, struct sample *s, const char *leaf)
{
    while (s->read - s->parsed >= sizeof(struct packet)) {
        struct packet message;
        memcpy(&message, s->stream + s->parsed, sizeof message);
        s->parsed += sizeof message;
        record(s, "packet type=%u value=%d at=%" PRIu64 "\n",
               message.type, message.value, boot_now());
        if (!packet_ok(&s->protocol, message))
            return false;
        if (message.type == FORK_RESULT) {
            uint64_t after, tasks;
            if (!counter(s->leaf, "pids.events", "max", &after) ||
                !counter(s->leaf, "pids.current", NULL, &tasks))
                return false;
            record(s, "A2 pids.events.max=%" PRIu64 " pids.current=%" PRIu64 "\n", after, tasks);
            if (!task_limit_ok(s->pids_before, after, tasks) || !in_leaf(r, s, leaf))
                return false;
            s->a2_verified = true;
            if (!release_before(s->gates[1][1], s->due))
                return false;
            s->protocol.child_released = true;
        }
    }
    if (s->eof && s->parsed != s->read)
        return false;
    if (s->protocol.released || !s->protocol.main_pid || !s->protocol.child_pid)
        return true;

    s->child.pid = s->protocol.child_pid;
    s->child.fd = syscall(SYS_pidfd_open, s->child.pid, 0);
    if (s->protocol.main_pid != s->main.pid || s->child.fd < 0 ||
        !in_leaf(r, s, leaf) || !proc_identity(r, &s->main, getpid()) ||
        !proc_identity(r, &s->child, s->main.pid))
        return false;
    record(s, "bound main=%d/%" PRIu64 " child=%d/%" PRIu64
           " pidfds=bound uid=%u gid=%u NNP=1 caps=0 AS=%d core=0 pids=2/3 at=%" PRIu64 "\n",
           s->main.pid, s->main.start, s->child.pid, s->child.start,
           r->uid, r->gid, AS_LIMIT, boot_now());
    if (!release_before(s->gates[0][1], s->due))
        return false;
    s->protocol.released = true;
    if (s->protocol.number == 1) {
        if (!release_before(s->gates[1][1], s->due))
            return false;
        s->protocol.child_released = true;
    }
    return true;
}

static bool reap(struct sample *s, struct identity *id, bool *reaped, int code, int value)
{
    siginfo_t info = {0};
    if (waitid(P_PIDFD, id->fd, &info, WEXITED | WNOHANG) < 0 || info.si_pid != id->pid)
        return false;
    *reaped = true;
    record(s, "reap pid=%d code=%d status=%d at=%" PRIu64 "\n",
           info.si_pid, info.si_code, info.si_status, boot_now());
    return info.si_code == code && info.si_status == value && pgone(id->pid);
}

static bool observe(struct run *r, struct sample *s, const char *leaf)
{
    if (!s->main_reaped && pidfd_ready(s->main.fd) &&
        !reap(s, &s->main, &s->main_reaped, CLD_EXITED, 0))
        return false;
    if (!s->child_exited && pidfd_ready(s->child.fd)) {
        s->child_exited = true;
        record(s, "child pidfd exited at=%" PRIu64 "\n", boot_now());
        if (s->protocol.number == 3 &&
            (!s->killed || !reap(s, &s->child, &s->child_reaped, CLD_KILLED, SIGKILL)))
            return false;
    }
    if (s->protocol.number != 3) {
        s->child_reaped = s->protocol.wait_seen && s->child_exited && pgone(s->child.pid);
        return true;
    }
    if (s->main_reaped && !s->residual) {
        if (!s->protocol.released || s->eof || !member(s->child.pid, r->path, leaf) ||
            !proc_identity(r, &s->child, getpid()) ||
            !equals(s->leaf, "pids.current", NULL, 1) ||
            !equals(s->leaf, "cgroup.events", "populated", 1) || boot_now() >= s->due)
            return false;
        s->residual = true;
        record(s, "A3 adopted by subreaper=%d populated=1 pids.current=1 at=%" PRIu64 "\n",
               getpid(), boot_now());
    }
    return true;
}

static bool wait_events(const struct run *r, const struct sample *s)
{
    struct pollfd fds[] = {{r->timer, POLLIN, 0}, {AUTHORITY, POLLIN, 0},
        {s->eof ? -1 : s->status[0], POLLIN, 0},
        {s->main_reaped ? -1 : s->main.fd, POLLIN, 0},
        {s->child_exited ? -1 : s->child.fd, POLLIN, 0}};
    /* Periodic read-back covers reaping and cgroup state without busy-waiting. */
    return poll(fds, sizeof fds / sizeof *fds, 10) >= 0;
}

static bool run_case(struct run *r, struct sample *s, const char *leaf)
{
    struct stat identity;
    if (!same_dir(s->leaf, ROOT, leaf) || fstat(s->leaf, &identity) < 0 ||
        !equals(s->leaf, "cgroup.events", "populated", 0) ||
        !equals(s->leaf, "pids.current", NULL, 0) || !equals(s->leaf, "pids.max", NULL, 2) ||
        !counter(s->leaf, "pids.events", "max", &s->pids_before))
        return false;
    record(s, "id=%s case=%s dev=%ju ino=%ju start=%" PRIu64 " due=%" PRIu64
           " pids.events.max=%" PRIu64 "\n", r->id, leaf, (uintmax_t)identity.st_dev,
           (uintmax_t)identity.st_ino, s->began, s->due, s->pids_before);
    if (!arm_absolute(r->timer, s->due) || !spawn(r, s))
        return false;
    while (true) {
        uint64_t now = boot_now();
        if (!now || !authority_live() || !same_dir(s->leaf, ROOT, leaf))
            return false;
        if (!s->killed && now >= s->due) {
            if (s->protocol.number != 3 || !s->residual || s->eof ||
                !interval_ok(3, now, s->due) || pidfd_ready(s->child.fd) ||
                !equals(s->leaf, "cgroup.events", "populated", 1) ||
                !equals(s->leaf, "pids.current", NULL, 1) || now >= r->t0 + 60 * NS)
                return false;
            r->stop = true; /* A3 is last; latch before issuing the only expected kill. */
            s->cleanup = stop_due(r->t0, now);
            if (!arm_absolute(r->timer, s->cleanup) || !kill_group(s->leaf))
                return false;
            s->killed = true;
            uint64_t returned = boot_now();
            record(s, "A3 cgroup.kill start=%" PRIu64 " returned=%" PRIu64
                   " cleanup_due=%" PRIu64 "\n", now, returned, s->cleanup);
            if (!interval_ok(1, returned, s->due + A3_DISPATCH) || !notify(A3_STOP, 3, now))
                return false;
        }
        if ((s->killed && now >= s->cleanup) || !drain(s) || !packets(r, s, leaf) ||
            !observe(r, s, leaf) || s->log_overflow)
            return false;
        if (s->eof && (!s->protocol.released || (s->protocol.number == 3 && !s->killed)))
            return false;

        bool expected = s->protocol.number == 3 ? s->killed :
            s->protocol.wait_seen && (s->protocol.number == 1 || s->a2_verified);
        if (s->eof && s->main_reaped && s->child_reaped)
            s->empty = equals(s->leaf, "cgroup.events", "populated", 0);
        if (closure_ok(s->protocol.number, s->eof, s->empty, s->main_reaped,
                       s->child_exited, s->child_reaped, expected)) {
            now = boot_now();
            if (!(s->killed ? interval_ok(1, now, s->cleanup) : interval_ok(1, now, s->due)))
                return false;
            record(s, "leaf populated=0 reaping=confirmed at=%" PRIu64 "\n", now);
            return !s->log_overflow;
        }
        if (!wait_events(r, s))
            return false;
    }
}

static bool save_case(const struct run *r, struct sample *s, const char *leaf, bool ok)
{
    record(s, "result=%s raw_status_hex=", ok ? "EXPECTED" : r->started ? "FAIL/HOLD" : "BLOCKED");
    for (size_t i = 0; i < s->read; i++)
        record(s, "%02x", (unsigned)s->stream[i]);
    record(s, "\n");
    char name[16];
    snprintf(name, sizeof name, "%s.txt", leaf);
    bool saved = save_new(EVIDENCE, name, s->log, s->used);
    return saved && !s->log_overflow;
}

static bool no_children(int dir)
{
    return equals(dir, "cgroup.stat", "nr_descendants", 0) &&
           exact(dir, "cgroup.type", "domain\n");
}

static bool preflight(const struct run *r, const int leaves[3])
{
    struct statfs fs;
    struct stat evidence, exe;
    char full[640], ancestors[640];
    snprintf(full, sizeof full, "/sys/fs/cgroup%s", r->path);
    if (fstatfs(ROOT, &fs) < 0 || (unsigned long)fs.f_type != CGROUP2_SUPER_MAGIC ||
        !same_dir(ROOT, AT_FDCWD, full) || !limit(0, RLIMIT_AS, AS_LIMIT) ||
        !limit(0, RLIMIT_CORE, 0) || !limit(0, RLIMIT_FSIZE, FILE_LIMIT) ||
        fstat(EVIDENCE, &evidence) < 0 || !S_ISDIR(evidence.st_mode) ||
        (evidence.st_mode & 077) || evidence.st_uid != geteuid() ||
        fstat(WORKER, &exe) < 0 || !S_ISREG(exe.st_mode) || exe.st_uid != 0 ||
        (exe.st_mode & 07222) || !member(getpid(), r->path, "control") ||
        !equals(ROOT, "pids.max", NULL, 4) || !equals(ROOT, "pids.current", NULL, 1) ||
        !equals(ROOT, "cgroup.stat", "nr_descendants", 4) ||
        !exact(ROOT, "cgroup.type", "domain\n"))
        return false;
    snprintf(ancestors, sizeof ancestors, "%s", full);
    for (char *slash = strrchr(ancestors, '/'); slash && slash > ancestors + 14;
         slash = strrchr(ancestors, '/')) {
        *slash = 0;
        int dir = open(ancestors, O_RDONLY | O_DIRECTORY | O_CLOEXEC | O_NOFOLLOW);
        bool ok = dir >= 0 && exact(dir, "pids.max", "max\n");
        if (dir >= 0)
            close(dir);
        if (!ok)
            return false;
    }
    int control = openat(ROOT, "control", O_RDONLY | O_DIRECTORY | O_CLOEXEC | O_NOFOLLOW);
    bool ok = control >= 0 && no_children(control) &&
              equals(control, "pids.max", NULL, 1) && equals(control, "pids.current", NULL, 1);
    if (control >= 0)
        close(control);
    for (unsigned i = 0; ok && i < 3; i++)
        ok = leaves[i] >= 0 && no_children(leaves[i]) &&
             equals(leaves[i], "pids.max", NULL, 2) &&
             equals(leaves[i], "pids.current", NULL, 0) &&
             equals(leaves[i], "cgroup.events", "populated", 0);
    return ok;
}

static bool safe_string(const char *text, size_t max, bool path)
{
    return *text && strlen(text) <= max &&
           strspn(text, path ?
                   "/abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_.-" :
                   "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-") == strlen(text);
}

static bool digest(const char *text)
{
    return strlen(text) == 64 && strspn(text, "0123456789abcdef") == 64;
}

static bool inputs(struct run *r, int argc, char **argv)
{
    uint64_t uid, gid, now = boot_now();
    if (argc != 9 || strcmp(argv[1], "armed-k3a-v011") ||
        !safe_string(argv[2], 64, false) || !number(argv[3], &r->t0) ||
        !r->t0 || !now || r->t0 > now || r->t0 > UINT64_MAX - 90 * NS ||
        now >= r->t0 + 60 * NS ||
        !number(argv[4], &uid) || !uid || uid >= UINT32_MAX || uid == geteuid() ||
        !number(argv[5], &gid) || !gid || gid >= UINT32_MAX || gid == getegid() ||
        !safe_string(argv[6], 100, true) || argv[6][0] != '/' ||
        argv[6][strlen(argv[6]) - 1] == '/' || strstr(argv[6], "..") ||
        strstr(argv[6], "/.") || strstr(argv[6], "//") ||
        !digest(argv[7]) || !digest(argv[8]))
        return false;
    char name[70];
    snprintf(name, sizeof name, "k3a-%s", argv[2]);
    if (strcmp(strrchr(argv[6], '/') + 1, name))
        return false;
    r->id = argv[2];
    r->uid = uid;
    r->gid = gid;
    r->path = argv[6];
    r->coordinator_sha = argv[7];
    r->worker_sha = argv[8];
    return true;
}

static bool manifest(const struct run *r)
{
    struct stat root;
    uint64_t start;
    char boot_id[64], buf[2048];
    if (read_text(AT_FDCWD, "/proc/sys/kernel/random/boot_id", boot_id, sizeof boot_id) != 37 ||
        boot_id[36] != '\n' || fstat(ROOT, &root) < 0 || !start_time(getpid(), &start))
        return false;
    boot_id[36] = 0;
    int len = snprintf(buf, sizeof buf,
        "id=%s\nplan=%s\nboot=%s\nroot=%s dev=%ju ino=%ju\n"
        "coordinator=%s\nworker=%s\npid=%d start_ticks=%" PRIu64 "\nworker_uid=%u\nworker_gid=%u\n"
        "t0=%" PRIu64 "\nwork_due=%" PRIu64 "\ntotal_due=%" PRIu64 "\n"
        "profile=pids_root:4,control:1,leaf:2; AS:128MiB; CORE:0; FSIZE:256KiB\n"
        "sequence=A1,A2,A3\n",
        r->id, PLAN_SHA, boot_id, r->path, (uintmax_t)root.st_dev, (uintmax_t)root.st_ino,
        r->coordinator_sha, r->worker_sha, getpid(), start, r->uid, r->gid,
        r->t0, r->t0 + 60 * NS, r->t0 + 90 * NS);
    return len > 0 && (size_t)len < sizeof buf && save_new(EVIDENCE, "manifest.txt", buf, (size_t)len);
}

static void abort_case(struct run *r, struct sample *s, const char *leaf, uint64_t now)
{
    if (s->main.pid <= 0)
        return;
    uint64_t due = s->cleanup ? s->cleanup : stop_due(r->t0, now);
    if (now && same_dir(s->leaf, ROOT, leaf) &&
        arm_absolute(r->timer, due)) {
        record(s, "abort stop_at=%" PRIu64 " cleanup_due=%" PRIu64 "\n", now, due);
        while ((now = boot_now()) && now < due) {
            if (!s->overflow)
                drain(s);
            int status;
            pid_t pid;
            while ((pid = waitpid(-1, &status, WNOHANG)) > 0)
                record(s, "abort reaped=%d wait=%d at=%" PRIu64 "\n", pid, status, boot_now());
            if (pid < 0 && errno == ECHILD && s->eof && same_dir(s->leaf, ROOT, leaf) &&
                equals(s->leaf, "cgroup.events", "populated", 0)) {
                record(s, "abort leaf populated=0 at=%" PRIu64 "\n", boot_now());
                return;
            }
            if (!authority_live() || !wait_events(r, s))
                break;
        }
    }
    record(s, "abort closure unconfirmed at=%" PRIu64 "\n", boot_now());
}

int main(int argc, char **argv)
{
    struct run r = {0};
    struct stat channel;
    sigset_t clear;
    if (!inputs(&r, argc, argv) || fstat(AUTHORITY, &channel) < 0 || !S_ISFIFO(channel.st_mode) ||
        fcntl(AUTHORITY, F_SETFL, O_NONBLOCK) < 0 ||
        fstat(RECEIPT, &channel) < 0 || !S_ISFIFO(channel.st_mode) ||
        fcntl(RECEIPT, F_SETFL, O_NONBLOCK) < 0 || close_range(8, ~0U, 0) < 0 ||
        signal(SIGPIPE, SIG_IGN) == SIG_ERR || signal(SIGXFSZ, SIG_IGN) == SIG_ERR ||
        signal(SIGCHLD, SIG_DFL) == SIG_ERR || sigemptyset(&clear) < 0 ||
        sigprocmask(SIG_SETMASK, &clear, NULL) < 0 ||
        prctl(PR_SET_CHILD_SUBREAPER, 1, 0, 0, 0) < 0)
        return 64;

    static const char *const names[] = {"A1", "A2", "A3"};
    int leaves[3];
    for (unsigned i = 0; i < 3; i++)
        leaves[i] = openat(ROOT, names[i], O_RDONLY | O_DIRECTORY | O_CLOEXEC | O_NOFOLLOW);
    r.timer = timerfd_create(CLOCK_BOOTTIME, TFD_CLOEXEC | TFD_NONBLOCK);
    if (r.timer < 0 || !wait_token(&r, r.t0 + 60 * NS, ARMED) || !preflight(&r, leaves) ||
        !manifest(&r))
        return 64;

    for (unsigned i = 0; i < 3; i++) {
        struct sample s = {.protocol.number = i + 1, .leaf = leaves[i],
            .main.fd = -1, .child.fd = -1, .status = {-1, -1}, .gates = {{-1, -1}, {-1, -1}}};
        s.began = boot_now();
        s.due = case_due(r.t0, s.began);
        bool ok = s.began && s.began < s.due && notify(CASE_BEGIN, i + 1, s.began) &&
                  wait_token(&r, s.due, CASE_ACK) && run_case(&r, &s, names[i]);
        uint64_t stopped = 0;
        if (!ok) {
            r.stop = true;
            stopped = boot_now();
            notify(UNEXPECTED_STOP, i + 1, stopped);
            if (s.main.pid > 0 && !s.killed && same_dir(s.leaf, ROOT, names[i]))
                record(&s, "abort leaf kill=%u\n", (unsigned)kill_group(s.leaf));
        }
        bool saved = save_case(&r, &s, names[i], ok);
        uint64_t finished = boot_now();
        if (!ok || !saved || !interval_ok(1, finished, s.cleanup ? s.cleanup : s.due) ||
            !authority_live() || !notify(CASE_DONE, i + 1, finished)) {
            if (!stopped) {
                r.stop = true;
                stopped = boot_now();
                notify(UNEXPECTED_STOP, i + 1, stopped);
            }
            s.used = 0;
            record(&s, "id=%s case=%s stopped=%" PRIu64 " case_saved=%u\n",
                   r.id, names[i], stopped, (unsigned)saved);
            abort_case(&r, &s, names[i], stopped);
            save_new(EVIDENCE, "error.txt", s.log, s.used);
            return r.started ? 1 : 64;
        }
        close(s.main.fd);
        close(s.child.fd);
        close(s.status[0]);
        close(s.gates[0][1]);
        close(s.gates[1][1]);
    }
    return 0; /* The administrative observer makes the component decision. */
}
