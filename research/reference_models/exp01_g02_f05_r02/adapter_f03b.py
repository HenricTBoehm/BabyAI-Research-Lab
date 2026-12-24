"""F03-B variant of the controller-private R04 adapter."""
import time
from fractions import Fraction

SCRIPT = (("plain", "observe", "plain"), ("plain", "explore", "marked"),
          ("marked", "observe", "marked"), ("marked", "explore", "plain"),
          ("plain", "switch", "plain"), ("plain", "observe", "plain"),
          ("plain", "explore", "marked"), ("marked", "switch", "marked"))


def oracle(p, token, prefix, observation=None):
    m = p.manifest(token)
    head = p.digest(["F02-GENESIS", m])
    cells = [([1, 1, 1], []) for _ in range(9)]

    def select(before):
        offset = p.OBS.index(before)*3
        scores = []
        for counts, losses in cells[offset:offset+3]:
            progress = (sum(losses[:2])-sum(losses[2:]))/2 if len(losses) == 4 else 0
            scores.append(max(0, progress) + Fraction(1, sum(counts)-2))
        return max(range(3), key=scores.__getitem__)

    for payload, head in p.records(token, prefix):
        intent = payload["intent"]
        before, after = intent["before"], payload["after"]
        choice = select(before)
        p.require(p.ACTIONS[choice] == intent["action"], "oracle rejects prior action")
        counts, losses = cells[p.OBS.index(before)*3+choice]
        outcome = p.OBS.index(after)
        losses.append(sum((Fraction(count, sum(counts)) - (k == outcome))**2
                          for k, count in enumerate(counts)))
        del losses[:-4]
        counts[outcome] += 1
    model = {"policy": p.POLICY, "scope": p.MODEL_SCOPE, "manifest": p.digest(m),
             "head": head, "steps": len(prefix),
             "cells": [{"counts": a, "losses": [[x.numerator, x.denominator] for x in b]}
                       for a, b in cells]}
    return model, p.ACTIONS[select(observation)] if observation is not None else None


class Session:
    def __init__(self, h, p, root, token, binding, deadline, *, persist=None):
        self.h, self.p, self.j = h, p, h.j
        self.root, self.jroot = root, root/"journal"
        self.token, self.binding, self.deadline = token, binding, deadline
        self.name = p.session(token)
        self.prefix, self.attempts, self.anchors = [], 0, []
        self.private = h.fixture._INITIAL_STATE
        self.mode = "READY"
        self.persist = persist
        self.durable_head = None

    def guard(self):
        self.p.require(self.mode != "HOLD" and time.monotonic() < self.deadline,
                       "session held or expired")
        self.p.require(self.h.size(self.root) + 2*1024*1024 <= self.p.OUTPUT,
                       "output reserve")

    def audit(self):
        p, j = self.p, self.j
        self.guard()
        model, _ = oracle(p, self.token, self.prefix)
        check = j.audit(self.jroot, self.name, expected_head=model["head"])
        p.require(check.status == "VERIFIED-LOCAL-SYNTHETIC"
                  and len(check.records) == len(self.prefix) and check.head == model["head"],
                  "journal audit")
        for (payload, head), got in zip(p.records(self.token, self.prefix), check.records):
            i = payload["intent"]
            n = i["ordinal"]
            expected = j.Receipt(n, i["manifest"], i["identity"], i["prior_head"], payload["after"], head)
            p.require(got == expected and
                      (self.jroot/j.RECEIPTS/f"{n:04d}.json").read_bytes() == j.receipt_bytes(payload, head),
                      "audited receipt disagreement")
        for n, raw in enumerate(self.anchors, 1):
            path = self.root/f"checkpoint-{n:02d}.json"
            j.private_file(path)
            p.require(path.stat().st_size == len(raw) and path.read_bytes() == raw, "changed checkpoint")
        return model

    def exchange(self, run, kind, observation=None):
        model = self.audit()
        self.p.require(not self.prefix or self.durable_head == model["head"],
                       "no acknowledged durable commit for this prefix")
        req = self.p.request(self.token, self.binding, self.prefix, kind, observation)
        _, action = oracle(self.p, self.token, self.prefix, observation)
        expected = self.p.response(req, model["head"], self.p.digest(model), action)
        run(req, expected)
        self.audit()
        return action

    def step(self, writer, run):
        p, j = self.p, self.j
        try:
            p.require(self.mode == "READY" and self.attempts == len(self.prefix)
                      and self.attempts < p.MAX_ATTEMPTS, "attempt cap or phase")
            p.require(callable(self.persist), "no qualified persistence gate")
            model = self.audit()
            before, fixed_action, fixed_after = SCRIPT[self.attempts]
            self.attempts += 1
            ordinal = self.attempts
            self.mode = "ATTEMPT"
            self.h.write_new(j, self.root/f"attempt-{ordinal:02d}.json",
                             p.encode(attempt(p, self.binding, ordinal, model["head"])))
            p.require(self.h.fixture._OBSERVATIONS[self.private] == before, "private observation disagreement")
            action = self.exchange(run, "PROPOSE", before)
            p.require(action == fixed_action, "fixed action disagreement")
            # The pure kernel is invoked only after a durably prepared intent.
            triple = before, action, fixed_after
            payload, head = list(p.records(self.token, [*self.prefix, triple]))[-1]
            intent = writer.prepare(action, before)
            p.require(intent.data() == payload["intent"], "prepared intent disagreement")
            next_private, observation = self.h.fixture._transition_spec(self.private, fixed_action)
            p.require(observation.observation == fixed_after
                      and self.h.fixture._OBSERVATIONS[next_private] == fixed_after,
                      "kernel outcome disagreement")
            result = writer.confirm(intent, observation.observation)
            i = payload["intent"]
            p.require(type(result) is j.Receipt and result == j.Receipt(
                ordinal, i["manifest"], i["identity"], i["prior_head"], fixed_after, head),
                "returned receipt disagreement")
            self.persist(ordinal)
            self.durable_head = head
            self.prefix.append((before, fixed_action, observation.observation))
            self.exchange(run, "VERIFY-PREFIX")
            raw = checkpoint(p, self.token, self.binding, self.prefix)
            self.h.write_new(j, self.root/f"checkpoint-{ordinal:02d}.json", raw)
            self.anchors.append(raw)
            self.audit()
            self.private = next_private
            self.mode = "READY"
        except BaseException:
            self.mode = "HOLD"
            writer.interrupt()
            raise


def attempt(p, binding, ordinal, head):
    return {"scope": p.SCOPE, "binding": binding, "ordinal": ordinal, "prior_head": head}


def checkpoint(p, token, binding, prefix):
    model, _ = oracle(p, token, prefix)
    return p.canonical({"scope": p.SCOPE, "binding": binding, "ordinal": len(prefix),
                        "head": model["head"], "model": model, "model_sha256": p.digest(model)}) + b"\n"
