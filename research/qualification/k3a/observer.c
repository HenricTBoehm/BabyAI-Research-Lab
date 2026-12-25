#define _GNU_SOURCE
#include "observer.h"

#include <fcntl.h>
#include <inttypes.h>
#include <linux/magic.h>
#include <stdio.h>
#include <string.h>
#include <sys/stat.h>
#include <sys/statfs.h>
#include <sys/timerfd.h>
#include <sys/wait.h>
#include <unistd.h>

bool watch_begin(struct watch *w, const char *run_id)
{
    uint64_t now = boot_now();
    if (!now || now > UINT64_MAX - 90 * NS || !*run_id || strlen(run_id) > 64 ||
        strspn(run_id, "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-") != strlen(run_id))
        return false;
    *w = (struct watch){.t0 = now, .first_due = now + 60 * NS, .total_due = now + 90 * NS,
        .deadline = now + 60 * NS, .last = now,
        .timer = -1, .parent = -1, .root = -1, .permit = -1, .receipt = -1,
        .coordinator = -1, .evidence = -1};
    snprintf(w->name, sizeof w->name, "k3a-%s", run_id);
    w->timer = timerfd_create(CLOCK_BOOTTIME, TFD_CLOEXEC | TFD_NONBLOCK);
    if (w->timer < 0)
        return false;
    if (arm_absolute(w->timer, w->first_due))
        return true;
    close(w->timer);
    w->timer = -1;
    return false;
}

static bool bound(const struct watch *w)
{
    struct statfs fs;
    return same_dir(w->root, w->parent, w->name) &&
           fstatfs(w->root, &fs) == 0 && (unsigned long)fs.f_type == CGROUP2_SUPER_MAGIC;
}

bool watch_arm(struct watch *w)
{
    uint64_t now = boot_now(), max, current;
    struct stat pipe;
    if (w->ever_armed || w->latched || !now || now >= w->first_due || !bound(w) ||
        !counter(w->root, "pids.max", NULL, &max) || max != 4 ||
        !counter(w->root, "pids.current", NULL, &current) || current != 1 ||
        w->coordinator < 0 || w->evidence < 0 || fstat(w->receipt, &pipe) < 0 ||
        !S_ISFIFO(pipe.st_mode) || fcntl(w->receipt, F_SETFL, O_NONBLOCK) < 0 ||
        fstat(w->permit, &pipe) < 0 ||
        !S_ISFIFO(pipe.st_mode) || fcntl(w->permit, F_SETFL, O_NONBLOCK) < 0)
        return false;
    /* The embedding manager must ignore SIGPIPE, hold the exclusive write end
     * and dispatch under its serialized admission lock. */
    unsigned char token = ARMED;
    w->ever_armed = true;
    w->ready = write(w->permit, &token, 1) == 1;
    return w->ready;
}

static bool reschedule(struct watch *w, uint64_t due)
{
    if (!arm_absolute(w->timer, due))
        return false;
    w->deadline = due;
    return true;
}

bool watch_receipt(struct watch *w)
{
    struct notice m;
    if (!w->ready || w->latched || read(w->receipt, &m, sizeof m) != sizeof m)
        return false;
    uint64_t now = boot_now();
    if (!now || m.at < w->last || m.at > now || m.number < 1 || m.number > 3)
        return false;
    w->last = m.at;
    switch (m.type) {
    case CASE_BEGIN: {
        uint64_t due = case_due(w->t0, m.at);
        if (w->active || w->stop || w->expected_stop ||
            m.number != w->completed + 1 || now >= due ||
            (m.number == 3 && w->first_due - due < A3_DISPATCH) || !reschedule(w, due))
            return false;
        w->active = m.number;
        unsigned char ack = CASE_ACK;
        return write(w->permit, &ack, 1) == 1;
    }
    case CASE_DONE:
        if (m.number != w->active || w->failed || now >= w->deadline ||
            (m.number == 3 && !w->expected_stop))
            return false;
        w->completed = w->active;
        w->active = 0;
        return reschedule(w, m.number == 3 ? stop_due(w->t0, w->expected_stop) : w->first_due);
    case A3_STOP: {
        uint64_t case_end = w->dispatch_window ? w->deadline - A3_DISPATCH : w->deadline;
        if (m.number != 3 || w->active != 3 || w->stop || w->expected_stop ||
            m.at < case_end || now >= case_end + A3_DISPATCH || now >= w->first_due)
            return false;
        w->expected_stop = m.at;
        return reschedule(w, stop_due(w->t0, m.at));
    }
    case UNEXPECTED_STOP:
        if (w->failed)
            return false;
        w->failed = true;
        w->stop = w->expected_stop ? w->expected_stop : m.at;
        if (!w->expected_stop && w->stop > w->deadline)
            w->stop = w->deadline;
        return reschedule(w, stop_due(w->t0, w->stop));
    default:
        return false;
    }
}

