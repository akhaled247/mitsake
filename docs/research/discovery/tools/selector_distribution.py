"""Offline finite-population and exact order-statistic reference for legacy search.

Use only the released public M1476 controls for the archived calculation.
No PRNG, independent-match inference or change to engine behavior.
"""
from __future__ import annotations

from bisect import bisect_right
from collections import Counter
from fractions import Fraction
from itertools import accumulate, product
import json
from math import comb, lcm, prod

from plateau_references import digest, require, support_counts, verified_native


class ReplyRacks:
    """Product of bounded count chains, least significant letter first."""

    def __init__(self, unseen, hand_size=7):
        require(all(type(n) is int and n > 0 for n in unseen.values()), "unseen counts")
        require(0 < hand_size <= sum(unseen.values()) <= 13, "small late-game pool required")
        self.letters = tuple(sorted(unseen))
        self.indices = {letter: i for i, letter in enumerate(self.letters)}
        self.bounds = tuple(unseen[x] for x in self.letters)
        self.strides = list(accumulate((n + 1 for n in self.bounds), int.__mul__, initial=1))
        self.size = self.strides[-1]
        self.denominator = comb(sum(self.bounds), hand_size)
        self.hand_size = hand_size
        self.worlds = []
        for counts in product(*(range(n + 1) for n in self.bounds)):
            if sum(counts) != hand_size:
                continue
            index = sum(i * s for i, s in zip(counts, self.strides))
            mass = prod(comb(n, c) for n, c in zip(self.bounds, counts))
            self.worlds.append((index, mass, counts))
        require(sum(w for _, w, _ in self.worlds) == self.denominator, "mass mismatch")

    def maxima(self, demands):
        """Project one superset traversal onto all legal subracks."""
        scores = [0] * self.size
        for tokens, score in demands:
            if len(tokens) > self.hand_size:
                continue
            idx = 0
            for ch, count in Counter(tokens).items():
                i = self.indices[ch]
                require(count <= self.bounds[i], "play exceeds pool")
                idx += self.strides[i] * count
            scores[idx] = max(scores[idx], score)
        for axis, bound in enumerate(self.bounds):
            step = self.strides[axis]
            period = step * (bound + 1)
            for start in range(0, self.size, period):
                for i in range(start + step, start + period):
                    if scores[i - step] > scores[i]:
                        scores[i] = scores[i - step]
        return [scores[i] for i, _, _ in self.worlds]

    def histogram(self, maxima):
        out = Counter()
        for score, (_, w, _) in zip(maxima, self.worlds, strict=True):
            out[score] += w
        return out


def sum_distribution(counts, k):
    """Exact k-fold convolution by carry-free integer polynomial evaluation."""
    require(type(k) is int and 1 <= k <= 16, "supported sample counts 1..16")
    require(counts and all(type(s) is int and 0 <= s <= 25000 and
                           type(w) is int and w > 0 for s, w in counts.items()), "score histogram")
    total = sum(counts.values()) ** k
    bits = total.bit_length()
    mask = (1 << bits) - 1
    offset = min(counts)
    code = sum(weight << ((score - offset) * bits) for score, weight in counts.items()) ** k
    out = {}
    index = k * offset
    while code:
        if code & mask:
            out[index] = code & mask
        code >>= bits
        index += 1
    require(sum(out.values()) == total, "convolution mass mismatch")
    return out


def score_laws(constants, histograms, k):
    """Sorted, integer-scaled utility masses for action-specific independent draws."""
    require(len(constants) == len(histograms) > 0, "one histogram per action")
    cs = list(map(Fraction, constants))
    scale = lcm(*(c.denominator for c in cs))
    laws = []
    for c, counts in zip(cs, histograms):
        base = int(c * scale)
        # Sufficient for reproducing the serial additions in the legacy path
        # with binary rational table scores and the powers of two used here.
        require(k * (abs(base) + max(counts) * scale) < 2**53, "unsafe floating tie")
        scores = sum_distribution(counts, k)
        items = sorted((k * base - s * scale, mass) for s, mass in scores.items())
        keys, masses = zip(*items)
        laws.append((keys, masses, tuple(accumulate(masses, initial=0))))
    return laws


