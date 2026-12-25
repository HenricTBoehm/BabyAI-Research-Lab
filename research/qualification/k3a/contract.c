#include "contract.h"

#include <errno.h>

static uint64_t earlier(uint64_t a, uint64_t b)
{
    return a < b ? a : b;
}

uint64_t case_due(uint64_t t0, uint64_t start)
{
    return earlier(t0 + 60 * NS, start + 10 * NS);
}

uint64_t stop_due(uint64_t t0, uint64_t stop)
{
    return earlier(t0 + 90 * NS, stop + 30 * NS);
}

bool packet_ok(struct protocol *p, struct packet m)
{
    switch (m.type) {
    case START_MAIN:
        if (p->released || p->main_pid || m.value <= 1 || m.value == p->child_pid)
            return false;
        p->main_pid = m.value;
        return true;
    case START_CHILD:
        if (p->released || p->child_pid || m.value <= 1 || m.value == p->main_pid)
            return false;
        p->child_pid = m.value;
        return true;
    case FORK_RESULT:
        if (p->number != 2 || !p->released || p->fork_seen || m.value != EAGAIN)
            return false;
        p->fork_seen = true;
        return true;
    case CHILD_WAIT:
        if (p->number == 3 || !p->child_released || p->wait_seen || m.value != 0)
            return false;
        p->wait_seen = true;
        return true;
    }
    return false;
}

bool task_limit_ok(uint64_t before, uint64_t after, uint64_t tasks)
{
    return after > before && after - before == 1 && tasks == 2;
}

bool interval_ok(unsigned number, uint64_t observed, uint64_t due)
{
    return observed && (number == 3 ? observed >= due : observed < due);
}

bool closure_ok(unsigned number, bool eof, bool empty, bool main_reaped,
                bool child_exited, bool child_reaped, bool expected_result)
{
    return number >= 1 && number <= 3 && eof && empty && main_reaped &&
           child_exited && child_reaped && expected_result;
}
