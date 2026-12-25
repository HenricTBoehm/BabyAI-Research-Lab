#ifndef K3A_CONTRACT_H
#define K3A_CONTRACT_H

#include <stdbool.h>
#include <stdint.h>

#define NS UINT64_C(1000000000)
#define AS_LIMIT (128 * 1024 * 1024)
#define FILE_LIMIT (256 * 1024)
#define STREAM_LIMIT 4096
#define A3_DISPATCH (NS / 4)
#define PLAN_SHA "8bffe6fe0d0ac69c67898c3aba51435fa4a0b070b54a30abf32dbd573ff65da0"

enum { START_MAIN = 1, START_CHILD, FORK_RESULT, CHILD_WAIT };
enum { RELEASE = 0x4b, ARMED = 0x41, CASE_ACK = 0x43 };
enum { CASE_BEGIN = 1, CASE_DONE, A3_STOP, UNEXPECTED_STOP };

struct packet {
    uint32_t type;
    int32_t value;
};

struct notice {
    uint64_t type, number, at;
};

struct protocol {
    unsigned number;
    int main_pid, child_pid;
    bool released, child_released, fork_seen, wait_seen;
};

uint64_t case_due(uint64_t t0, uint64_t start);
uint64_t stop_due(uint64_t t0, uint64_t stop);
bool packet_ok(struct protocol *p, struct packet m);
bool task_limit_ok(uint64_t before, uint64_t after, uint64_t tasks);
bool interval_ok(unsigned number, uint64_t observed, uint64_t due);
bool closure_ok(unsigned number, bool eof, bool empty, bool main_reaped,
                bool child_exited, bool child_reaped, bool expected_result);

#endif
