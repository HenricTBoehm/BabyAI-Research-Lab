"""Versioned byte interface; the only synthetic endpoint runs the pinned pure model."""

import json

from .sources import Hold, require, sha

VERSION = "MDP01-F01-WIRE-v0.1.0"
FRAME_BYTES = 2048  # Includes the single newline.
STEPS = 32
EXCHANGES = 2 * STEPS
WIRE_BYTES = 2 * EXCHANGES * FRAME_BYTES


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True,
                      allow_nan=False).encode("ascii")


def encode(value):
    raw = canonical(value) + b"\n"
    require(len(raw) <= FRAME_BYTES, "frame exceeds wire bound")
    return raw


def decode(raw):
    require(type(raw) is bytes and 1 < len(raw) <= FRAME_BYTES and raw.endswith(b"\n"),
            "frame type, size or delimiter")
    try:
        value = json.loads(raw.decode("ascii"))
        require(type(value) is dict and encode(value) == raw, "noncanonical frame")
    except (ValueError, TypeError, RecursionError) as exc:
        raise Hold("malformed frame") from exc
    return value


def request(model, state, seq, body):
    return encode({"wire": VERSION, "session": state.manifest, "head": state.head,
                   "seq": seq, "body": model.decode(body)})


def model_data(model, state):
    return {"scope": model.SCOPE, "policy": model.POLICY, "manifest": state.manifest,
            "head": state.head, "steps": state.steps,
            "cells": [{"counts": list(cell.counts), "losses": [model.q(q) for q in cell.losses]}
                      for cell in state.cells]}


def response(model, state, req, body):
    envelope = decode(req)
    data = {"wire": VERSION, "session": envelope["session"], "head": envelope["head"],
            "seq": envelope["seq"], "request_sha256": sha(req), "body": model.decode(body)}
    if envelope["seq"] % 2:
        data["model"] = model_data(model, state)
    return encode(data)


def check_binding(req, reply):
    sent, received = decode(req), decode(reply)
    require(received.get("session") == sent["session"], "foreign response session")
    require(received.get("head") == sent["head"], "stale response head")
    require(type(received.get("seq")) is int and received["seq"] == sent["seq"]
            and received.get("wire") == VERSION and received.get("request_sha256") == sha(req),
            "response binding or sequence mismatch")
    require(type(received.get("body")) is dict, "missing response body")
    return received["body"]


class SyntheticLearner:
    """One logical endpoint. Receives no environment object, fixture or evidence path."""

    def __init__(self, model, manifest, genesis):
        self._model = model
        self._state = model.initial(manifest, genesis)
        self._seq = 0
        self._pending = None
        self._closed = False

    def exchange(self, raw):
        try:
            require(not self._closed and self._seq < EXCHANGES, "endpoint closed or exhausted")
            model, state = self._model, self._state
            data = decode(raw)
            body = data.get("body")
            require(type(body) is dict and raw == request(model, state, self._seq, model.encode(body)),
                    "request binding or sequence mismatch")
            if self._seq % 2 == 0:
                require(body.get("kind") == "PROPOSE", "proposal phase required")
            else:
                require(body.get("kind") == "COMMITTED-SYNTHETIC"
                        and body.get("before") == self._pending, "bound update phase required")
            updated, reply = model.handle(state, model.encode(body))
            wrapped = response(model, updated, raw, reply)
            self._pending = body["before"] if self._seq % 2 == 0 else None
            self._state, self._seq = updated, self._seq + 1
            return wrapped
        except BaseException:
            self.close()
            raise

    def close(self):
        self._closed = True


class Channel:
    """Single synchronous request; no queue, handshake, stderr or retry channel."""

    def __init__(self, endpoint, supervision):
        self.endpoint, self.supervision = endpoint, supervision
        self.exchanges = self.bytes = 0

    def exchange(self, raw):
        decode(raw)
        require(self.exchanges < EXCHANGES and self.bytes + len(raw) + FRAME_BYTES <= WIRE_BYTES,
                "communication budget exhausted")
        deadline = self.supervision.exchange_deadline()
        self.exchanges += 1
        self.bytes += len(raw)
        reply = self.endpoint.exchange(raw)
        self.supervision.check_exchange(deadline)
        check_binding(raw, reply)
        self.bytes += len(reply)
        return reply