static void latch(struct watch *w)
{
    w->latched = true;
    w->ready = false;
    if (w->permit >= 0)
        close(w->permit);
    w->permit = -1;
}

bool watch_stop(struct watch *w)
{
    if (w->force_sent)
        return false;
    latch(w);
    w->force_sent = true;
    w->failed = true;
    uint64_t now = boot_now();
    if (!w->stop) {
        if (w->expected_stop)
            w->stop = w->expected_stop;
        else
            w->stop = now < w->deadline ? now : w->deadline;
    }
    /* Dispatch of this function is independent of the coordinator's I/O. */
    bool timed = w->stop && reschedule(w, stop_due(w->t0, w->stop));
    return bound(w) && kill_group(w->root) && timed;
}

bool watch_timeout(struct watch *w)
{
    uint64_t now = boot_now();
    if (!now || now < w->deadline || w->latched)
        return false;
    /* A3 has no further admission. At its due time the coordinator owns the
     * leaf kill; allow only a bounded window to dispatch its receipt. */
    if (w->active == 3 && !w->failed && !w->expected_stop && !w->dispatch_window &&
        now < w->deadline + A3_DISPATCH && now < w->first_due) {
        w->dispatch_window = true;
        return reschedule(w, w->deadline + A3_DISPATCH);
    }
    return watch_stop(w);
}

bool watch_reap(struct watch *w)
{
    if (w->reaped)
        return true;
    siginfo_t info = {0};
    if (waitid(P_PIDFD, w->coordinator, &info, WEXITED | WNOHANG) < 0 || !info.si_pid)
        return false;
    w->reaped = true;
    w->exit_at = boot_now();
    w->exit_code = info.si_code;
    w->exit_status = info.si_status;
    if (info.si_code != CLD_EXITED || info.si_status != 0 || w->completed != 3 || !w->expected_stop ||
        !w->exit_at || w->exit_at >= stop_due(w->t0, w->expected_stop)) {
        if (!w->force_sent)
            watch_stop(w);
    } else {
        latch(w);
    }
    return true;
}

bool watch_close(struct watch *w, bool *eligible)
{
    *eligible = false;
    if (!w->latched)
        return false;
    uint64_t populated = UINT64_MAX;
    struct stat identity;
    bool sampled = bound(w) && fstat(w->root, &identity) == 0 &&
                   counter(w->root, "cgroup.events", "populated", &populated) &&
                   bound(w);
    uint64_t now = boot_now();
    uint64_t stop = w->stop ? w->stop : w->expected_stop;
    uint64_t due = stop ? stop_due(w->t0, stop) : w->total_due;
    bool expected = w->ever_armed && w->reaped && !w->failed && sampled &&
                    populated == 0 && now && now < due;
    char buf[1024];
    int length = snprintf(buf, sizeof buf,
        "id=%s\nplan=%s\nmanifest=manifest.txt\nroot=%s dev=%ju ino=%ju\n"
        "coordinator_reaped=%u code=%d status=%d exit_at=%" PRIu64 "\n"
        "sampled=%u populated=%" PRIu64 "\n"
        "t0=%" PRIu64 " stop=%" PRIu64 " observed_at=%" PRIu64 " due=%" PRIu64 "\n"
        "closure_candidate=%s\n",
        w->name + 4, PLAN_SHA, w->name, sampled ? (uintmax_t)identity.st_dev : 0,
        sampled ? (uintmax_t)identity.st_ino : 0, (unsigned)w->reaped,
        w->exit_code, w->exit_status, w->exit_at, (unsigned)sampled, populated,
        w->t0, stop, now, due, expected ? "yes" : "no");
    if (length <= 0 || (size_t)length >= sizeof buf ||
        !save_new(w->evidence, "closure.txt", buf, (size_t)length))
        return false;
    now = boot_now();
    if (!now || now >= due)
        return false;
    *eligible = expected;
    return true;
}
