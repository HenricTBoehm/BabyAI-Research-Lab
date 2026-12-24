"""Independent enumerated oracle; never imported by the learner."""
from math import log, fsum
from itertools import product

ORACLE_VERSION = "uniform-feasible-v1"


def kernel(name):
    if name == "E1":
        return {((s,), a): ({(1-s,): 1.} if a == 0 else {(0,): .5, (1,): .5})
                for s, a in product(range(2), range(2))}
    if name != "E0":
        raise ValueError("Unknown fixture")
    # Independent enumeration, not calls to simulator.
    result = {}
    for p, light, a in product(range(5), range(2), range(4)):
        next_p = max(0, p-1) if a == 0 else min(4, p+1) if a == 1 else p
        next_light = 1-light if a == 2 and p == 2 else light
        result[((p, light, int(p == 2)), a)] = {
            (next_p, next_light, int(next_p == 2)): 1.}
    return result


def evaluate(name, learner):
    q = kernel(name)
    ce, entropy, kl = [], [], []
    for (o, a), outcomes in q.items():
        p = learner.distribution(o, a)
        for s, weight in outcomes.items():
            ce.append(-weight * log(p[s]))
            entropy.append(-weight * log(weight))
            kl.append(weight * log(weight/p[s]))
    n = len(q)
    return {"ce": fsum(ce)/n, "entropy": fsum(entropy)/n,
            "excess": fsum(kl)/n, "coverage": sum(
                learner.count(o, a) > 0 for o, a in q)/n}
