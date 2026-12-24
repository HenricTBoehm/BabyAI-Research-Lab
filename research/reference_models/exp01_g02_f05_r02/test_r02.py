"""Offline contract tests. No namespace launch or actual W0 dispatch."""
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import patch

import controller as c

H = c.Harness()
P, A, J = H.p, H.a, H.j
TOKEN, BINDING = "a"*64, "b"*64


class Frames(unittest.TestCase):
    def test_valid_prefix_and_no_future_fields(self):
        req = P.request(TOKEN, BINDING, A.SCRIPT[:2], "PROPOSE", "marked")
        self.assertEqual(P.parse(P.encode(req)), req)
        self.assertEqual(req["seq"], 5)
        for field in ("fixture", "private_state", "future", "outcome", "seed", "script"):
            with self.subTest(field=field), self.assertRaises(P.Hold):
                P.parse(P.encode({**req, field: "plain"}))
        with self.assertRaises(P.Hold):
            P.parse(P.encode({**req, "observation": "plain"}))

    def test_malformed_and_oversized_frames(self):
        for raw in (b"", b"{}\n", b'{"a":1,"a":1}\n', b'{ "a":1}\n', b"\xff\n",
                    b"{"*2048+b"\n", b"{}\n{}\n"):
            with self.subTest(raw=raw[:40]), self.assertRaises(P.Hold):
                P.parse(raw)

    def test_prefix_and_oracle(self):
        model, action = A.oracle(P, TOKEN, (), "plain")
        self.assertEqual((model["steps"], action), (0, "observe"))
        raw = A.checkpoint(P, TOKEN, BINDING, A.SCRIPT)
        model, action = A.oracle(P, TOKEN, A.SCRIPT)
        self.assertIsNone(action)
        self.assertEqual(model["head"], list(P.records(TOKEN, A.SCRIPT))[-1][1])
        self.assertEqual(P.decode(raw)["model_sha256"], P.digest(model))
        with self.assertRaises(P.Hold):
            A.oracle(P, TOKEN, [("plain", "switch", "plain")])

    def test_stale_and_duplicate_responses(self):
        req = P.request(TOKEN, BINDING, (), "PROPOSE", "plain")
        model, action = A.oracle(P, TOKEN, (), "plain")
        expected = P.response(req, model["head"], P.digest(model), action)
        gate = c.Exchange(P, req, expected)
        for field, value in (("binding", "c"*64), ("seq", 0), ("action", "explore")):
            with self.subTest(field=field), self.assertRaises(c.Hold):
                gate.verify_response(P.encode({**expected, field: value}), req)
        gate.verify_response(P.encode(expected), req)
        with self.assertRaises(c.Hold):
            gate.verify_response(P.encode(expected), req)


