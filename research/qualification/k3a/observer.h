#ifndef K3A_OBSERVER_H
#define K3A_OBSERVER_H

#include "linux_io.h"

/* In-process API for a pre-existing, already trusted administrative manager.
 * The caller owns launch, admission serialization, retention and event dispatch.
 * No callable entry point starts a worker or performs systemd operations.
 */
struct watch {
    uint64_t t0, first_due, stop, total_due, expected_stop, deadline, last;
    char name[70];
    int timer, parent, root, permit, receipt, coordinator, evidence;
    unsigned completed, active;
    bool ready, ever_armed, latched, failed, reaped, force_sent, dispatch_window;
    int exit_code, exit_status;
    uint64_t exit_at;
};

bool watch_begin(struct watch *w, const char *run_id);
bool watch_arm(struct watch *w);
bool watch_receipt(struct watch *w);
bool watch_timeout(struct watch *w);
bool watch_stop(struct watch *w);
bool watch_reap(struct watch *w);
bool watch_close(struct watch *w, bool *eligible);

#endif
