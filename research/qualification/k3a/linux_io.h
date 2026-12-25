#ifndef K3A_LINUX_IO_H
#define K3A_LINUX_IO_H

#include "contract.h"

#include <sys/types.h>

uint64_t boot_now(void);
bool arm_absolute(int timer, uint64_t due);
int read_text(int base, const char *name, char *buf, size_t size);
bool number(const char *text, uint64_t *value);
bool counter(int base, const char *file, const char *key, uint64_t *value);
bool same_dir(int primary, int base, const char *name);
bool kill_group(int dir);
bool save_new(int dir, const char *name, const char *bytes, size_t size);

#endif