class SessionTests(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root = Path(work.name)
        self.s = A.Session(H, P, self.root, TOKEN, BINDING, time.monotonic()+20)
        self.writer = J.SyntheticJournal.create(self.s.jroot, self.s.name)
        self.addCleanup(self.writer.close)
        self.calls = []
        self.run = lambda req, expected: self.calls.append(req["kind"])

    def kernel(self, state, action):
        n = len(self.s.prefix)
        locations = (0, 1, 1, 2, 0, 0, 1, 4)
        self.assertEqual(action, A.SCRIPT[n][1])
        audit = J.audit(self.s.jroot, self.s.name)
        self.assertEqual(audit.status, "HOLD")
        return locations[n], H.fixture.ObservationFrame(A.SCRIPT[n][2], P.ACTIONS)

    def test_fixed_vector_checkpoint_and_ninth_attempt(self):
        with patch.object(H.fixture, "_transition_spec", side_effect=self.kernel) as kernel:
            for _ in A.SCRIPT:
                self.s.step(self.writer, self.run)
            self.s.exchange(self.run, "FINAL-REPLAY")
            self.assertEqual(self.calls, ["PROPOSE", "VERIFY-PREFIX"]*8+["FINAL-REPLAY"])
            self.assertEqual((self.s.attempts, len(self.s.anchors), kernel.call_count), (8, 8, 8))
            with self.assertRaisesRegex(P.Hold, "attempt cap"):
                self.s.step(self.writer, self.run)
            self.assertEqual(kernel.call_count, 8)

    def test_prepare_failure_never_dispatches(self):
        with (patch.object(self.writer, "prepare", side_effect=RuntimeError("prepare"))
              , patch.object(H.fixture, "_transition_spec") as kernel):
            with self.assertRaisesRegex(RuntimeError, "prepare"):
                self.s.step(self.writer, self.run)
            kernel.assert_not_called()
        self.assertEqual((self.s.mode, self.s.attempts, self.calls), ("HOLD", 1, ["PROPOSE"]))

    def test_wrong_observation_or_fixed_action_is_not_dispatched(self):
        self.s.private = 1
        with patch.object(H.fixture, "_transition_spec") as kernel:
            with self.assertRaisesRegex(P.Hold, "private observation"):
                self.s.step(self.writer, self.run)
            kernel.assert_not_called()

    def test_wrong_fixed_action_is_not_dispatched(self):
        wrong = (("plain", "switch", "plain"), *A.SCRIPT[1:])
        with patch.object(A, "SCRIPT", wrong), patch.object(H.fixture, "_transition_spec") as kernel:
            with self.assertRaisesRegex(P.Hold, "fixed action"):
                self.s.step(self.writer, self.run)
            kernel.assert_not_called()

    def test_wrong_kernel_result_retains_pending(self):
        bad = H.fixture.ObservationFrame("marked", P.ACTIONS)
        with patch.object(H.fixture, "_transition_spec", return_value=(1, bad)):
            with self.assertRaisesRegex(P.Hold, "kernel outcome"):
                self.s.step(self.writer, self.run)
        self.assertEqual(J.audit(self.s.jroot, self.s.name).status, "HOLD")
        self.assertEqual((self.s.mode, self.s.private, self.s.prefix), ("HOLD", 0, []))

    def test_lost_commit_return(self):
        confirm = self.writer.confirm

        def lost(*args):
            confirm(*args)
            raise RuntimeError("lost confirmation")

        with (patch.object(self.writer, "confirm", side_effect=lost),
              patch.object(H.fixture, "_transition_spec", side_effect=self.kernel)):
            with self.assertRaisesRegex(RuntimeError, "lost confirmation"):
                self.s.step(self.writer, self.run)
        self.assertEqual(len(J.audit(self.s.jroot, self.s.name).records), 1)
        self.assertFalse(self.s.anchors)
        self.assertEqual((self.s.mode, self.calls), ("HOLD", ["PROPOSE"]))

    def test_update_failure_after_commit(self):
        def run(req, expected):
            if req["kind"] == "VERIFY-PREFIX":
                raise RuntimeError("update")

        with patch.object(H.fixture, "_transition_spec", side_effect=self.kernel):
            with self.assertRaisesRegex(RuntimeError, "update"):
                self.s.step(self.writer, run)
        self.assertEqual((self.s.mode, len(self.s.prefix), len(self.s.anchors)), ("HOLD", 1, 0))

    def test_checkpoint_failure_and_receipt_tampering(self):
        with patch.object(H.fixture, "_transition_spec", side_effect=self.kernel):
            self.s.step(self.writer, self.run)
        checkpoint = self.root/"checkpoint-01.json"
        original = checkpoint.read_bytes()
        checkpoint.write_bytes(b"bad")
        with self.assertRaisesRegex(P.Hold, "changed checkpoint"):
            self.s.audit()
        checkpoint.write_bytes(original)
        receipt = self.s.jroot/J.RECEIPTS/"0001.json"
        receipt.write_bytes(b"bad")
        with self.assertRaisesRegex(P.Hold, "journal audit"):
            self.s.audit()

    def test_checkpoint_write_failure(self):
        write_new = H.write_new

        def write(journal, path, raw):
            if path.name.startswith("checkpoint"):
                raise OSError("checkpoint")
            write_new(journal, path, raw)

        with (patch.object(H, "write_new", side_effect=write),
              patch.object(H.fixture, "_transition_spec", side_effect=self.kernel)):
            with self.assertRaisesRegex(OSError, "checkpoint"):
                self.s.step(self.writer, self.run)
        self.assertEqual((self.s.mode, len(self.s.prefix), len(self.s.anchors)), ("HOLD", 1, 0))


class SupervisorTests(unittest.TestCase):
    def test_external_deadline_and_retention(self):
        with self.assertRaisesRegex(c.Hold, "deadline"):
            c.check_budget(H, None, time.monotonic()-1)
        with patch.object(H, "size", return_value=P.OUTPUT), self.assertRaisesRegex(c.Hold, "cap"):
            c.check_budget(H, None, time.monotonic()+1, 1)

    def test_direct_and_fake_child_refusal(self):
        for args in ([], ["--isolated-child", "session", "0", "canary", *["x"]*7],
                     ["--verify-development-only", "--override"]):
            out = subprocess.run([sys.executable, "-I", "-S", "-B", str(c.BASE/"controller.py"), *args],
                                 capture_output=True, timeout=5)
            self.assertEqual(out.returncode, 2)
            self.assertIn(b"EXP-G03 NOT AUTHORIZED", out.stderr)


if __name__ == "__main__":
    unittest.main()