def win_counts(laws, allowed):
    """Raw integer winner masses on the indicated subset, first index wins ties."""
    require(len(allowed) == len(laws) and any(allowed), "empty or inconsistent subset")
    indices = [i for i, ok in enumerate(allowed) if ok]
    total = prod(laws[i][2][-1] for i in indices)
    wins = [0] * len(laws)
    for i in indices:
        keys, masses, _ = laws[i]
        for x, mass in zip(keys, masses):
            for j in indices:
                if j == i:
                    continue
                other, _, cdf = laws[j]
                # Earlier opponents must be strictly below x.
                mass *= cdf[bisect_right(other, x - int(j < i))]
                if not mass:
                    break
            wins[i] += mass
    require(sum(wins) == total, "selector mass mismatch")
    return wins, total


def decision(constants, histograms, feasible, k):
    """Evaluate the same score distributions with two different guard rules."""
    require(feasible and feasible[0], "static leader must be feasible")
    laws = score_laws(constants, histograms, k)
    raw, total = win_counts(laws, [True] * len(laws))
    constrained, subtotal = win_counts(laws, feasible)
    pushed = [w if ok else 0 for w, ok in zip(raw, feasible)]
    veto = total - sum(pushed)
    pushed[0] += veto
    # Coupled with identical feasible samples, the policies disagree iff
    # a veto masks a non-anchor feasible winner. The anchor-mass difference
    # is EXACT for this coupling, even when multiple alternatives tie.
    p = [Fraction(x, total) for x in pushed]
    q = [Fraction(x, subtotal) for x in constrained]
    require(all(a <= b for a, b in zip(p[1:], q[1:])), "impossible guard coupling")
    return p, q, Fraction(veto, total)


def residual_pair(p, q):
    """Exact TV and marginal distributions for an intervention q minus p."""
    require(len(p) == len(q) and sum(p) == sum(q) == 1 and
            min(*p, *q) >= 0, "probability vectors")
    add = [max(Fraction(), b - a) for a, b in zip(p, q)]
    drop = [max(Fraction(), a - b) for a, b in zip(p, q)]
    tv = sum(add)
    if tv == 0:
        return tv, (), ()
    return tv, tuple(Fraction(x, tv) for x in add), tuple(Fraction(x, tv) for x in drop)


def _metrics(constants, histograms, feasible, actual, leave_one=None):
    means = [Fraction(c) - Fraction(sum(s * n for s, n in h.items()), sum(h.values()))
             for c, h in zip(constants, histograms)]
    raw = max(range(len(means)), key=means.__getitem__)
    infinite = raw if feasible[raw] else 0
    oracle = max(m for m, ok in zip(means, feasible) if ok)
    row = Counter(roots=1, sole=sum(feasible) == 1, finite_override=actual != 0,
                  recorded_loss=float(oracle - means[actual]),
                  excluded_best=float(means[raw] - oracle),
                  fallback_loss=float(oracle - means[infinite]),
                  masked_best=means[infinite] < oracle, veto_at_mean=not feasible[raw],
                  changes_at_mean=actual != infinite)
    losses = []
    policies = {"mean": [Fraction(i == infinite) for i in range(len(means))]}
    for k in (1, 4, 16):
        p, q, veto = decision(constants, histograms, feasible, k)
        policies[str(k)] = p
        if k == 4:
            policies["constrained"] = q

        def loss(probs):
            return sum(w * (oracle - m) for w, m in zip(probs, means))
        a, b = loss(p), loss(q)
        losses.append(a)
        row[f"legacy_loss_{k}"] = float(a)
        row[f"feasible_loss_{k}"] = float(b)
        row[f"override_{k}"] = float(1 - p[0])
        row[f"veto_{k}"] = float(veto)
        row[f"masked_choice_{k}"] = float(p[0] - q[0])
        row[f"guard_cost_{k}"] = float(a - b)
    if leave_one is not None:
        require(len(leave_one) == len(means), "missing spend")
        row["leaving_opportunity"] = any(a and b for a, b in zip(feasible, leave_one))
        row["leaving_recorded"] = leave_one[actual]
        for name, policy in policies.items():
            row["leaving_" + name] = float(sum(v for v, ok in zip(policy, leave_one) if ok))
    for name in ("16", "mean", "constrained"):
        tv, plus, minus = residual_pair(policies["4"], policies[name])
        row["tv_" + name] = float(tv)
        row["tv_roots_" + name] = tv > 0
        gain = tv * sum((a - b) * m for a, b, m in zip(plus, minus, means))
        row["shift_value_" + name] = float(gain)
        if name == "16":
            require(gain == losses[1] - losses[2], "residual value mismatch")
        if name == "constrained":
            require(tv == policies["4"][0] - policies[name][0], "veto coupling")
    row["more_trials_worse"] = losses[2] > losses[1]
    row["more_trials_worse_amount"] = float(max(0, losses[2] - losses[1]))
    row["more_trials_better_amount"] = float(max(0, losses[1] - losses[2]))
    return row


