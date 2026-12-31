"""Chance compression after a fixed root action, followed by one public reply.

No engine dependencies for the probability calculus. Tile faces (including
'?') are tokens. A Reply key includes the actual board placement and blank
assignments. The archive command is an offline count, never a game or solve.
"""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
from math import comb
from typing import NamedTuple

from plateau_references import require


class Reply(NamedTuple):
    key: tuple
    spent: tuple[str, ...]


class Cell(NamedTuple):
    draw: tuple[str, ...]
    reply: Reply
    remaining: tuple[str, ...]


@dataclass
class Kernel:
    cells: dict[Cell, Fraction]
    unmodeled: Fraction
    nonempty: Fraction
    hands: int
    branches: int

    def interval(self, values):
        """Bound expected match points. An unevaluated branch can take [0,1]."""
        require(set(values) <= self.cells.keys(), "foreign cell")
        lo, hi = Fraction(), Fraction(1)
        for cell, (a, b) in values.items():
            require(all(type(x) in (Fraction, int) for x in (a, b))
                    and 0 <= a <= b <= 1, "invalid MP interval")
            w = self.cells[cell]
            lo += w * a
            hi -= w * (1-b)
        return lo, hi


def _split(pool, size):
    """Unique unordered draws, physical multiplicities and complements."""
    faces = tuple(sorted(pool))
    suffix = [0] * (len(faces) + 1)
    for i in reversed(range(len(faces))):
        suffix[i] = suffix[i+1] + pool[faces[i]]

    def walk(i, k, draw, left, ways):
        if i == len(faces):
            yield draw, left, ways
            return
        x = faces[i]
        n = pool[x]
        for j in range(max(0, k - suffix[i+1]), min(k, n) + 1):
            yield from walk(i+1, k-j, draw+(x,)*j, left+(x,)*(n-j), ways*comb(n, j))

    yield from walk(0, size, (), (), 1)


def collapse(pool, hand_size, refill, policy):
    """Uniform unordered opponent rack H then root refill D from the bag.

    policy(H) -> iterable of (Reply, exact probability). It can close over
    the opponent's public observations, never D, the hidden bag or actual
    acting rack. Missing mass is retained as unknown. Generator legality,
    state equivalence and terminal semantics are caller obligations.
    """
    pool = Counter(pool)
    n = sum(pool.values())
    require(all(type(v) is int and v > 0 for v in pool.values())
            and type(hand_size) is int and type(refill) is int
            and 1 <= hand_size < n <= 13 and 1 <= refill <= n - hand_size, "invalid split")
    bag_size = n - hand_size
    residual = bag_size - refill
    denom = comb(n, hand_size) * comb(bag_size, refill)
    mass = Counter()
    unmodeled = nonempty = Fraction()
    hands = branches = 0
    for hand, bag, hand_ways in _split(pool, hand_size):
        hands += 1
        replies = tuple(policy(hand))
        assigned = Fraction()
        seen = set()
        for b, p in replies:
            require(isinstance(b, Reply) and b.key not in seen
                    and not Counter(b.spent) - Counter(hand), "illegal or duplicate reply")
            require(type(p) in (Fraction, int) and 0 < p <= 1, "invalid policy weight")
            seen.add(b.key)
            assigned += p
        require(assigned <= 1, "policy mass exceeds one")
        unmodeled += hand_ways * comb(bag_size, refill) * (1-assigned)
        for drawn, rest, ways in _split(Counter(bag), refill):
            for reply, p in replies:
                w = hand_ways * ways * p
                if len(reply.spent) < residual:
                    nonempty += w
                    continue
                # T = H + rest. A complete refill removes all residual
                # uncertainty in the opponent's rack, including duplicate faces.
                end = tuple(sorted((Counter(hand + rest) - Counter(reply.spent)).elements()))
                mass[Cell(drawn, reply, end)] += w
                branches += 1
    require(sum(mass.values()) + unmodeled + nonempty == denom, "lost probability")
    return Kernel({cell: Fraction(w, denom) for cell, w in mass.items()},
                  unmodeled/denom, nonempty/denom, hands, branches)

