"""P0 contract qualification. Run as a module to apply the suite-wide audit guard."""

from dataclasses import replace
import json
import os
from pathlib import Path
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

from .backend import Backend
from .contract import Admission, Cgroup, Domain, Session, Denied, OpenReceipt, Phase, Science
from .ledger import Ledger, LedgerError, canonical, digest
from .linux_draft import LinuxSystemdDraft
from .synthetic import SyntheticClock, SyntheticKernel, SyntheticPlatform


ROOT = Path("/tmp/opencode")
MEASUREMENTS = {"ledgers": 0, "files": 0, "final_bytes": 0, "written_bytes": 0, "max_ledger": 0}
OPERATIVE_ATTEMPTS = []


def operational_guard(event, arguments):
    if event == "open" and isinstance(arguments[0], (str, bytes)):
        path = os.fsdecode(arguments[0])
        blocked = path.startswith(("/sys/fs/cgroup", "/run/systemd", "/run/dbus"))
    else:
        blocked = event.startswith(("socket.", "subprocess.", "ctypes.")) or event in {
            "os.kill", "os.killpg", "os.posix_spawn", "os.system", "os.exec", "os.fork",
        }
    if blocked:
        OPERATIVE_ATTEMPTS.append(event)
        raise AssertionError(f"real operation attempted: {event}")


def permit():
    paths = ("/p0.slice", "/p0.slice/p0.service", "/p0.slice/p0.service/work")
    objects = tuple(Cgroup(path, 5, 12, 1000 + i, f"dir-{i}", f"events-{i}")
                    for i, path in enumerate(paths))
    domain = Domain(Session("test-machine", "test-boot", "original-run"), "job-1",
                    "p0.slice", "p0.service", "invocation-1", objects)
    return Admission("test-owner/decision-1", "test-token", "1" * 64, "2" * 64, domain, 50)


