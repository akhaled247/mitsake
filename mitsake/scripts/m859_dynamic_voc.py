"""Frozen M859 synthetic fixture and independent exhaustive policy oracle."""
from __future__ import annotations

import json
import sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MITSake = ROOT / "mitsake"
if str(MITSake) not in sys.path:
    sys.path.insert(0, str(MITSake))

F = Fraction
STATES = ((0, 0), (0, 1), (1, 0), (1, 1))
PRIOR = (F(1, 4),) * 4
UTILITIES = {
    "A": tuple(F(int(x == y)) for x, y in STATES),
    "B": tuple(F(int(x != y)) for x, y in STATES),
}
QUERIES = {
    "X": {"0": (F(1), F(1), F(0), F(0)), "1": (F(0), F(0), F(1), F(1))},
    "Y0": {"0": (F(1), F(0), F(1, 2), F(1, 2)),
           "1": (F(0), F(1), F(1, 2), F(1, 2))},
    "Y1": {"0": (F(1, 2), F(1, 2), F(1), F(0)),
           "1": (F(1, 2), F(1, 2), F(0), F(1))},
}
NULL = {name: {"0": (F(1, 2),) * 4, "1": (F(1, 2),) * 4} for name in QUERIES}


def _terminal_value(joint, utilities):
    """Oracle: compare unnormalized action totals directly."""
    return max(sum((joint[i] * row[i] for i in range(4)), F(0)) for row in utilities.values())


def _oracle_sequence(first, branch_map, prior, utilities, queries):
    """Exhaustive joint-mass sum; deliberately shares no candidate helpers."""
    result = F(0)
    for obs1, like1 in queries[first].items():
        remaining = branch_map[obs1]
        second_queries = queries[remaining]
        for obs2, like2 in second_queries.items():
            joint = tuple(prior[s] * like1[s] * like2[s] for s in range(4))
            result += _terminal_value(joint, utilities)
    return result


def exhaustive_oracle(prior=PRIOR, utilities=UTILITIES, queries=QUERIES):
    """Enumerate first query and every legal mapping of outcomes to other queries."""
    rows = []
    for first, outcomes in queries.items():
        available = sorted(set(queries) - {first})
        labels = tuple(outcomes)
        mappings = [dict(zip(labels, choices))
                    for choices in __import__("itertools").product(available, repeat=len(labels))]
        for mapping in mappings:
            if any(name == first for name in mapping.values()):
                continue
            val = _oracle_sequence(first, mapping, prior, utilities, queries)
            rows.append((val, first, tuple((label, mapping[label]) for label in labels)))
    optimum = max(row[0] for row in rows)
    policy = min((first, mapping) for value, first, mapping in rows if value == optimum)
    return optimum, policy, rows


def oracle_static_pair(pair, prior=PRIOR, utilities=UTILITIES, queries=QUERIES):
    total = F(0)
    first, second = pair
    for l1 in queries[first].values():
        for l2 in queries[second].values():
            total += _terminal_value(tuple(prior[s] * l1[s] * l2[s] for s in range(4)), utilities)
    return total


def oracle_one_query(name, prior=PRIOR, utilities=UTILITIES, queries=QUERIES):
    return sum((_terminal_value(tuple(prior[s] * likelihood[s] for s in range(4)), utilities)
                for likelihood in queries[name].values()), F(0))


def run():
    from scrabble_engine.m859_dynamic_voc import best_static_pair, myopic_then_best, plan_two_queries

    dyn, dyn_policy = plan_two_queries(PRIOR, UTILITIES, QUERIES)
    oracle, oracle_policy, all_policies = exhaustive_oracle()
    myopic, myopic_policy = myopic_then_best(PRIOR, UTILITIES, QUERIES)
    static, static_pair = best_static_pair(PRIOR, UTILITIES, QUERIES)
    static_oracle = max(oracle_static_pair(pair) for pair in (("X", "Y0"), ("X", "Y1"), ("Y0", "Y1")))
    null_dyn, _ = plan_two_queries(PRIOR, UTILITIES, NULL)
    null_oracle, _, _ = exhaustive_oracle(queries=NULL)
    base = max(_terminal_value(PRIOR, {k: v for k, v in UTILITIES.items()}) for _ in (0,))
    shifted = {name: tuple(v + 7 for v in row) for name, row in UTILITIES.items()}
    shifted_value, shifted_policy = plan_two_queries(PRIOR, shifted, QUERIES)
    report = {
        "experiment_id": "M-859", "status": "PASS" if (
            dyn == oracle == F(1) and dyn_policy == oracle_policy and myopic == F(3, 4)
            and static == static_oracle == F(3, 4) and null_dyn == null_oracle == F(1, 2)
            and shifted_value == dyn + 7 and shifted_policy == dyn_policy and base == F(1, 2)
        ) else "FAIL",
        "exact_values": {"dynamic": str(dyn), "oracle": str(oracle), "myopic": str(myopic),
                         "static": str(static), "null_dynamic": str(null_dyn), "no_compute": str(base),
                         "shifted_dynamic": str(shifted_value)},
        "policies": {"dynamic": [dyn_policy[0], list(map(list, dyn_policy[1]))],
                     "oracle": [oracle_policy[0], list(map(list, oracle_policy[1]))],
                     "myopic": [myopic_policy[0], list(map(list, myopic_policy[1]))],
                     "static": list(static_pair), "all_adaptive_policies": len(all_policies)},
        "gates": {"candidate_matches_exhaustive_oracle": dyn == oracle and dyn_policy == oracle_policy,
                  "dynamic_advantage_over_myopic_is_quarter": dyn - myopic == F(1, 4),
                  "dynamic_advantage_over_static_is_quarter": dyn - static == F(1, 4),
                  "null_value_is_half": null_dyn == null_oracle == F(1, 2),
                  "common_shift_preserves_policy_and_adds_seven": shifted_value == dyn + 7 and shifted_policy == dyn_policy},
        "synthetic_only": True, "scrabble_strength_evidence": False,
    }
    return report


if __name__ == "__main__":
    result = run()
    print(json.dumps(result, indent=2))
    if result["status"] != "PASS":
        raise SystemExit(2)
