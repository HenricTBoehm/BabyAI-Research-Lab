"""Single-request bootstrap for the unchanged MDP01-F01 wire protocol."""

from fractions import Fraction

STEPS = 8
READY = b"MDP01-F02 READY\n"
PRIVATE = b"PASS private-sources-and-evidence-absent\n"
PROBE = b"MDP01-F02 PROBE COMPLETE\n"


def pack(wire, model, state, request):
    return wire.encode({"request": wire.decode(request),
                        "cells": wire.model_data(model, state)["cells"]})


def answer(wire, model, raw):
    data = wire.decode(raw)
    req = data["request"]
    seq, body = req["seq"], req["body"]
    model.require(type(seq) is int and 0 <= seq < 2 * STEPS, "sequence bound")
    model.require(body["kind"] == ("COMMITTED-SYNTHETIC" if seq % 2 else "PROPOSE"),
                  "request phase")
    cells = []
    for cell in data["cells"]:
        losses = []
        for pair in cell["losses"]:
            num, den = pair
            model.require(type(num) is int and type(den) is int and den > 0, "loss encoding")
            losses.append(Fraction(num, den))
        cells.append(model.Cell(tuple(cell["counts"]), tuple(losses)))
    state = model.State(req["session"], req["head"], seq // 2, tuple(cells))
    model.validate_state(state)
    request = wire.request(model, state, seq, model.encode(body))
    model.require(raw == pack(wire, model, state, request), "noncanonical bootstrap or binding")
    updated, result = model.handle(state, model.encode(body))
    return wire.response(model, updated, request, result)
