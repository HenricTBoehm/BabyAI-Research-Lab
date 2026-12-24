"""Fixed local fault cases. Do not execute the prepared start diagnostic."""
import base64
import errno
import io
from pathlib import Path
import signal
import subprocess
import sys
import time
import unittest
from unittest.mock import patch

import diagnostics as d
import start_diagnostic as start


def spawn(script):
    return subprocess.Popen([sys.executable, "-I", "-S", "-B", "-c", script],
                            stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE, start_new_session=True)


def payload(result, stream):
    return base64.b64decode(result["streams"][stream]["base64"])


class FixtureObserver(d.Observer):
    """Pretend the fixed local process has passed identity checks, for pipe tests."""
    def scan(self, pid):
        if pid not in self.fds:
            import os
            self.seen[pid] = {"pid": pid, "pidfd": True, "result": "synthetic-leaf"}
            self.fds[pid] = os.pidfd_open(pid)
            self.leaf = pid
        return self.live_leaf()


class DiagnosticsTests(unittest.TestCase):
    def run_case(self, script, validate=lambda raw: None, observer=None, seconds=2):
        published = []
        result = d.diagnose(lambda: spawn(script), validate, time.monotonic()+seconds,
                            published.append, observer)
        self.assertEqual(published, [result])
        self.assertEqual(result["request_bytes_sent"], 0)
        return result

    def test_popen_failure(self):
        def fail():
            raise FileNotFoundError(errno.ENOENT, "fixed missing executable")

        published = []
        result = d.diagnose(fail, None, time.monotonic()+1, published.append)
        self.assertEqual((result["phase"], result["reason"], result["errno"]),
                         ("start", "launcher-start-failed", errno.ENOENT))
        self.assertNotIn("launcher_pid", result)
        self.assertEqual(published, [result])

    def test_expired_before_launch(self):
        with patch.object(self, "run_case") as launch:
            result = d.diagnose(launch, None, time.monotonic()-1, lambda report: None)
            launch.assert_not_called()
        self.assertEqual(result["reason"], "deadline-before-launch")

    def test_early_exit_preserves_both_pipes_and_status(self):
        result = self.run_case("import sys; print('partial'); print('fixed-error', file=sys.stderr); sys.exit(7)")
        self.assertEqual((result["phase"], result["reason"]),
                         ("termination", "launcher-ended-before-observation"))
        self.assertEqual(result["launcher_before_cleanup"], {"kind": "exit", "value": 7})
        self.assertEqual(payload(result, "stdout"), b"partial\n")
        self.assertEqual(payload(result, "stderr"), b"fixed-error\n")
        self.assertFalse(result["cleanup"]["group_signal_sent"])

    def test_natural_signal_not_a_cleanup_signal(self):
        result = self.run_case("import os, signal; os.kill(os.getpid(), signal.SIGTERM)")
        self.assertEqual(result["launcher_before_cleanup"], {"kind": "signal", "value": signal.SIGTERM})
        self.assertFalse(result["cleanup"]["group_signal_sent"])

    def test_observation_timeout_kills_and_reaps(self):
        result = self.run_case("import time; time.sleep(20)", seconds=.3)
        self.assertEqual((result["phase"], result["reason"]), ("timeout", "observation-deadline"))
        self.assertEqual(result["launcher_before_cleanup"], {"kind": "not-observed"})
        self.assertTrue(result["cleanup"]["group_signal_sent"])
        self.assertEqual(result["cleanup"]["launcher"], {"kind": "signal", "value": signal.SIGKILL})
        self.assertTrue(result["cleanup"]["tracked_exit_verified"])

    def test_readiness_timeout_with_a_bound_synthetic_leaf(self):
        result = self.run_case("import time; time.sleep(20)", observer=FixtureObserver(), seconds=.3)
        self.assertEqual((result["phase"], result["reason"]), ("timeout", "readiness-deadline"))
        self.assertFalse(result["processes_before_cleanup"][0]["pidfd_exited"])
        self.assertTrue(result["processes_after_cleanup"][0]["pidfd_exited"])

    def test_idle_descendant_keeps_pipes_open_until_cleanup(self):
        started = time.monotonic()
        script = ("import os,signal; os.fork(); os.write(1,b'alive\\n'); "
                  "signal.pause()")
        result = self.run_case(script, seconds=.5)
        self.assertEqual(result["reason"], "observation-deadline")
        self.assertEqual(payload(result, "stdout"), b"alive\nalive\n")
        self.assertTrue(result["streams"]["stdout"]["eof"])
        self.assertEqual(len(result["processes_after_cleanup"]), 2)
        self.assertTrue(all(entry["pidfd_exited"] for entry in result["processes_after_cleanup"]))
        self.assertLess(time.monotonic()-started, 5)

    def test_bounded_output(self):
        for fd, stream in ((1, "stdout"), (2, "stderr")):
            with self.subTest(stream=stream):
                result = self.run_case(f"import os,time; os.write({fd}, b'x'*8192); time.sleep(20)")
                self.assertEqual(result["reason"], "output-cap")
                self.assertEqual(payload(result, stream), b"x"*d.STREAM_CAP)
                self.assertTrue(result["streams"][stream]["truncated"])

    def test_ready_but_never_write_a_request(self):
        def validate(raw):
            self.assertEqual(raw, b"fixed-markers\n")

        script = ("import os; os.write(1,b'fixed-markers\\nG02-F02 READY\\n'); "
                  "data=os.read(0,1); os.write(2,b'input-or-eof: '+data)")
        result = self.run_case(script, validate, FixtureObserver())
        self.assertEqual((result["phase"], result["reason"]), ("readiness", "observed-no-request"))
        self.assertEqual(payload(result, "stdout"), b"fixed-markers\nG02-F02 READY\n")
        self.assertEqual(payload(result, "stderr"), b"")
        self.assertTrue(result["cleanup"]["tracked_exit_verified"])

    def test_invalid_report_and_unexpected_stderr(self):
        def invalid(raw):
            raise RuntimeError("fixed invalid marker")

        result = self.run_case("import os,time; os.write(1,b'G02-F02 READY\\n'); time.sleep(20)",
                               invalid, FixtureObserver())
        self.assertEqual(result["reason"], "invalid-kernel-report")
        result = self.run_case("import os,time; os.write(2,b'early error'); time.sleep(20)",
                               observer=FixtureObserver())
        self.assertEqual(result["reason"], "unexpected-stderr")

    def test_cleanup_failure_does_not_replace_primary_record(self):
        published = []
        original = d.cleanup

        def cleanup_then_fail(proc, observer, pipes):
            original(proc, observer, pipes)
            raise OSError(errno.EIO, "synthetic cleanup problem")

        with patch.object(d, "cleanup", side_effect=cleanup_then_fail), self.assertRaises(OSError):
            d.diagnose(lambda: spawn("raise SystemExit(4)"), None, time.monotonic()+2, published.append)
        self.assertEqual(published[0]["reason"], "launcher-ended-before-observation")
        self.assertEqual(published[0]["cleanup_failure"]["errno"], errno.EIO)