def optimistic_cost(one, other):
    """Fewest point values permitting disjoint MP intervals in the best case.

    Assumes independent [0,1] unknowns, no cross-action reuse, and no other
    source of bounds. None means strict preference is uncertifiable this way.
    """
    mass = Fraction()
    for i, w in enumerate(sorted((*one.cells.values(), *other.cells.values()),
                                 reverse=True), 1):
        mass += w
        if mass > 1:
            return i
    return None


def _public_ranking(board, lexicon):
    from scrabble_engine.native_bridge import native_list_plays
    from scrabble_engine.tiles import Tile
    cache = {}

    def rank(hand):
        if hand not in cache:
            rack = tuple(Tile(x, x == "?") for x in hand)
            moves = native_list_plays(board, rack, lexicon)
            best = sorted(moves, key=lambda m: (-m.score, m.placement_key()))[:3]
            cache[hand] = tuple(
                Reply(m.placement_key(), tuple(sorted("?" if p.is_blank else p.letter
                                                     for p in m.placements)))
                for m in best) or (Reply((), ()),)
        return cache[hand]
    return rank


def _project(view, move, lex):
    from scrabble_engine.tiles import Tile
    require(move.score > 0, "check possible terminal root separately")
    board = view.board.copy()
    for p in move.placements:
        board.place(p.row, p.col, Tile(p.letter, p.is_blank))
    rank = _public_ranking(board, lex)
    refill = min(view.bag_count, len(move.placements))

    def policy(h):
        moves = rank(h)[:cap]
        return [(b, Fraction(1, len(moves))) for b in moves]

    for cap in (1, 3):
        yield collapse(view.unseen, view.opponent_rack_size, refill, policy)


def archive():
    from collections import defaultdict
    from statistics import median
    from plateau_references import boundary_roots, verified_native
    _, _, lex = verified_native()
    stats = defaultdict(Counter)
    costs = defaultdict(list)
    selected = 0
    for _, view, full, equity, top, chosen in boundary_roots():
        k = view.bag_count
        eligible = [a for a in full if len(a) == k-1 and
                    full[a].score >= top[chosen] - 5 and
                    equity[a][0] >= equity[next(iter(top))][0] - 5]
        if not eligible or len(chosen) == k-1:
            continue
        selected += 1
        alt = min(eligible, key=lambda a: (-equity[a][0], a))
        require(len(alt) == k-1 and chosen != alt, "selection mismatch")
        alternatives = _project(view, full[alt], lex)
        controls = _project(view, full[chosen], lex)
        for cap, a, b in zip((1, 3), alternatives, controls, strict=True):
            require(a.unmodeled == b.unmodeled == 0, "incomplete model")
            cost = optimistic_cost(a, b)
            for key in (str(cap) + "/all", f"{cap}/{k}"):
                row = stats[key]
                row["roots"] += 1
                for label, obj in (("leave", a), ("recorded", b)):
                    row[label + "_branches"] += obj.branches
                    row[label + "_cells"] += len(obj.cells)
                    row[label + "_hands"] += obj.hands
                    row[label + "_unresolved_mass_sum"] += float(obj.nonempty)
                if cost is None:
                    row["cannot_order"] += 1
                else:
                    costs[key].append(cost)
    require(selected == 18, "root census changed")
    for key, vals in costs.items():
        stats[key].update(optimistic_min=min(vals), optimistic_median=median(vals),
                          optimistic_max=max(vals))
    return {"scope": "M1476 control, close unchosen, top N / starting bag",
            "selected": selected, "counts": stats}


if __name__ == "__main__":
    import json
    print(json.dumps(archive(), sort_keys=True, indent=2))
