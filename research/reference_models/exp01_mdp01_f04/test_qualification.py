"""F04-T01–T20, with short real Linux waits and controlled faults; no W0."""

import errno
import os
from pathlib import Path
import resource
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

from ..exp01_mdp01_f01 import communication as wire, persistence as legacy, sources
from ..exp01_mdp01_f02 import transport
from ..exp01_mdp01_f03 import storage, test_persistence as fixtures
from . import budget, run_debian
from .supervisor import Supervisor, timer


def idle(_):
    signal.pause()
    raise AssertionError("unexpected wakeup")


def escaped(_):
    if os.fork() == 0:
        os.setsid()
        idle(None)
    return {"controller": "exited with a separate-session child"}


def bounded_population(_):
    for _ in range(2):
        if os.fork() == 0:
            idle(None)
    idle(None)


def memory_probe(_):
    import mmap

    before = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    resource.setrlimit(resource.RLIMIT_AS, (64 * budget.MIB,) * 2)
    try:
        mapping = mmap.mmap(-1, 96 * budget.MIB)
    except OSError as error:
        if error.errno != errno.ENOMEM:
            raise
        return {"errno": error.errno, "rss_before_kib": before,
                "rss_after_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
    mapping.close()
    raise AssertionError("virtual reservation unexpectedly allowed")


def real_pipe_fault(program):
    process = subprocess.Popen([sys.executable, "-I", "-S", "-B", "-c", program],
                               stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                               stderr=subprocess.PIPE, start_new_session=True, bufsize=0)
    record = {"stdout_bytes": 0, "stderr_bytes": 0}
    pipes = transport.Pipes(process, record)
    try:
        pipes.open()
        end = time.monotonic() + 1
        return pipes.exchange(b"x\n", lambda _: None, lambda: None, end, end)
    finally:
        process.kill()
        process.wait(timeout=1)
        pipes.close()


class Qualification(unittest.TestCase):
    def assert_clean_hold(self, result, reason):
        self.assertEqual(result["status"], "HOLD")
        phase = result["phases"][0]
        self.assertIn(reason, phase["reason"])
        self.assertIsNotNone(phase["stop_requested_ms"])
        self.assertTrue(phase["cleanup_confirmed"], phase)
        return phase

    def expire(self):
        return budget.Lease(timer().now() - 10, 5, 100)

    def session(self):
        location = storage.Location()
        case, _ = location.new("T01")
        admission = budget.Admission(budget.Lease(timer().now(), 4000, 1000), 1)
        stub = fixtures.FixtureEndpoint()
        session = run_debian.Session(location, case, stub, admission)
        stub.model = session.model
        self.addCleanup(lambda: session.interrupt() if session.status == "ACTIVE" else None)
        return session, stub

    def test_T01_regular(self):
        def finish(lease):
            gate = budget.Admission(lease, 8)
            for _ in range(8):
                gate.step()
                gate.launch(b"request")
                gate.launch(b"update")
            return {"steps": gate.attempts, "starts": gate.starts}

        result = Supervisor(work_ms=1500, cleanup_ms=500).run(finish)
        self.assertEqual(result["status"], "COMPLETE")
        self.assertEqual(result["phases"][0]["message"], {"steps": 8, "starts": 16})

    def test_T02_step_ceiling_stops_session(self):
        session, stub = self.session()
        session.step(fixtures.BEFORE)
        with self.assertRaisesRegex(sources.Hold, "step ceiling"):
            session.step(fixtures.BEFORE)
        self.assertEqual(stub.calls, [0, 1])
        self.assertEqual(fixtures.terminal(session)["steps"], 1)
        self.assertEqual(fixtures.terminal(session)["status"], "HOLD")

    def test_T03_no_33rd_attempt(self):
        gate = budget.Admission(budget.Lease(timer().now()), 32)
        for _ in range(32):
            gate.step()
            gate.launch(b"x")
            gate.launch(b"x")
        with self.assertRaisesRegex(sources.Hold, "step ceiling"):
            gate.step()
        with self.assertRaisesRegex(sources.Hold, "held"):
            gate.launch(b"x")
        self.assertEqual((gate.attempts, gate.starts), (32, 64))

    def test_T04_deadline_before_request(self):
        gate = budget.Admission(self.expire(), 8)
        with self.assertRaisesRegex(sources.Hold, "work deadline"):
            gate.step()
        self.assertEqual((gate.attempts, gate.starts), (0, 0))

    def test_T05_deadline_during_real_communication(self):
        work = Path(tempfile.mkdtemp(prefix="mdp01-f04-t05-", dir="/tmp/opencode"))
        marker = work / "request-seen"

        def busy(_):
            return real_pipe_fault(
                f"import os, signal; os.write(1, {transport.READY!r}); "
                f"data = os.read(0, 3); open({str(marker)!r}, 'xb').write(data); signal.pause()")

        result = Supervisor(work_ms=450, cleanup_ms=900).run(busy)
        phase = self.assert_clean_hold(result, "work deadline")
        self.assertEqual(marker.read_bytes(), b"x\n")
        self.assertGreaterEqual(phase["stop_requested_ms"], result["work_end_ms"])
        self.assertEqual(phase["root_wait"][0], -signal.SIGKILL)

    def test_T06_controller_blocked(self):
        result = Supervisor(work_ms=100, cleanup_ms=900).run(idle)
        phase = self.assert_clean_hold(result, "work deadline")
        self.assertIsNotNone(phase["first_signal_batch_ms"])
        self.assertLess(phase["root_wait"][1], result["total_end_ms"])

    def test_T07_learner_failure(self):
        result = Supervisor(work_ms=1000, cleanup_ms=500).run(
            lambda _: real_pipe_fault("raise SystemExit(8)"))
        phase = self.assert_clean_hold(result, "nonzero child exit")
        self.assertIn("missing complete response", phase["message"]["detail"])

    def test_T08_observed_process_overflow(self):
        result = Supervisor(work_ms=800, cleanup_ms=800, tasks=3).run(bounded_population)
        self.assert_clean_hold(result, "observed task ceiling")
        self.assertGreaterEqual(result["observed"]["peak_sampled_tasks_including_supervisor"], 4)

    def test_T09_kernel_virtual_memory_limit(self):
        result = Supervisor(work_ms=1000, cleanup_ms=500).run(memory_probe)
        self.assertEqual(result["status"], "COMPLETE")  # the probe expected ENOMEM
        self.assertEqual(result["phases"][0]["message"]["errno"], errno.ENOMEM)

    def test_T10_oversize_wire_message(self):
        gate = budget.Admission(budget.Lease(timer().now()), 1)
        gate.step()
        with self.assertRaisesRegex(sources.Hold, "bootstrap bound"):
            gate.launch(b"x" * (transport.FRAME_BYTES + 1))
        self.assertEqual(gate.starts, 0)
        result = Supervisor(work_ms=1000, cleanup_ms=500).run(
            lambda _: real_pipe_fault("import os; os.write(1, b'x' * 2049)"))
        phase = self.assert_clean_hold(result, "nonzero child exit")
        self.assertIn("readiness bound", phase["message"]["detail"])

    def test_T11_evidence_reservation_and_oversize_intent(self):
        with self.assertRaisesRegex(sources.Hold, "before creation"):
            budget.EvidenceReservation(8, bytes_available=1, files_available=1024)
        session, stub = self.session()
        fixtures.t16(session, stub)

    def test_T12_commit_failure(self):
        session, stub = self.session()
        fixtures.t18(session, stub)

    def test_T13_checkpoint_publication_failure(self):
        session, stub = self.session()
        fixtures.t09(session, stub)

    def test_T14_terminal_hold_refuses_additional_update(self):
        session, stub = self.session()
        with patch.object(session._writer, "confirm", side_effect=OSError(errno.EIO, "commit fault")):
            with self.assertRaises(OSError):
                session.step(fixtures.BEFORE)
        with self.assertRaisesRegex(sources.Hold, "held"):
            session.step(fixtures.BEFORE)
        with self.assertRaisesRegex(sources.Hold, "held"):
            session._endpoint.exchange(b'{"kind":"update"}\n')
        self.assertEqual(stub.calls, [0])
        self.assertFalse((session.evidence.root / legacy.checkpoint_name(1)).exists())

    def test_T15_descendant_in_separate_session(self):
        result = Supervisor(work_ms=1200, cleanup_ms=900).run(escaped)
        phase = self.assert_clean_hold(result, "remaining descendants")
        self.assertIn(-signal.SIGKILL, phase["waited"].values())

    def test_T16_wait_and_pipe_eof(self):
        result = Supervisor(work_ms=1000, cleanup_ms=500).run(lambda _: {"closed": True})
        phase = result["phases"][0]
        self.assertTrue(phase["control_eof"] and phase["cleanup_confirmed"])
        self.assertEqual(phase["root_wait"][0], 0)

    def test_T17_missing_cleanup_proof(self):
        from .supervisor import PhaseIO

        with patch.object(PhaseIO, "drain", return_value=None):
            result = Supervisor(work_ms=80, cleanup_ms=50).run(lambda _: {"closed": True})
        phase = result["phases"][0]
        self.assertEqual(result["status"], "HOLD")
        self.assertEqual(phase["root_wait"][0], 0)
        self.assertFalse(phase["cleanup_confirmed"])

    def test_T18_total_deadline_including_publication(self):
        def stuck(lease, _result):
            idle(lease)

        supervisor = Supervisor(work_ms=100, cleanup_ms=90)
        result = supervisor.run(lambda _: {"closed": True}, publish=stuck)
        self.assertEqual(result["status"], "HOLD")
        phase = result["publication"]
        self.assertFalse(phase["cleanup_confirmed"])
        self.assertGreaterEqual(phase["checked_ms"], result["total_end_ms"])
        # A late termination is not reclassified if the child needs one more scheduling turn.
        for _ in range(50):
            try:
                if os.waitpid(phase["root_pid"], os.WNOHANG)[0]:
                    break
            except ChildProcessError:
                break
            time.sleep(0.01)
        else:
            self.fail("controlled short-lived publication child was not reaped")

    def test_T19_no_resume(self):
        calls = []
        supervisor = Supervisor(work_ms=1000, cleanup_ms=500)
        supervisor.run(lambda _: {"first": True})
        with self.assertRaisesRegex(sources.Hold, "no resume or retry"):
            supervisor.run(calls.append)
        self.assertFalse(calls)
        with self.assertRaisesRegex(sources.Hold, "no automatic"):
            run_debian.adapter.resume()

    def test_T20_no_actual_exploration(self):
        with self.assertRaisesRegex(sources.Hold, "NOT AUTHORIZED"):
            run_debian.adapter.launch()
        path = Path(run_debian.__file__)
        result = subprocess.run([sys.executable, "-I", "-S", "-B", str(path), "--w0"],
                                capture_output=True, timeout=3, check=False)
        self.assertEqual(result.returncode, 2)
        self.assertIn(b"NOT AUTHORIZED", result.stderr)

    def test_wire_manifest_binding_regression(self):
        files = sources.verify_sources()[1]
        journal = sources.load(sources.JOURNAL, files)
        uuid = "EXP-F02-SYNTHETIC-MDP01-" + "0" * 32
        manifest = journal.digest(journal.manifest(uuid))
        request = wire.encode({"session": manifest})
        response = wire.encode({"session": manifest, "body": {"kind": "PROPOSAL"}})
        record = {"session": manifest, "seq": 0, "accepted": True, "cleanup_complete": True,
                  "stdout_eof": True, "stderr_eof": True, "stdin_closed": True, "exitcode": 0,
                  "launcher_group_empty": True, "stderr_bytes": 0, "reaped_pids": [100, 101],
                  "processes": {"100": {}, "101": {}}, "request_sha256": sources.sha(request),
                  "response_sha256": sources.sha(response)}
        raw = wire.encode(record)
        self.assertEqual(run_debian.check_process_report(journal, raw, sources.sha(raw),
                                                        0, request, response), record)
        foreign = wire.encode(record | {"session": uuid})
        with self.assertRaisesRegex(sources.Hold, "not bound"):
            run_debian.check_process_report(journal, foreign, sources.sha(foreign), 0, request, response)


if __name__ == "__main__":
    unittest.main()
