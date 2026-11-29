"""Exact finite-horizon value-of-computation planner for M859 only."""
from __future__ import annotations

from collections.abc import Mapping, Sequence
from fractions import Fraction

F = Fraction


def validate(prior: Sequence[F], utilities: Mapping[str, Sequence[F]],
             queries: Mapping[str, Mapping[str, Sequence[F]]]) -> None:
    n = len(prior)
    if not n or any(p < 0 for p in prior) or sum(prior, F(0)) != 1:
        raise ValueError("prior must be a normalized nonempty distribution")
    if not utilities or any(len(u) != n for u in utilities.values()):
        raise ValueError("utility rows must match hidden states")
    if len(queries) < 2:
        raise ValueError("at least two queries are required")
    for outcomes in queries.values():
        if not outcomes or any(len(row) != n for row in outcomes.values()):
            raise ValueError("query likelihood rows must match hidden states")
        if any(p < 0 or p > 1 for row in outcomes.values() for p in row):
            raise ValueError("likelihoods must be probabilities")
        if any(sum((row[s] for row in outcomes.values()), F(0)) != 1 for s in range(n)):
            raise ValueError("outcome likelihoods must sum to one per state")


def bayes_value(joint: Sequence[F], utilities: Mapping[str, Sequence[F]]) -> F:
    """Return probability-weighted terminal value for unnormalized joint masses."""
    return max(sum((joint[s] * utility[s] for s in range(len(joint))), F(0))
               for utility in utilities.values())


def _joint_after(joint: Sequence[F], likelihood: Sequence[F]) -> tuple[F, ...]:
    return tuple(joint[s] * likelihood[s] for s in range(len(joint)))


def _outcomes_value(joint: Sequence[F], utilities, outcomes) -> F:
    return sum((bayes_value(_joint_after(joint, likelihood), utilities)
                for likelihood in outcomes.values()), F(0))


def immediate_value(prior, utilities, outcomes) -> F:
    """Expected terminal action value after one query, using unnormalized masses."""
    return _outcomes_value(prior, utilities, outcomes)


def plan_two_queries(prior, utilities, queries):
    """Return exact value and lexically deterministic optimal contingent policy."""
    validate(prior, utilities, queries)
    candidates = []
    for first, outcomes in queries.items():
        branch_choices = []
        total = F(0)
        for outcome, likelihood in outcomes.items():
            posterior_joint = _joint_after(prior, likelihood)
            options = []
            for second, second_outcomes in queries.items():
                if second == first:
                    continue
                value = _outcomes_value(posterior_joint, utilities, second_outcomes)
                options.append((value, second))
            best_value = max(value for value, _ in options)
            second = min(name for value, name in options if value == best_value)
            total += best_value
            branch_choices.append((outcome, second))
        candidates.append((total, first, tuple(branch_choices)))
    best_value = max(value for value, _, _ in candidates)
    policy = min((first, branches) for value, first, branches in candidates if value == best_value)
    return best_value, policy


def evaluate_policy(prior, utilities, queries, first, branches):
    """Evaluate one complete contingent policy with exact joint probabilities."""
    validate(prior, utilities, queries)
    if first not in queries:
        raise ValueError("unknown first query")
    branch_map = dict(branches)
    if set(branch_map) != set(queries[first]):
        raise ValueError("policy must specify exactly one branch per first-query outcome")
    total = F(0)
    for outcome, likelihood in queries[first].items():
        second = branch_map[outcome]
        if second not in queries or second == first:
            raise ValueError("each branch must use a distinct available query")
        joint = _joint_after(prior, likelihood)
        total += _outcomes_value(joint, utilities, queries[second])
    return total


def myopic_then_best(prior, utilities, queries):
    validate(prior, utilities, queries)
    scores = {name: immediate_value(prior, utilities, outcomes)
              for name, outcomes in queries.items()}
    first = min(name for name, value in scores.items() if value == max(scores.values()))
    value = F(0)
    branches = []
    for outcome, likelihood in queries[first].items():
        joint = _joint_after(prior, likelihood)
        options = [( _outcomes_value(joint, utilities, outcomes), name)
                   for name, outcomes in queries.items() if name != first]
        best = max(v for v, _ in options)
        second = min(name for v, name in options if v == best)
        value += best
        branches.append((outcome, second))
    return value, (first, tuple(branches))


def best_static_pair(prior, utilities, queries):
    validate(prior, utilities, queries)
    pairs = []
    names = sorted(queries)
    for i, first in enumerate(names):
        for second in names[i + 1:]:
            value = F(0)
            for l1 in queries[first].values():
                joint = _joint_after(prior, l1)
                value += _outcomes_value(joint, utilities, queries[second])
            pairs.append((value, (first, second)))
    best = max(value for value, _ in pairs)
    return best, min(pair for value, pair in pairs if value == best)
