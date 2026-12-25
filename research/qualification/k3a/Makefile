CC = gcc
CFLAGS = -std=gnu17 -O2 -Wall -Wextra -Werror
BUILD = /tmp/opencode/k3a-v011

.PHONY: all check static
all: $(BUILD)/k3a-worker $(BUILD)/k3a-coordinator $(BUILD)/libk3a-observer.a

$(BUILD):
	mkdir -p "$@"

$(BUILD)/k3a-worker: worker.c contract.h | $(BUILD)
	$(CC) $(CFLAGS) -static -Wl,-Map,$@.map -o $@ worker.c

$(BUILD)/k3a-coordinator: coordinator.c contract.c linux_io.c contract.h linux_io.h | $(BUILD)
	$(CC) $(CFLAGS) -static -Wl,-Map,$@.map -o $@ coordinator.c contract.c linux_io.c

$(BUILD)/%.o: %.c contract.h linux_io.h observer.h | $(BUILD)
	$(CC) $(CFLAGS) -c -o $@ $<

$(BUILD)/libk3a-observer.a: $(BUILD)/observer.o $(BUILD)/contract.o $(BUILD)/linux_io.o
	ar rcsD $@ $^

$(BUILD)/test_contract: test_contract.c contract.c linux_io.c contract.h linux_io.h | $(BUILD)
	$(CC) $(CFLAGS) -o $@ test_contract.c contract.c linux_io.c

$(BUILD)/test_observer: test_observer.c observer.c contract.c observer.h contract.h linux_io.h | $(BUILD)
	$(CC) $(CFLAGS) -o $@ test_observer.c observer.c contract.c \
		-Wl,--wrap=timerfd_create,--wrap=read,--wrap=write,--wrap=close \
		-Wl,--wrap=fstat,--wrap=fstatfs,--wrap=fcntl,--wrap=waitid

$(BUILD)/worker_fixture.o: worker.c contract.h | $(BUILD)
	$(CC) $(CFLAGS) -Dmain=k3a_worker_fixture -c -o $@ worker.c

$(BUILD)/test_worker: test_worker.c $(BUILD)/worker_fixture.o
	$(CC) $(CFLAGS) -o $@ $^ -Wl,--wrap=fork,--wrap=read,--wrap=write,--wrap=waitpid \
		-Wl,--wrap=getpid,--wrap=close,--wrap=_exit

check: $(BUILD)/test_contract $(BUILD)/test_observer $(BUILD)/test_worker
	$(BUILD)/test_contract
	$(BUILD)/test_observer
	$(BUILD)/test_worker

ANALYZED = coordinator worker observer contract linux_io
static: $(ANALYZED:%=$(BUILD)/analyze-%.o)

$(BUILD)/analyze-%.o: %.c contract.h linux_io.h observer.h | $(BUILD)
	$(CC) $(CFLAGS) -fanalyzer -c -o $@ $<