class ContractTests(unittest.TestCase):
    def setUp(self):
        private = tempfile.TemporaryDirectory(prefix="tq01-p0-", dir=ROOT)
        self.addCleanup(private.cleanup)
        self.path = Path(private.name) / "ledger"
        self.overwritten_bytes = 0
        self.clock = SyntheticClock(100)
        self.kernel = SyntheticKernel()
        self.admission = permit()
        self.platform = SyntheticPlatform(self.clock, self.kernel, self.admission)
        self.ledger = Ledger(self.path, initialize=True)
        self.addCleanup(self.ledger.close)
        self.addCleanup(self.measure)
        self.backend = Backend(self.ledger, self.clock, self.platform)

    def measure(self):
        files = list(self.path.glob("*.json"))
        size = sum(path.stat().st_size for path in files)
        MEASUREMENTS["ledgers"] += 1
        MEASUREMENTS["files"] += len(files)
        MEASUREMENTS["final_bytes"] += size
        MEASUREMENTS["written_bytes"] += size + self.overwritten_bytes
        MEASUREMENTS["max_ledger"] = max(MEASUREMENTS["max_ledger"], size)

    def begin(self):
        self.backend.begin(self.admission)

    def reopen(self):
        self.ledger.close()
        opened = Ledger(self.path)
        self.addCleanup(opened.close)
        return Backend(opened, self.clock, self.platform)

    def assert_hold(self):
        self.assertEqual(self.backend.state.phase, Phase.HOLD_UNRESOLVED)
        self.assertEqual(self.backend.state.science, Science.FAIL)
        self.assertTrue(self.kernel.retained)

    def test_P0_T01_regular_complete_closure(self):
        self.assertEqual(self.backend.state.phase, Phase.PREPARED)
        self.begin()
        self.assertEqual(self.backend.state.phase, Phase.RUNNING)
        self.clock.advance(200)
        self.kernel.exit_all()
        self.assertFalse(self.kernel.try_prune())
        self.assertTrue(self.backend.finish())
        self.assertEqual(self.backend.state.phase, Phase.CLOSED_VERIFIED)
        self.assertEqual(self.backend.state.science, Science.PASS)
        self.assertFalse(self.backend.state.late)
        self.assertEqual(self.platform.dispatches, [])
        self.assertTrue(self.kernel.try_prune())
        self.assertIsNone(self.reopen().ledger.problem)

    def test_P0_T02_missing_or_invalid_admission(self):
        with self.assertRaises(Denied):
            self.backend.begin(None)
        with self.assertRaises(Denied):
            self.backend.begin(replace(self.admission, owner_decision=""))
        self.platform.permit = None
        with self.assertRaises(Denied):
            self.begin()
        self.assertEqual(self.platform.started, 0)
        self.assertEqual(self.backend.state.science, Science.BLOCKED)

    def test_P0_T03_other_session(self):
        domain = self.admission.domain
        for field in ("target", "boot", "run"):
            with self.subTest(field=field), self.assertRaises(Denied):
                self.backend.begin(replace(self.admission, domain=replace(
                    domain, session=replace(domain.session, **{field: "different"}))))
        self.assertIsNone(self.kernel.domain)

    def test_P0_T04_other_domain_same_path(self):
        self.begin()
        self.kernel.exit_all()
        domain = self.admission.domain
        self.kernel.domain = replace(domain, objects=(
            replace(domain.objects[0], inode=9999), *domain.objects[1:]))
        self.assertFalse(self.backend.finish())
        self.assert_hold()
        self.assertEqual(self.platform.dispatches, [])

    def test_P0_T05_exact_absolute_boundary_and_delayed_commit(self):
        self.begin()
        self.assertEqual(self.backend.deadlines.t0, 50)
        self.clock.advance(6049)
        self.backend.poll()
        self.assertEqual(self.platform.dispatches, [])
        self.clock.advance(6050)
        self.assertEqual(self.platform.dispatches, [(self.admission.domain, "deadline", 6050)])
        opened = self.ledger.records[1]
        with self.assertRaises(Denied):
            self.platform.start_once(self.admission.domain, OpenReceipt(opened["binding"], opened["sha256"]))
        self.backend.poll()
        self.assertEqual(self.backend.state.phase, Phase.CLEANUP_PENDING)
        self.assertEqual(self.backend.state.stop.trigger, 6050)

    def test_P0_T06_blocked_inner_control(self):
        self.begin()
        self.kernel.birth(self.admission.domain.objects[-1])
        # No controller or backend call between birth and dispatch.
        self.clock.advance(8000)
        self.assertEqual(self.platform.dispatches[0][1:], ("deadline", 6050))
        self.assertEqual(self.backend.state.phase, Phase.RUNNING)
        self.backend.poll()
        self.assertEqual(self.backend.state.science, Science.FAIL)
        self.assertTrue(self.kernel.population(self.admission.domain.objects[0]))

    def test_P0_T07_supervisor_loss(self):
        self.begin()
        self.kernel.birth(self.admission.domain.objects[-1])
        self.clock.advance(4000)
        self.platform.lose_supervisor()
        self.assertEqual(self.platform.dispatches[0][1:], ("supervisor-loss", 4000))
        self.backend.poll()
        self.assertEqual(self.backend.state.phase, Phase.CLEANUP_PENDING)
        self.kernel.exit_all()
        self.assertTrue(self.backend.finish())
        self.assertEqual(self.backend.state.science, Science.FAIL)

    def test_P0_T08_stop_request_does_not_confirm_exit(self):
        self.begin()
        self.backend.fail()
        self.assertIsNotNone(self.backend.state.stop.acknowledged)
        self.assertFalse(self.kernel.processes[0].exited)
        self.assertFalse(self.backend.finish())
        self.assert_hold()

    def test_P0_T09_descendant_survives(self):
        self.begin()
        self.kernel.birth(self.admission.domain.objects[-1])
        self.kernel.exit_all()
        self.kernel.processes[-1].exited = self.kernel.processes[-1].reaped = False
        self.assertTrue(self.kernel.population(self.admission.domain.objects[0]))
        self.assertFalse(self.backend.finish())
        self.assert_hold()

    def test_P0_T10_no_kernel_population_proof(self):
        self.begin()
        self.kernel.exit_all()
        self.kernel.population_available = False
        self.assertFalse(self.backend.finish())
        self.assert_hold()

    def test_P0_T11_cgroup_path_disappeared(self):
        self.begin()
        self.kernel.exit_all()
        self.kernel.domain = None  # injected retention violation
        self.assertFalse(self.backend.finish())
        self.assert_hold()
        self.assertEqual(self.platform.dispatches, [])

    def test_P0_T12_late_physical_closure_preserves_fail(self):
        self.begin()
        self.clock.advance(6050)
        self.backend.poll()
        self.clock.advance(14050)
        self.backend.poll()
        self.assert_hold()
        self.kernel.exit_all()
        self.assertTrue(self.backend.finish())
        self.assertEqual(self.backend.state.phase, Phase.CLOSED_VERIFIED)
        self.assertEqual(self.backend.state.science, Science.FAIL)
        self.assertTrue(self.backend.state.late)

    def test_P0_T13_reopen_does_not_restart_or_reset_authority(self):
        self.begin()
        self.clock.advance(6000)
        reopened = self.reopen()
        self.assertIsNone(reopened.ledger.problem)
        self.assertEqual(reopened.state.phase, Phase.HOLD_UNRESOLVED)
        fresh = replace(self.admission, token="new", t0=6000, domain=replace(
            self.admission.domain, session=replace(self.admission.domain.session, run="new")))
        self.platform.permit = fresh
        with self.assertRaises(Denied):
            reopened.begin(fresh)
        self.clock.advance(6050)
        self.assertEqual(self.platform.dispatches[0][1:], ("deadline", 6050))
        self.assertEqual(self.platform.started, 1)

    def test_P0_T14_partial_update_preserves_prefix_and_interlock(self):
        def partial(kind, stage, stream, data):
            if kind == "started" and stage == "before_write":
                stream.write(data[:19])
                raise OSError("injected ledger interruption")

        self.ledger.fault = partial
        with self.assertRaises(LedgerError):
            self.begin()
        self.assert_hold()
        self.assertEqual(len((self.path / "0002.json").read_bytes()), 19)
        self.assertEqual(self.platform.dispatches[0][1], "persistence")
        reopened = self.reopen()
        self.assertIsNotNone(reopened.ledger.problem)
        with self.assertRaises(Denied):
            reopened.begin(self.admission)

    def test_P0_T15_rehashed_but_contradictory_evidence(self):
        self.begin()
        self.kernel.exit_all()
        self.assertTrue(self.backend.finish())
        record_path = self.path / "0004.json"
        self.overwritten_bytes += record_path.stat().st_size
        record = json.loads(record_path.read_bytes())
        self.assertEqual(record["kind"], "candidate")
        record["body"]["closure"]["after"]["invocation"] = "other"
        record["size"] = len(canonical(record["body"]))
        record.pop("sha256")
        record["sha256"] = digest(record)
        record_path.write_bytes(canonical(record))
        reopened = self.reopen()
        self.assertIn("contradictory closure domain", reopened.ledger.problem)
        self.assertEqual(reopened.state.phase, Phase.HOLD_UNRESOLVED)

    def test_P0_T16_no_automatic_or_duplicate_start(self):
        self.begin()
        with self.assertRaises(Denied):
            self.begin()
        self.kernel.exit_all()
        self.assertTrue(self.backend.finish())
        with self.assertRaises(Denied):
            self.begin()
        reopened = self.reopen()
        with self.assertRaises(Denied):
            reopened.begin(self.admission)
        self.assertEqual(self.platform.started, 1)

    def test_P0_T17_direct_operations_fail_closed(self):
        port = LinuxSystemdDraft()
        for name in ("authorized", "arm", "stage_held", "start_once", "stop_status",
                     "stop", "observe", "release"):
            with self.subTest(operation=name), self.assertRaises(Denied):
                getattr(port, name)(self.admission.domain)
        with self.assertRaises(Denied):
            Backend(self.ledger, self.clock, None)

    def test_P0_T18_only_injected_platform_operations(self):
        # Trap Linux-draft use on the normal entry path in addition to the audit guard.
        with patch.object(LinuxSystemdDraft, "start_once", side_effect=AssertionError):
            self.begin()
            self.backend.fail()
            self.kernel.exit_all()
            self.assertTrue(self.backend.finish())
        self.assertEqual(OPERATIVE_ATTEMPTS, [])

    def test_ack_loss_even_if_bytes_are_visible(self):
        self.begin()
        self.kernel.exit_all()

        def lose_ack(kind, stage, stream, data):
            if kind == "closed" and stage == "after_directory_sync":
                raise OSError("injected lost closure acknowledgement")

        self.ledger.fault = lose_ack
        with self.assertRaises(LedgerError):
            self.backend.finish()
        self.assert_hold()
        self.assertIsNone(self.reopen().ledger.problem)

    def test_sync_crosses_exclusive_cleanup_boundary(self):
        self.begin()
        self.backend.fail()  # t_stop=100; C=8100, independent of fallback.
        self.kernel.exit_all()

        def delay(kind, stage, stream, data):
            if kind == "candidate" and stage == "after_directory_sync":
                self.clock.advance(8100)

        self.ledger.fault = delay
        self.assertTrue(self.backend.finish())
        self.assertTrue(self.backend.state.late)
        self.assertEqual(self.backend.state.science, Science.FAIL)

    def test_empty_population_is_not_reaping_or_eof(self):
        self.begin()
        self.kernel.exit_all()
        self.kernel.processes[0].reaped = False
        self.kernel.streams["status-pipe"] = False
        self.assertFalse(self.kernel.population(self.admission.domain.objects[0]))
        self.assertFalse(self.backend.finish())
        self.assert_hold()

    def test_stop_without_ack_is_not_verified(self):
        self.begin()
        self.platform.ack_stop = False
        self.backend.fail()
        self.kernel.exit_all()
        self.assertFalse(self.backend.finish())
        self.assert_hold()

    def test_missing_ledger_and_second_writer_are_closed(self):
        contender = Ledger(self.path)
        self.addCleanup(contender.close)
        self.assertIsNotNone(contender.problem)
        missing = Ledger(self.path / "missing")
        self.addCleanup(missing.close)
        with self.assertRaises(Denied):
            Backend(missing, self.clock, self.platform).begin(self.admission)

    def test_open_sync_delays_start_through_fallback(self):
        def delay(kind, stage, stream, data):
            if kind == "open" and stage == "after_directory_sync":
                self.clock.advance(6050)

        self.ledger.fault = delay
        with self.assertRaises(Denied):
            self.begin()
        self.assertEqual(self.platform.started, 0)
        self.assertEqual(self.backend.state.phase, Phase.HOLD_UNRESOLVED)

    def test_missing_science_evidence_does_not_prevent_physical_closure(self):
        self.begin()
        self.kernel.exit_all()
        self.platform.science_ok = False
        self.assertTrue(self.backend.finish())
        self.assertEqual(self.backend.state.phase, Phase.CLOSED_VERIFIED)
        self.assertEqual(self.backend.state.science, Science.FAIL)

    def test_domain_replaced_during_final_sync_does_not_release_retention(self):
        self.begin()
        self.kernel.exit_all()

        def replace_domain(kind, stage, stream, data):
            if kind == "closed" and stage == "after_directory_sync":
                self.kernel.domain = replace(self.kernel.domain, generation="replacement")

        self.ledger.fault = replace_domain
        self.assertFalse(self.backend.finish())
        self.assert_hold()
        self.assertIsNone(self.backend.state.confirmed_at)

    def test_fallback_is_independent_of_missing_early_stop_ack(self):
        self.begin()
        self.platform.ack_stop = False
        self.backend.fail()
        self.assert_hold()
        self.platform.ack_stop = True
        self.clock.advance(6050)
        self.assertEqual(self.platform.dispatches[-1][1:], ("deadline", 6050))
        self.backend.poll()
        self.assertEqual(self.backend.state.stop.trigger, 100)
        self.kernel.exit_all()
        self.assertTrue(self.backend.finish())
        self.assertEqual(self.backend.state.science, Science.FAIL)

    def test_closure_requires_bound_birth_and_eof(self):
        self.begin()
        self.kernel.exit_all()
        original_observe = self.platform.observe
        proof = original_observe(self.admission.domain)
        with patch.object(self.platform, "observe", return_value=replace(
                proof, inventory=(), exits=(), streams=(), eof=())):
            self.assertFalse(self.backend.finish())
        self.assert_hold()


if __name__ == "__main__":
    sys.addaudithook(operational_guard)
    tasks_before = len(os.listdir("/proc/self/task"))
    start = time.perf_counter()
    result = unittest.main(verbosity=2, exit=False).result
    print(f"runtime={sys.version.split()[0]} wall_seconds={time.perf_counter() - start:.6f} "
          f"test_processes=1 tasks_before={tasks_before} "
          f"tasks_after={len(os.listdir('/proc/self/task'))} "
          f"real_operation_attempts={len(OPERATIVE_ATTEMPTS)} {MEASUREMENTS}", flush=True)
    sys.exit(not result.wasSuccessful() or bool(OPERATIVE_ATTEMPTS))
