#include "linux_io.h"

#include <assert.h>
#include <errno.h>

static void starts(struct protocol *p)
{
    assert(!packet_ok(p, (struct packet){FORK_RESULT, EAGAIN}));
    assert(packet_ok(p, (struct packet){START_CHILD, 200}));
    assert(!packet_ok(p, (struct packet){START_MAIN, 200}));
    assert(packet_ok(p, (struct packet){START_MAIN, 100}));
    assert(!packet_ok(p, (struct packet){START_MAIN, 100}));
    p->released = true;
}

int main(void)
{
    struct protocol a1 = {.number = 1}, a2 = {.number = 2}, a3 = {.number = 3};
    starts(&a1);
    starts(&a2);
    starts(&a3);
    assert(!packet_ok(&a1, (struct packet){FORK_RESULT, EAGAIN}));
    assert(!packet_ok(&a2, (struct packet){FORK_RESULT, 0}));
    assert(!packet_ok(&a2, (struct packet){FORK_RESULT, ENOMEM}));
    assert(packet_ok(&a2, (struct packet){FORK_RESULT, EAGAIN}));
    assert(!packet_ok(&a2, (struct packet){FORK_RESULT, EAGAIN}));
    assert(!packet_ok(&a2, (struct packet){CHILD_WAIT, 0}));
    a2.child_released = true;
    assert(!packet_ok(&a2, (struct packet){CHILD_WAIT, 9}));
    assert(packet_ok(&a2, (struct packet){CHILD_WAIT, 0}));
    a3.child_released = true;
    assert(!packet_ok(&a3, (struct packet){CHILD_WAIT, 0}));
    assert(task_limit_ok(17, 18, 2));
    assert(!task_limit_ok(17, 17, 2));
    assert(!task_limit_ok(17, 19, 2));
    assert(!task_limit_ok(17, 18, 3));
    assert(!task_limit_ok(UINT64_MAX, 0, 2));
    assert(case_due(NS, 52 * NS) == 61 * NS);
    assert(case_due(NS, 5 * NS) == 15 * NS);
    assert(stop_due(NS, 11 * NS) == 41 * NS);
    assert(stop_due(NS, 75 * NS) == 91 * NS);
    assert(interval_ok(1, 9, 10) && !interval_ok(1, 10, 10));
    assert(!interval_ok(3, 9, 10) && interval_ok(3, 10, 10));
    assert(closure_ok(3, true, true, true, true, true, true));
    assert(!closure_ok(3, false, true, true, true, true, true));
    assert(!closure_ok(3, true, false, true, true, true, true));
    assert(!closure_ok(3, true, true, false, true, true, true));
    assert(!closure_ok(3, true, true, true, false, true, true));
    assert(!closure_ok(3, true, true, true, true, false, true));
    assert(!closure_ok(3, true, true, true, true, true, false));
    uint64_t value;
    assert(number("18446744073709551615\n", &value) && value == UINT64_MAX);
    assert(!number("18446744073709551616", &value));
    assert(!number("0\nother", &value));
    assert(!number("-1", &value));
    assert(!number("", &value));
}
