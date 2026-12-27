"""Exact finite-action references for the policy difference specification.

These are not propensities for an arbitrary engine trace. The caller must
supply normalized public policy laws, with a common action ordering. There is
no game access, RNG or estimator fitting in this file.
"""
from __future__ import annotations

from fractions import Fraction as F
from math import isfinite
from typing import NamedTuple

from plateau_references import require
from selector_distribution import residual_pair


class Edge(NamedTuple):
    plus: int
    minus: int
    weight: F


def transport(p, q, prediction):
    """Pair positive and negative q-p by monotone predicted value.

    Returns *unnormalized* weights summing to TV. Exact rational inputs avoid
    changes to support from floating point subtraction and renormalization.
    """
    require(len(p) == len(q) == len(prediction) > 0 and
            all(type(x) in (F, int) for x in (*p, *q)) and
            all(isfinite(v) for v in prediction), "invalid policies or predictor")
    tv, pos, neg = residual_pair(p, q)
    if not tv:
        return ()

    def stream(probs):
        order = sorted((i for i, x in enumerate(probs) if x), key=lambda i: (prediction[i], i))
        return [(i, tv*probs[i]) for i in order]

    add, drop = stream(pos), stream(neg)
    edges = []
    i = j = 0
    while i < len(add) and j < len(drop):
        a, x = add[i]
        b, y = drop[j]
        w = min(x, y)
        edges.append(Edge(a, b, w))
        add[i] = a, x-w
        drop[j] = b, y-w
        i += w == x
        j += w == y
    require(i == len(add) and j == len(drop) and sum(e.weight for e in edges) == tv,
            "transport loss")
    return tuple(edges)


def contrast_bounds(edges, intervals):
    """Bounds on sum_a (q_a-p_a)*Q_a given pointwise MP intervals."""
    lo = hi = F()
    for i, j, w in edges:
        a, b = intervals.get(i, (0, 1))
        c, d = intervals.get(j, (0, 1))
        require(all(type(x) in (int, F) for x in (a, b, c, d)) and
                0 <= a <= b <= 1 and 0 <= c <= d <= 1, "invalid MP interval")
        lo += w*(a-d)
        hi += w*(b-c)
    return lo, hi


def difference_sample(edges, reference, proposal, index, observed):
    """One draw from a predeclared positive edge law, with a control variate.

    observed is a fresh paired MP difference conditional on the chosen edge.
    Call only on a nonempty plan. A sample is allowed to lie outside [-1,1].
    """
    require(len(edges) == len(proposal) > 0 and 0 <= index < len(edges)
            and all(type(x) in (F, int) and x > 0 for x in proposal)
            and sum(proposal) == 1 and -1 <= observed <= 1, "bad proposal or outcome")
    pred = [reference[i]-reference[j] for i, j, _ in edges]
    require(all(isfinite(v) for v in pred), "nonfinite prediction")
    offset = sum(e.weight*x for e, x in zip(edges, pred))
    return offset + edges[index].weight*(observed-pred[index])/proposal[index]
