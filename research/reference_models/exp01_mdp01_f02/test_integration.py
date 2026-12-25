"""Contract faults (stand-ins) and real pipe tests (no isolation claims)."""

import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

from ..exp01_mdp01_f01 import communication as wire
from ..exp01_mdp01_f01 import environment, persistence as store, sources
from . import adapter, contract, linux, qualify, transport


class ContractPeer:
    """Deliberate in-process test double, never used by the Debian entry point."""

    def __init__(self):
        self.requests = []
        self.mutate = lambda result: result

    def run(self, raw, *, mode, deadline, verify):
        self.requests.append(wire.decode(raw))
        result = self.mutate(contract.answer(wire, self.model, raw))
        verify(result)
        return result


class ControllerContract(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(tempfile.mkdtemp(prefix="mdp01-f02-contract-",
                                        dir=os.environ.get("MDP01_TMP", "/tmp/opencode")))
        (cls.root / "reference").mkdir(mode=0o700)
        print("Retained contract fixtures:", cls.root, flush=True)

    def make(self, steps=1):
        peer = ContractPeer()
        run = adapter.Session(self.root, peer, steps=steps, deadline=time.monotonic() + 10)
        peer.model = run.model
        self.addCleanup(lambda: run.interrupt() if run.status == "ACTIVE" else None)
        return run, peer

    def check_hold(self, run, peer, requests):
        self.assertEqual(run.status, "HOLD")
        for operation in (lambda: run.step("plain"), run.finish):
            with self.assertRaises(sources.Hold):
                operation()
        self.assertEqual(len(peer.requests), requests)

    def test_t01_t19_exact_historical_source_binding(self):
        _, files = linux.pinned()
        sources.verify_baselines()
        self.assertEqual(sources.sha(files[sources.LEARNER]),
                         "f22a4218720857819b98ece9c23b0a37eeeebcede0d3fe9211cb5d31a5a2fe99")
        for path, data in files.items():
            if sources.git("ls-files", str(path)).strip():
                self.assertEqual(sources.git("show", f"{sources.BASELINES[-1][1]}:{path}"), data)

    def test_t03_start_failure_latches_hold_without_fallback(self):
        run, peer = self.make()
        with patch.object(peer, "run", side_effect=OSError("launcher failed")) as start:
            with self.assertRaisesRegex(OSError, "launcher failed"):
                run.step("plain")
            self.check_hold(run, peer, 0)
            self.assertEqual(start.call_count, 1)
        self.assertEqual(run.environment.dispatched, 0)

    def test_t09_malformed_and_oversized_reply(self):
        for raw in (b'{ "body": {} }\n', b'{"a":1,"a":2}\n', b" " * 2048 + b"\n"):
            with self.subTest(raw=raw[:30]):
                run, peer = self.make()
                peer.mutate = lambda _, raw=raw: raw
                with self.assertRaises(sources.Hold):
                    run.step("plain")
                self.check_hold(run, peer, 1)

    def test_t10_session_head_sequence_request_and_model_binding(self):
        for field in ("session", "head", "seq", "request_sha256", "model_hash"):
            with self.subTest(field=field):
                run, peer = self.make()

                def corrupt(raw):
                    reply = wire.decode(raw)
                    if field == "model_hash":
                        reply["body"][field] = "0" * 64
                    else:
                        reply[field] = 9 if field == "seq" else "0" * 64
                    return wire.encode(reply)

                peer.mutate = corrupt
                with self.assertRaises(sources.Hold):
                    run.step("plain")
                self.check_hold(run, peer, 1)
                self.assertEqual(run.environment.dispatched, 0)

    def test_t12_no_update_without_commit(self):
        run, peer = self.make()
        with (patch.object(run._writer, "confirm"), patch.object(run.evidence, "sync_commit"),
              self.assertRaisesRegex(sources.Hold, "unresolved durable intent")):
            run.step("plain")
        self.check_hold(run, peer, 1)

    def test_t13_receipt_tampering_after_gate_is_detected_before_process_start(self):
        run, peer = self.make()
        authorize = store.CommitGate.authorize

        def tamper(gate, after):
            head = authorize(gate, after)
            receipt = run.evidence.journal_root / "receipts/0001.json"
            receipt.write_bytes(receipt.read_bytes().replace(b'"after":"plain"', b'"after":"marked"'))
            return head

        with (patch.object(store.CommitGate, "authorize", tamper),
              self.assertRaisesRegex(sources.Hold, "receipt mismatch")):
            run.step("plain")
        self.check_hold(run, peer, 1)
        self.assertTrue((run.evidence.journal_root / "receipts/0001.json").exists())

    def test_t14_duplicate_update_is_refused_and_commit_preserved(self):
        run, peer = self.make()
        original = run._endpoint.exchange

        def duplicate(raw):
            result = original(raw)
            return original(raw) if wire.decode(raw)["seq"] == 1 else result

        with (patch.object(run._endpoint, "exchange", duplicate),
              self.assertRaisesRegex(sources.Hold, "sequence")):
            run.step("plain")
        self.check_hold(run, peer, 2)
        self.assertTrue((run.evidence.journal_root / "receipts/0001.json").exists())
        self.assertFalse((run.evidence.root / store.checkpoint_name(1)).exists())

    def test_update_abort_keeps_verified_commit_without_checkpoint(self):
        run, peer = self.make()
        real = peer.run

        def abort(raw, **kwargs):
            if wire.decode(raw)["request"]["seq"] == 1:
                raise sources.Hold("missing complete response")
            return real(raw, **kwargs)

        with patch.object(peer, "run", side_effect=abort):
            with self.assertRaisesRegex(sources.Hold, "missing complete response"):
                run.step("plain")
        self.check_hold(run, peer, 1)
        receipt = run.evidence.journal_root / "receipts/0001.json"
        self.assertTrue(receipt.exists())
        self.assertFalse((run.evidence.root / store.checkpoint_name(1)).exists())

    def test_t18_exact_eight_and_no_private_fixture_payload(self):
        run, peer = self.make(8)
        for before, _ in environment.EIGHT:
            run.step(before)
        self.assertEqual(run.finish(), run.state)
        self.assertEqual(qualify.exact_reference(self.root / "reference", run),
                         run.state.fingerprint())
        for index, value in enumerate(peer.requests):
            self.assertEqual(set(value), {"request", "cells"})
            self.assertEqual(value["request"]["seq"], index)
            self.assertEqual("after" in value["request"]["body"], bool(index % 2))
        self.assertEqual(len(peer.requests), 16)

    def test_t20_launch_resume_and_bad_scope_are_refused(self):
        for entry in (adapter.launch, adapter.resume):
            with self.assertRaises(sources.Hold):
                entry()
        with self.assertRaises(sources.Hold):
            adapter.Session(self.root, ContractPeer(), steps=32, deadline=time.monotonic() + 10)

    def test_bootstrap_wrong_prior_model_fingerprint(self):
        run, _ = self.make()
        s, model = run.state, run.model
        raw = wire.request(model, s, 0, model.proposal_frame(s, "plain"))
        packed = wire.decode(contract.pack(wire, model, s, raw))
        packed["request"]["body"]["model_hash"] = "0" * 64
        with self.assertRaisesRegex(model.Hold, "model state|binding"):
            contract.answer(wire, model, wire.encode(packed))


class PipeProcess(unittest.TestCase):
    """Actual kernel pipes and child exits with a fixed non-learner stub."""

    def exchange(self, reply, *, exitcode=0, withhold=False, late=False, missing_reap=False):
        code = ("import os, sys\n"
                f"if not {withhold!r}: os.write(1, {contract.READY!r})\n"
                "while os.read(0, 2048): pass\n"
                f"if {late!r}: __import__('time').sleep(5)\n"
                f"os.write(1, {reply!r})\n"
                f"sys.exit({exitcode})\n")
        with subprocess.Popen([sys.executable, "-I", "-S", "-B", "-c", code],
                              stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                              stderr=subprocess.PIPE, start_new_session=True, bufsize=0) as proc:
            self.record = dict(stdout_bytes=0, stderr_bytes=0, stdout_eof=False, stderr_eof=False)
            pipes = transport.Pipes(proc, self.record)
            _, files = linux.pinned()
            historic = sources.load(linux.MODELS / "exp01_g02_f04/controller.py", files)
            self.record.update(processes={}, reaped_pids=[])
            observer = linux.Observation(proc, historic, self.record)
            failed = True
            try:
                observer.capture()
                pipes.open()
                deadline = time.monotonic() + (0.25 if withhold or late else 3)
                result = pipes.exchange(b"{}\n", lambda report: self.assertEqual(report, b""),
                                        lambda: None, deadline, deadline)
                failed = False
                return result
            finally:
                try:
                    if missing_reap:
                        os.close(observer.fds.pop(proc.pid))
                    pipes.stop(observer, time.monotonic() + 3, failed=failed)
                finally:
                    self.record["exitcode"] = proc.returncode
                    observer.close()
                    pipes.close()

    def test_t08_real_eof_and_wait(self):
        self.assertEqual(self.exchange(b"{}\n"), b"{}\n")
        self.assertTrue(self.record["stdout_eof"] and self.record["stderr_eof"])
        self.assertEqual(self.record["exitcode"], 0)
        self.assertEqual(len(self.record["reaped_pids"]), 1)

    def test_t09_oversized_real_pipe_response(self):
        with self.assertRaisesRegex(sources.Hold, "response bound"):
            self.exchange(b"x" * 2048 + b"\n")
        self.assertTrue(self.record["stdout_eof"] and self.record["stderr_eof"])
        self.assertEqual(len(self.record["reaped_pids"]), 1)

    def test_t11_double_reply_and_late_start(self):
        with self.assertRaisesRegex(sources.Hold, "duplicate"):
            self.exchange(b"{}\n{}\n")
        with self.assertRaisesRegex(sources.Hold, "deadline"):
            self.exchange(b"{}\n", withhold=True)
        with self.assertRaisesRegex(sources.Hold, "deadline"):
            self.exchange(b"{}\n", late=True)
        self.assertTrue(self.record["stdout_eof"] and self.record["stderr_eof"])
        self.assertEqual(len(self.record["reaped_pids"]), 1)

    def test_t15_abort_partial_and_nonzero_after_reply(self):
        with self.assertRaisesRegex(sources.Hold, "missing complete"):
            self.exchange(b"{", exitcode=8)
        self.assertEqual(self.record["exitcode"], 8)
        with self.assertRaisesRegex(sources.Hold, "nonzero"):
            self.exchange(b"{}\n", exitcode=8)
        self.assertEqual(self.record["exitcode"], 8)

    def test_t17_missing_reaping_evidence_refuses_completion(self):
        with self.assertRaisesRegex(sources.Hold, "identity missing"):
            self.exchange(b"{}\n", missing_reap=True)
