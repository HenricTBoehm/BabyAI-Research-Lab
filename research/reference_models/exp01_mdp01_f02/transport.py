"""Bounded READY/request/result over anonymous pipes, with observed EOF and wait."""

import os
import selectors
import signal
import time

from ..exp01_mdp01_f01.sources import require
from .contract import PRIVATE, READY

REPORT_BYTES = 2048
FRAME_BYTES = 2048
STDERR_BYTES = 1024
CLEANUP_SECONDS = 3


def remaining(deadline):
    seconds = deadline - time.monotonic()
    require(seconds > 0, "process deadline")
    return seconds


class Pipes:
    def __init__(self, process, record):
        self.proc, self.record = process, record
        self.selector = selectors.DefaultSelector()
        self.stdout = bytearray()
        self.phase = "READY"
        self.report = None

    def open(self):
        for key in ("stdout", "stderr"):
            stream = getattr(self.proc, key)
            os.set_blocking(stream.fileno(), False)
            self.selector.register(stream, selectors.EVENT_READ, key)
        os.set_blocking(self.proc.stdin.fileno(), False)

    def receive(self, deadline):
        events = self.selector.select(remaining(deadline))
        require(events, "process deadline awaiting pipe activity")
        for key, _ in events:
            name = key.data
            cap = REPORT_BYTES + FRAME_BYTES if name == "stdout" else STDERR_BYTES
            count = self.record[name + "_bytes"]
            require(count <= cap, "pipe output budget exhausted before EOF")
            data = os.read(key.fd, min(4096, cap - count + 1))
            if not data:
                self.selector.unregister(key.fileobj)
                self.record[name + "_eof"] = True
            else:
                self.record[name + "_bytes"] += len(data)
                yield name, data

    def exchange(self, request, validate_ready, observe, start_deadline, deadline):
        require(len(request) <= FRAME_BYTES, "request bound")
        while self.selector.get_map():
            limit = start_deadline if self.phase == "READY" else deadline
            for name, data in self.receive(limit):
                if name == "stderr":
                    self.record["diagnostic"] = data[:256].decode("ascii", "replace")
                    require(False, "unexpected worker/launcher stderr")
                self.stdout.extend(data)
                if self.phase == "READY":
                    report, marker, extra = self.stdout.partition(READY)
                    require(len(report) + len(marker) <= REPORT_BYTES, "readiness bound")
                    if self.report is None and (marker or report.endswith(PRIVATE)):
                        validate_ready(bytes(report))
                        self.report = bytes(report)
                        self.record["kernel_report"] = self.report.decode("ascii")
                        observe()
                    if marker:
                        require(not extra and report == self.report, "bytes before request")
                        remaining(start_deadline)
                        require(not request or os.write(self.proc.stdin.fileno(), request)
                                == len(request), "short request write")
                        self.record["request_bytes"] = len(request)
                        self.proc.stdin.close()
                        self.stdout.clear()
                        self.phase = "RESULT"
                else:
                    require(len(self.stdout) <= FRAME_BYTES, "response bound")
                    require(self.stdout.count(b"\n") <= 1 and
                            (b"\n" not in self.stdout or self.stdout.endswith(b"\n")),
                            "duplicate or trailing response")
        require(self.phase == "RESULT" and self.stdout.endswith(b"\n"), "missing complete response")
        require(self.proc.wait(timeout=remaining(deadline)) == 0, "nonzero launcher exit")
        remaining(deadline)
        return bytes(self.stdout)

    def stop(self, observer, deadline, *, failed):
        """Close input, stop owned processes on fault, then observe both output EOFs."""
        observation_error = None
        try:
            if failed:
                try:
                    observer.stop()
                except Exception as exc:
                    observation_error = exc
                # Do not signal a numeric group after wait/reap releases its leader PID.
                if self.proc.returncode is None:
                    try:
                        os.killpg(self.proc.pid, signal.SIGKILL)
                    except ProcessLookupError:
                        pass
        finally:
            self.proc.stdin.close()
        self.proc.wait(timeout=remaining(deadline))
        try:
            while self.selector.get_map():
                for name, data in self.receive(deadline):
                    if name == "stderr" and "diagnostic" not in self.record:
                        self.record["diagnostic"] = data[:256].decode("ascii", "replace")
            require(all(self.record[key + "_eof"] for key in ("stdout", "stderr")),
                    "incomplete pipe EOF evidence")
        finally:
            observer.verify(deadline)
        if observation_error is not None:
            raise observation_error

    def close(self):
        self.selector.close()
        for stream in (self.proc.stdin, self.proc.stdout, self.proc.stderr):
            stream.close()