class IdentityTests(unittest.TestCase):
    def test_missing_and_wrong_nspid_not_accepted(self):
        for values, reason in (({}, "nspid-missing"), ({"NSpid": "41 2"}, "not-namespace-init")):
            with self.subTest(reason=reason):
                obs = d.Observer()
                with (patch.object(obs, "tree", return_value={41}),
                      patch.object(d.os, "pidfd_open", return_value=10),
                      patch.object(d, "exited", return_value=False),
                      patch.object(d, "status", return_value={"PPid": "1", **values}),
                      patch.object(Path, "open", return_value=io.BytesIO(b"/runtime/bin/python3.12\0/probe.py\0")),
                      patch.object(d.os, "readlink", return_value="pid:[123]")):
                    with self.assertRaisesRegex(d.ObservationError, reason):
                        obs.scan(41)
                self.assertIsNone(obs.leaf)
                self.assertEqual(obs.seen[41]["namespace_links"]["pid"], "pid:[123]")

    def test_vanished_and_denied_procfs_remain_unbound(self):
        for code, result in ((errno.ENOENT, "vanished"), (errno.EACCES, "access-denied")):
            with self.subTest(code=code):
                obs = d.Observer()
                with (patch.object(obs, "tree", return_value={41}),
                      patch.object(d.os, "pidfd_open", return_value=10),
                      patch.object(d, "exited", return_value=False),
                      patch.object(Path, "open", side_effect=OSError(code, "fixed procfs fault"))):
                    self.assertFalse(obs.scan(41))
                self.assertEqual(obs.seen[41]["result"], result)
                self.assertIsNone(obs.leaf)

    def test_exit_between_namespace_read_and_admission(self):
        obs = d.Observer()
        with (patch.object(obs, "tree", return_value={41}),
              patch.object(d.os, "pidfd_open", return_value=10),
              patch.object(d, "exited", side_effect=[False, True]),
              patch.object(d, "status", return_value={"PPid": "1", "NSpid": "41 1"}),
              patch.object(Path, "open", return_value=io.BytesIO(b"/runtime/bin/python3.12\0/probe.py\0")),
              patch.object(d.os, "readlink", return_value="pid:[123]")):
            self.assertFalse(obs.scan(41))
        self.assertEqual(obs.seen[41]["result"], "pidfd-exited")
        self.assertIsNone(obs.leaf)


class PreparedContractTests(unittest.TestCase):
    def test_command_changes_only_outer_entry_and_mode(self):
        old, _ = start.load()
        h = old.Harness()
        args = (h, Path("/stage"), Path("/evidence-fixture"), Path("/canary"), 12)
        original, _ = old.outer_command(*args, "session", 500.0)
        prepared, child_args = start.command(old, *args, 500.0)
        index = original.index("--isolated-child")
        self.assertEqual(original[:index-1], prepared[:index-1])
        self.assertEqual(original[index+2:], prepared[index+1:])
        self.assertEqual(prepared[index-1:index+1], [str(start.STAGED_ENTRY), start.CHILD_ARGUMENT])
        self.assertEqual(child_args[0], str(h.r.CONTROLLER))

    def test_raw_direct_and_session_arguments_remain_denied(self):
        with patch.object(start, "verify_start_only") as live:
            self.assertEqual(start.main([]), 2)
            self.assertEqual(start.main(["--verify-development-only"]), 2)
            self.assertEqual(start.main([start.CHILD_ARGUMENT, "0", "canary", *["x"]*7]), 2)
            live.assert_not_called()


if __name__ == "__main__":
    unittest.main()