def archive(limit=None):
    path, _, lex = verified_native()
    import scrabble_native
    from scrabble_engine.evaluate import remaining_letters
    from scrabble_engine.klv2_reader import klv2_leave
    from scrabble_engine.m692_public_data import deserialize_view
    from scrabble_engine.native_bridge import (
        native_list_plays, native_max_play_score_batch, native_rank_search_candidates,
    )
    from scrabble_engine.tiles import Tile
    report = Counter()
    groups = {i: Counter() for i in range(1, 7)}
    clusters = set()
    with path.open(encoding="utf8") as f:
        for line in f:
            event = json.loads(line)
            bag = event["bag_count_before"]
            if not (0 < bag < 7 and event["agent_id"] == "search" and event["move_kind"] == "play"):
                continue
            view = deserialize_view(event["public_view_before"], lex)
            require(view.opponent_rack_size == len(view.rack) == 7 and view.bag_count == bag,
                    "unexpected rack size")
            ranked = native_rank_search_candidates(view, candidates=6, candidate_pool="equity")
            keys = {m.placement_key(): m.score for m in ranked}
            require(len(keys) == len(ranked), "duplicate placement")
            chosen = tuple(sorted((p["row"], p["col"], p["letter"], p["is_blank"])
                                  for p in event["move_before"]["placements"]))
            support_counts(keys, chosen)
            require(event["search_completed_simulations"] == 4 * len(keys), "partial decision")
            lattice = ReplyRacks(view.unseen)
            pool = {x: Tile(x, x == "?") for x in lattice.letters}
            full = tuple(pool[x] for x in view.unseen.elements())
            checks = (list(range(len(lattice.worlds))) if len(lattice.worlds) <= 10 else
                      [0, len(lattice.worlds) // 2, len(lattice.worlds) - 1])
            samples = [tuple(pool[x] for x, n in zip(lattice.letters, lattice.worlds[i][2])
                             for _ in range(n)) for i in checks]
            constants, laws = [], []
            for move in ranked:
                board = view.board.copy()
                for p in move.placements:
                    board.place(p.row, p.col, Tile(p.letter, p.is_blank))
                left = remaining_letters(view.rack, move.placements)
                leave = klv2_leave(left, lexicon_name=lex.name)
                require(leave is not None and leave == scrabble_native.nwl23_macondo_leave(left),
                        "leave mismatch")
                constants.append(move.score + leave)
                demands = ((tuple("?" if p.is_blank else p.letter for p in reply.placements),
                            reply.score) for reply in native_list_plays(board, full, lex))
                scores = lattice.maxima(demands)
                check = native_max_play_score_batch(board, samples, lex)
                require([result.max_score for result in check] == [scores[i] for i in checks],
                        "projection differs from native independent rack search")
                laws.append(lattice.histogram(scores))
                report["checked_reply_maxima"] += len(check)
                report["projected_reply_maxima"] += len(scores)
            row = _metrics(constants, laws, [m.score >= ranked[0].score for m in ranked],
                           list(keys).index(chosen),
                           [len(a) == bag - 1 for a in keys] if bag >= 2 else None)
            report.update(row)
            groups[bag].update(row)
            clusters.add(event["game_index"] // 2)
            if limit is not None and report["roots"] >= limit:
                break
    require(limit is not None or report["roots"] == 213, "incomplete root census")
    return {"model": "uniform hidden split, iid across trials and plays, complete work",
            "scope": "prefix" if limit else "all", "archive_sha256": digest(path),
            "clusters": len(clusters), "sums": report, "by_bag_sums": groups}


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true", help="first three roots only")
    args = parser.parse_args()
    print(json.dumps(archive(3 if args.smoke else None), sort_keys=True, indent=2))
