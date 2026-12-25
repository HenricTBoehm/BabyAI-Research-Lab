"""Ordinal MDP-F01 test matrix. All session evidence is retained outside the repo."""

from dataclasses import replace
from fractions import Fraction
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from . import communication as wire
from . import controller, environment, persistence as store, sources, supervision

PREDICTIONS = ([[1, 3]] * 3,) * 5 + (
    [[1, 2], [1, 4], [1, 4]], [[1, 4], [1, 2], [1, 4]], [[1, 3]] * 3,
)


class Clock:
    def __init__(self):
        self.value = 100 * supervision.SECOND

    def __call__(self):
        return self.value


class TestQualification(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parent = Path(tempfile.mkdtemp(prefix="mdp01-f01-", dir=os.environ.get("MDP01_TMP")))
        print(f"\nRetained synthetic fixtures: {cls.parent}", flush=True)

    def setUp(self):
        self.clock = Clock()

    def make(self, vector=environment.EIGHT):
        return controller.SessionController(self.parent, vector, clock=self.clock)

    def steps(self, session, vector):
        for before, _ in vector:
            session.step(before)

    def check_hold(self, session):
        self.assertEqual(session.status, "HOLD")
        counters = (session.attempts, session.environment.dispatched, session.channel.exchanges)
        with self.assertRaises(sources.Hold):
            session.step("plain")
        with self.assertRaises(sources.Hold):
            session.finish()
        self.assertEqual(counters, (session.attempts, session.environment.dispatched,
                                    session.channel.exchanges))

    @staticmethod
    def read(session, name):
        return json.loads((session.evidence.root / name).read_bytes())

    def alter_reply(self, session, key, value):
        actual = session._endpoint.exchange

        def altered(raw):
            reply = wire.decode(actual(raw))
            if key == "action":
                reply["body"][key] = value
            else:
                reply[key] = value
            return wire.encode(reply)
        return patch.object(session._endpoint, "exchange", side_effect=altered)

    def test_01_unmodified_arithmetic(self):
        _, files = sources.verify_sources()
        reference = sources.load(sources.REFERENCE, files)
        model = sources.load(sources.LEARNER, files)
        token = "1" * 64  # Historical independent comparator only, no test seed.
        manifest = reference.manifest(token)
        state = model.initial(model.digest(manifest), model.digest(["F02-GENESIS", manifest]))
        self.assertEqual(len(state.cells), 9)
        self.assertEqual(sum(len(cell.counts) for cell in state.cells), 27)
        losses = [[2, 3]] * 5 + [[3, 8]] * 2 + [[2, 3]]
        for n, (payload, head) in enumerate(reference.records(token, 8), 1):
            intent = payload["intent"]
            _, chosen = reference.reference(token, n - 1)
            self.assertEqual(model.propose(state, intent["before"])["action"], chosen)
            self.assertEqual(model.propose(state, intent["before"])["prediction"], PREDICTIONS[n - 1])
            state, update = model.handle(state, model.committed_frame(
                state, n, chosen, intent["before"], payload["after"], intent["identity"], head))
            self.assertEqual(model.decode(update)["brier_before"], losses[n - 1])
            self.assertEqual(wire.model_data(model, state), reference.reference(token, n)[0])
        cell = model.Cell((5, 1, 1), tuple(map(Fraction, (1, 1, 0, 0))))
        self.assertEqual(model.progress(cell), Fraction(1))
        self.assertEqual(model.score(cell), Fraction(6, 5))

    def test_02_eight_fixed_steps(self):
        session = self.make()
        self.steps(session, environment.EIGHT)
        self.assertEqual(session.finish(), session.state)
        self.assertEqual(session.status, "COMPLETE")
        self.assertEqual((session.attempts, session.environment.dispatched, session.channel.exchanges),
                         (8, 8, 16))
        self.assertIsNone(self.read(session, "binding.json")["seed"])
        self.assertTrue(self.read(session, "closure.json")["timely_simulated_cleanup"])
        actions = []
        for n in range(1, 9):
            intent = self.read(session, store.intent_name(n))
            checkpoint = self.read(session, store.checkpoint_name(n))
            proposal = intent["proposal"]["body"]
            actions.append(proposal["action"])
            self.assertEqual(proposal["prediction"], PREDICTIONS[n - 1])
            self.assertEqual(checkpoint["update"]["body"]["prediction_before"], PREDICTIONS[n - 1])
            self.assertEqual(checkpoint["update"]["model"]["steps"], n)
        self.assertEqual(actions, ["observe", "explore", "observe", "explore", "switch",
                                   "observe", "explore", "switch"])
        print(f"Eight-step fixture: {session.session}; wire={session.channel.bytes} bytes; "
              f"head={session.state.head}; model={session.state.fingerprint()}", flush=True)

    def test_03_disallowed_action(self):
        session = self.make()
        with self.alter_reply(session, "action", "outside"), self.assertRaisesRegex(
                sources.Hold, "action gate"):
            session.step("plain")
        self.check_hold(session)
        self.assertEqual(session.environment.dispatched, 0)

    def test_04_malformed_and_oversize(self):
        for raw in (b"", b"\xff\n", b"{}\n{}\n", b'{"a":1,"a":1}\n',
                    b" " * wire.FRAME_BYTES + b"\n", b'{"a":NaN}\n'):
            with self.subTest(raw=raw[:12]):
                session = self.make()
                with patch.object(session._endpoint, "exchange", return_value=raw):
                    with self.assertRaises(sources.Hold):
                        session.step("plain")
                self.check_hold(session)
                self.assertEqual(session.environment.dispatched, 0)

    def test_05_foreign_session(self):
        session = self.make()
        with self.alter_reply(session, "session", "f" * 64), self.assertRaisesRegex(
                sources.Hold, "foreign response session"):
            session.step("plain")
        self.check_hold(session)

    def test_06_stale_head(self):
        session = self.make()
        with self.alter_reply(session, "head", "f" * 64), self.assertRaisesRegex(
                sources.Hold, "stale response head"):
            session.step("plain")
        self.check_hold(session)
        session = self.make()
        session.step("plain")
        session.state = replace(session.state, head="f" * 64)
        with self.assertRaisesRegex(sources.Hold, "expected-head mismatch"):
            session.step("plain")
        self.check_hold(session)
        self.assertEqual(session.channel.exchanges, 2)

    def test_07_absent_commit(self):
        session = self.make()
        with (patch.object(session._writer, "confirm"), patch.object(session.evidence, "sync_commit"),
              self.assertRaisesRegex(sources.Hold, "unresolved durable intent")):
            session.step("plain")
        self.check_hold(session)
        self.assertEqual(session._endpoint._state.steps, 0)

    def test_08_tampered_receipt(self):
        session = self.make()
        sync = session.evidence.sync_commit

        def corrupt(ordinal):
            sync(ordinal)
            receipt = session.evidence.journal_root / "receipts/0001.json"
            receipt.write_bytes(receipt.read_bytes().replace(b'"after":"plain"', b'"after":"marked"'))
        with patch.object(session.evidence, "sync_commit", side_effect=corrupt):
            with self.assertRaisesRegex(sources.Hold, "receipt mismatch"):
                session.step("plain")
        self.check_hold(session)
        self.assertEqual(session._endpoint._state.steps, 0)

    def test_09_duplicate_model_update(self):
        session = self.make()
        with (patch.object(store.CommitGate, "authorize", autospec=True,
                           side_effect=store.CommitGate.authorize) as authorize,
              patch.object(session._endpoint, "exchange", wraps=session._endpoint.exchange) as exchange):
            session.step("plain")
        gate, after = authorize.call_args.args
        with self.assertRaisesRegex(sources.Hold, "already consumed"):
            gate.authorize(after)
        raw = exchange.call_args.args[0]
        with self.assertRaisesRegex(sources.Hold, "sequence mismatch"):
            session._endpoint.exchange(raw)
        self.assertEqual(session._endpoint._state.steps, 1)
        session.interrupt()

    def test_10_commit_boundary_failures(self):
        for phase in ("experience-before-commit", "experience-after-commit",
                      "receipt-after-sync", "finalize-after-commit"):
            with self.subTest(phase=phase):
                session = self.make()

                def fault(label):
                    if label == phase:
                        raise OSError("injected boundary failure")
                with patch.object(session.journal, "_checkpoint", side_effect=fault):
                    with self.assertRaisesRegex(OSError, "injected"):
                        session.step("plain")
                self.check_hold(session)
                self.assertEqual(session._endpoint._state.steps, 0)
                audit = session.journal.audit(session.evidence.journal_root, session.session)
                self.assertEqual(audit.status.startswith("VERIFIED"), phase == "finalize-after-commit")
                self.assertFalse((session.evidence.root / store.checkpoint_name(1)).exists())

    def test_11_fault_before_checkpoint_publication(self):
        session = self.make()
        with patch.object(session.evidence, "_link", side_effect=OSError("publication interrupted")):
            with self.assertRaisesRegex(OSError, "publication interrupted"):
                session.step("plain")
        self.check_hold(session)
        self.assertEqual((session.state.steps, session._endpoint._state.steps), (0, 1))
        self.assertTrue((session.evidence.root / store.PENDING).is_file())
        self.assertFalse((session.evidence.root / store.checkpoint_name(1)).exists())

    def test_12_reconstruction_and_no_partial_acceptance(self):
        session = self.make()
        self.steps(session, environment.EIGHT)
        state = session.finish()
        e = store.Evidence(session.journal, session.evidence.durability, session.evidence.root)
        args = (e, session.model, session.session, session.binding_raw, state.head, 8,
                environment.EIGHT, session.checkpoint_anchor)
        self.assertEqual(controller.replay(*args), state)
        (e.root / store.checkpoint_name(3)).write_bytes(b"{}\n")
        with self.assertRaisesRegex(sources.Hold, "replay checkpoint"):
            controller.replay(*args)

    def test_13_thirty_two_then_refused(self):
        session = self.make(environment.BOUNDARY)
        self.steps(session, environment.BOUNDARY)
        self.assertEqual(session.state.steps, 32)
        self.assertEqual(session.channel.exchanges, 64)
        with self.assertRaisesRegex(sources.Hold, "step ceiling"):
            session.step("plain")
        self.check_hold(session)
        self.assertEqual((session.attempts, session.environment.dispatched), (32, 32))
        self.assertEqual(session.state.head, self.read(session, "closure.json")["head"])
        print(f"32-step boundary: wire={session.channel.bytes} bytes; "
              f"files={sum(p.stat().st_size for p in session.evidence.root.rglob('*') if p.is_file())} bytes",
              flush=True)

    def test_14_work_exchange_and_monotonic_time(self):
        session = self.make()
        self.clock.value += supervision.WORK
        with self.assertRaisesRegex(sources.Hold, "work deadline"):
            session.step("plain")
        self.check_hold(session)
        session = self.make()
        self.clock.value -= 1
        with self.assertRaisesRegex(sources.Hold, "nonmonotone"):
            session.step("plain")
        self.check_hold(session)
        self.assertIsNone(self.read(session, "closure.json")["cleanup_deadline_ns"])
        session = self.make()
        original = session._endpoint.exchange

        def late(raw):
            self.clock.value += supervision.EXCHANGE
            return original(raw)
        with patch.object(session._endpoint, "exchange", side_effect=late):
            with self.assertRaisesRegex(sources.Hold, "exchange deadline"):
                session.step("plain")
        self.check_hold(session)
        self.assertEqual(session.environment.dispatched, 0)

    def test_15_communication_and_evidence_limits(self):
        max_raw = wire.encode({"x": "a" * (wire.FRAME_BYTES - len(b'{"x":""}\n'))})
        self.assertEqual(len(max_raw), wire.FRAME_BYTES)
        self.assertIn("x", wire.decode(max_raw))
        with self.assertRaises(sources.Hold):
            wire.decode(max_raw + b"\n")
        self.assertEqual(wire.WIRE_BYTES, 262144)
        session = self.make()
        session.channel.bytes = wire.WIRE_BYTES
        with self.assertRaisesRegex(sources.Hold, "communication budget"):
            session.step("plain")
        self.check_hold(session)
        self.assertEqual(session.channel.exchanges, 0)
        e = session.evidence
        with self.assertRaisesRegex(sources.Hold, "evidence write exceeds"):
            e.write("oversize.json", b"x" * (store.INTENT_LIMIT + 1), store.INTENT_LIMIT)
        self.assertFalse((e.root / "oversize.json").exists())
        self.assertEqual(store.EVIDENCE_LIMIT, 657408)

    def test_16_interrupt_latches_hold(self):
        session = self.make()
        session.step("plain")
        with patch.object(session.environment, "take", side_effect=KeyboardInterrupt):
            with self.assertRaises(KeyboardInterrupt):
                session.step("plain")
        self.check_hold(session)
        self.assertEqual(session.state.steps, 1)
        self.assertTrue((session.evidence.root / store.intent_name(2)).exists())
        self.assertFalse((session.evidence.root / store.checkpoint_name(2)).exists())

    def test_17_simulated_group_stop_and_cleanup_failure(self):
        cases = (supervision.StopEvidence(True, True, True, False), OSError("group stop failed"),
                 supervision.StopEvidence(True, False, True, True), "late")
        for outcome in cases:
            with self.subTest(outcome=outcome):
                session = self.make()
                session.step("plain")

                def stop():
                    self.assertEqual(session.status, "HOLD")
                    if isinstance(outcome, Exception):
                        raise outcome
                    if outcome == "late":
                        self.clock.value += supervision.CLEANUP
                        return supervision.StopEvidence(True, True, True, True)
                    return outcome
                with patch.object(session.supervision.group, "stop", side_effect=stop) as mocked:
                    with self.assertRaisesRegex(sources.Hold, "closure not confirmed"):
                        session.finish()
                mocked.assert_called_once()
                self.check_hold(session)
                self.assertFalse(self.read(session, "closure.json")["timely_simulated_cleanup"])

    def test_18_no_resume_or_identity_reuse(self):
        session = self.make()
        session.interrupt()
        original = (session.evidence.root / "closure.json").read_bytes()
        with self.assertRaises(FileExistsError):
            controller.SessionController(self.parent, environment.EIGHT, session=session.session,
                                         clock=self.clock)
        with self.assertRaisesRegex(sources.Hold, "reopening"):
            controller.resume(session.evidence.root)
        self.assertEqual((session.evidence.root / "closure.json").read_bytes(), original)
        self.check_hold(session)

    def test_19_actual_exploration_start_refused(self):
        with self.assertRaisesRegex(sources.Hold, "NOT AUTHORIZED"):
            controller.launch("W0", authorize=True)
        with self.assertRaisesRegex(sources.Hold, "fixed vectors only"):
            controller.SessionController(self.parent, "W0", clock=self.clock)
        self.assertEqual((supervision.AUTOMATIC_RETRIES, supervision.NETWORK_ACCESSES,
                          supervision.EXTERNAL_ACTIONS), (0, 0, 0))

    def test_20_source_and_baseline_pins(self):
        sources.verify_baselines()
        source_hash, files = sources.verify_sources()
        self.assertEqual(sources.sha(files[sources.LEARNER]),
                         "f22a4218720857819b98ece9c23b0a37eeeebcede0d3fe9211cb5d31a5a2fe99")
        session = self.make()
        self.assertEqual(self.read(session, "binding.json")["source_manifest_sha256"], source_hash)
        session.interrupt()

    def test_21_bad_observation_and_response_phase(self):
        session = self.make()
        with self.assertRaisesRegex(sources.Hold, "invalid public observation"):
            session.step({"internal": "plain"})
        self.check_hold(session)
        self.assertEqual(session.channel.exchanges, 0)
        session = self.make()
        with self.alter_reply(session, "seq", 1), self.assertRaisesRegex(sources.Hold, "sequence"):
            session.step("plain")
        self.check_hold(session)

    def test_22_update_and_checkpoint_readback_disagreement(self):
        for fault in ("wrong model", "bad readback"):
            with self.subTest(fault=fault):
                session = self.make()
                original = session._endpoint.exchange
                read = session.evidence.read

                def corrupt_update(raw):
                    reply = wire.decode(original(raw))
                    if reply["seq"] == 1 and fault == "wrong model":
                        reply["model"]["cells"][8]["counts"][0] += 1
                    return wire.encode(reply)

                def corrupt_readback(name, limit):
                    raw = read(name, limit)
                    return b"{}\n" if name == store.checkpoint_name(1) and fault == "bad readback" else raw
                with (patch.object(session._endpoint, "exchange", side_effect=corrupt_update),
                      patch.object(session.evidence, "read", side_effect=corrupt_readback),
                      self.assertRaises(sources.Hold)):
                    session.step("plain")
                self.check_hold(session)
                self.assertEqual(session.state.steps, 0)

    def test_23_no_update_when_commit_completes_after_deadline(self):
        session = self.make()
        commit = session._writer.confirm

        def late(*args):
            result = commit(*args)
            self.clock.value += supervision.TOTAL
            return result
        with patch.object(session._writer, "confirm", side_effect=late):
            with self.assertRaisesRegex(sources.Hold, "work deadline"):
                session.step("plain")
        self.check_hold(session)
        self.assertEqual(session.channel.exchanges, 1)
        self.assertFalse(self.read(session, "closure.json")["timely_simulated_cleanup"])

    def test_24_intent_is_bound_before_outcome_and_private(self):
        session = self.make()
        take = session.environment.take

        def checked_take(ordinal, before, chosen):
            value = self.read(session, store.intent_name(ordinal))
            self.assertEqual(value["intent"]["action"], chosen)
            self.assertEqual(value["proposal"]["body"]["prediction"], PREDICTIONS[0])
            self.assertNotIn("after", value["request"]["body"])
            self.assertFalse((session.evidence.journal_root / "receipts/0001.json").exists())
            return take(ordinal, before, chosen)
        with (patch.object(session.environment, "take", side_effect=checked_take),
              patch.object(session._endpoint, "exchange", wraps=session._endpoint.exchange) as exchange):
            session.step("plain")
        proposal, commit = (wire.decode(call.args[0]) for call in exchange.call_args_list)
        self.assertEqual(set(proposal), {"wire", "session", "head", "seq", "body"})
        self.assertEqual(set(proposal["body"]) - set(session.model.shared(session.model.initial(
            session.journal.digest(session.manifest), session.journal.genesis(session.manifest)))),
                         {"kind", "before"})
        self.assertEqual(commit["body"]["after"], "plain")
        session.finish()
