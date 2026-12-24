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
from unittest.mock import Mock, patch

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
        with patch.object(sys.modules[__name__], "spawn", wraps=spawn) as launch:
            result = d.diagnose(lambda: launch(script), validate, time.monotonic()+seconds,
                                published.append, observer)
            launch.assert_called_once_with(script)
        self.assertEqual(published, [result])
        self.assertEqual(result["request_bytes_sent"], 0)
        events = result["events"]
        self.assertEqual([item["sequence"] for item in events], list(range(1, len(events)+1)))
        elapsed = [item["elapsed_ns"] for item in events]
        self.assertEqual(elapsed, sorted(elapsed))
        self.assertEqual(result["elapsed_ns"], elapsed[-1])
        return result

    def test_popen_failure(self):
        def fail():
            raise FileNotFoundError(errno.ENOENT, "fixed missing executable")

        published = []
        result = d.diagnose(fail, None, time.monotonic()+1, published.append)
        self.assertEqual((result["phase"], result["reason"], result["errno"]),
                         ("start", "launcher-start-failed", errno.ENOENT))
        self.assertNotIn("launcher_pid", result)
        self.assertEqual([item["event"] for item in result["events"]],
                         ["launch-attempt", "diagnosis", "report-ready"])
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
        self.assertEqual(result["streams_before_cleanup"], result["streams"])
        self.assertEqual(result["cleanup"]["launcher"], result["launcher_before_cleanup"])
        self.assertEqual([item["event"] for item in result["events"]][-5:],
                         ["diagnosis", "pre-cleanup-capture", "cleanup-started",
                          "cleanup-finished", "report-ready"])

    def test_natural_signal_not_a_cleanup_signal(self):
        result = self.run_case("import os, signal; os.kill(os.getpid(), signal.SIGTERM)")
        self.assertEqual(result["launcher_before_cleanup"], {"kind": "signal", "value": signal.SIGTERM})
        self.assertEqual(result["cleanup"]["launcher"], result["launcher_before_cleanup"])

    def test_exited_launcher_can_leave_an_unobserved_group_member(self):
        class NoProcfs(d.Observer):
            def scan(self, pid):
                return False

        script = ("import os,signal; child=os.fork(); "
                  "os._exit(7) if child else signal.pause()")
        result = self.run_case(script, observer=NoProcfs())
        self.assertEqual(result["launcher_before_cleanup"], {"kind": "exit", "value": 7})
        self.assertTrue(result["cleanup"]["group_signal_sent"])
        self.assertEqual(result["cleanup"]["tracked_count"], 0)
        self.assertFalse(result["streams_before_cleanup"]["stdout"]["eof"])
        self.assertTrue(result["streams"]["stdout"]["eof"])
        self.assertTrue(result["streams"]["stderr"]["eof"])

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

    def test_race_evidence_does_not_replace_timeout(self):
        class RaceObserver(d.Observer):
            def scan(self, pid):
                entry = self.seen.setdefault(pid, {"pid": pid})
                self.note_race(entry, "vanished")
                return False

        result = self.run_case("import time; time.sleep(20)", observer=RaceObserver(), seconds=.3)
        self.assertEqual((result["phase"], result["reason"]), ("timeout", "observation-deadline"))
        race, = (item for item in result["events"] if item["event"] == "observation-race-evidence")
        self.assertGreater(race["counts"]["candidate-vanished"], 0)

    def test_pre_cleanup_capture_error_still_reaps_launcher(self):
        observer = FixtureObserver()
        with patch.object(observer, "snapshot", side_effect=[OSError(errno.EIO, "capture"), []]):
            result = self.run_case("import time; time.sleep(20)", observer=observer, seconds=.3)
        self.assertEqual(result["capture_failure"]["errno"], errno.EIO)
        self.assertEqual(result["reason"], "readiness-deadline")
        self.assertEqual(result["cleanup"]["launcher"], {"kind": "signal", "value": signal.SIGKILL})
        self.assertTrue(result["cleanup"]["tracked_exit_verified"])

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
                with (patch.object(obs, "tree", return_value={41: 1}),
                      patch.object(d, "start_ticks", return_value=99),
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
                with (patch.object(obs, "tree", return_value={41: 1}),
                      patch.object(d, "start_ticks", return_value=99),
                      patch.object(d, "status", return_value={"PPid": "1"}),
                      patch.object(d.os, "pidfd_open", return_value=10),
                      patch.object(d, "exited", return_value=False),
                      patch.object(Path, "open", side_effect=OSError(code, "fixed procfs fault"))):
                    self.assertFalse(obs.scan(41))
                self.assertEqual(obs.seen[41]["result"], result)
                self.assertIsNone(obs.leaf)

    def test_exit_between_namespace_read_and_admission(self):
        obs = d.Observer()
        with (patch.object(obs, "tree", return_value={41: 1}),
              patch.object(d, "start_ticks", return_value=99),
              patch.object(d.os, "pidfd_open", return_value=10),
              patch.object(d, "exited", side_effect=[False, False, True]),
              patch.object(d, "status", return_value={"PPid": "1", "NSpid": "41 1"}),
              patch.object(Path, "open", return_value=io.BytesIO(b"/runtime/bin/python3.12\0/probe.py\0")),
              patch.object(d.os, "readlink", return_value="pid:[123]")):
            self.assertFalse(obs.scan(41))
        self.assertEqual(obs.seen[41]["result"], "pidfd-exited")
        self.assertIsNone(obs.leaf)

    def test_identity_change_during_pidfd_open_drops_handle(self):
        obs = d.Observer()
        with (patch.object(obs, "tree", return_value={41: 1}),
              patch.object(d, "start_ticks", side_effect=[99, 100]),
              patch.object(d.os, "pidfd_open", return_value=10),
              patch.object(d.os, "close") as close,
              patch.object(d, "exited", return_value=False)):
            self.assertFalse(obs.scan(41))
        close.assert_called_once_with(10)
        self.assertEqual(obs.seen[41]["result"], "pidfd-identity-race")
        self.assertEqual(obs.fds, {})

    def test_same_pid_namespace_is_not_admitted(self):
        obs = d.Observer()
        with (patch.object(obs, "tree", return_value={41: 1}),
              patch.object(d, "start_ticks", return_value=99),
              patch.object(d.os, "pidfd_open", return_value=10),
              patch.object(d, "exited", return_value=False),
              patch.object(d, "status", return_value={"PPid": "1", "NSpid": "41 1"}),
              patch.object(Path, "open", return_value=io.BytesIO(b"/runtime/bin/python3.12\0/probe.py\0")),
              patch.object(d.os, "readlink", return_value="pid:[123]")):
            with self.assertRaisesRegex(d.ObservationError, "pid-namespace-unverified"):
                obs.scan(41)
        self.assertIsNone(obs.leaf)

    def test_distinct_namespace_binds_only_the_matching_leaf(self):
        obs = d.Observer()

        def fake_status(path):
            return ({"PPid": "1", "NSpid": "40"} if path.parent.name == "40"
                    else {"PPid": "40", "NSpid": "41 1"})

        with (patch.object(obs, "tree", return_value={40: 1, 41: 40}),
              patch.object(d, "start_ticks", side_effect=[98, 98, 99, 99]),
              patch.object(d.os, "pidfd_open", side_effect=[10, 11]),
              patch.object(d, "exited", return_value=False),
              patch.object(d, "status", side_effect=fake_status),
              patch.object(Path, "open", side_effect=[io.BytesIO(b"launcher\0"),
                                                      io.BytesIO(b"/runtime/bin/python3.12\0/probe.py\0")]),
              patch.object(d.os, "readlink", side_effect=lambda path:
                           "pid:[100]" if str(path).startswith("/proc/self") else "pid:[123]")):
            self.assertTrue(obs.scan(40))
        self.assertEqual(obs.leaf, 41)
        self.assertEqual(obs.seen[41]["start_ticks"], 99)
        self.assertEqual(obs.fds, {40: 10, 41: 11})


class PreparedContractTests(unittest.TestCase):
    def test_outer_cleanup_checks_init_even_if_launcher_has_ended(self):
        old = Mock()
        proc = Mock()
        proc.poll.return_value = 7
        observer = Mock()
        observer.exited.side_effect = [False, True]
        with patch.object(start.select, "poll") as poll:
            start.stop_outer(old, observer, proc, init=11, launcher_fd=12)
        old.kill.assert_called_once_with(11, observer)
        proc.wait.assert_not_called()
        poll.return_value.register.assert_called_once_with(11, start.select.POLLIN)
        poll.return_value.poll.assert_called_once_with(3000)
        old.require.assert_called_once_with(True, "outer diagnostic namespace init exit unverified")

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
