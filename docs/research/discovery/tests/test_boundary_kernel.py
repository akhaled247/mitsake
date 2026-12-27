"""Labeled-tile sequence oracle independent of the multiset decomposition."""
from collections import Counter
from fractions import Fraction as F
from itertools import permutations
from math import factorial
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))

from boundary_kernel import Cell, Reply, collapse, optimistic_cost

PASS = Reply((), ())


def toy_response(hand):
    # Different board cells using identical physical tiles must remain distinct.
    return [(PASS, F(1, 10)), (Reply((1,), hand[:1]), F(2, 10)),
            (Reply((2,), hand[:1]), F(1, 10)), (Reply((3,), hand[:2]), F(4, 10))]


def labeled(pool, h, d):
    cells = Counter()
    unmodeled = nonempty = F()
    for order in permutations(pool):
        # Starting rack followed by actual ordered bag. Repeated faces
        # deliberately appear once per labeling, including blanks.
        hand = sorted(order[:h])
        bag = list(order[h:])
        drawn = tuple(sorted(bag.pop(0) for _ in range(d)))
        remaining_mass = F(1)
        for play, weight in toy_response(tuple(hand)):
            remaining_mass -= weight
            opp, rest = hand.copy(), bag.copy()
            for x in play.spent:
                opp.remove(x)
            while rest and len(opp) < h:
                opp.append(rest.pop(0))
            if rest:
                nonempty += weight
            else:
                cells[Cell(drawn, play, tuple(sorted(opp)))] += weight
        unmodeled += remaining_mass
    n = factorial(len(pool))
    return {k: v/n for k, v in cells.items()}, unmodeled/n, nonempty/n


class BoundaryKernelTest(unittest.TestCase):
    def test_all_numbered_orders(self):
        for pool in ["ABC", "AAAB", "AAB??", "ABCDE", "?AAABB"]:
            for h in range(1, len(pool)):
                for d in range(1, len(pool)-h+1):
                    k = collapse(pool, h, d, toy_response)
                    self.assertEqual((k.cells, k.unmodeled, k.nonempty), labeled(pool, h, d))
                    self.assertEqual(k.interval({}), (0, 1))
                    lo, hi = k.interval({c: (F(1, 2), F(1, 2)) for c in k.cells})
                    self.assertEqual(hi-lo, k.unmodeled + k.nonempty)
                    self.assertEqual(lo, (1-k.unmodeled-k.nonempty)/2)

    def test_policy_cannot_choose_after_observing_the_last_tile(self):
        seen = set()

        def policy(hand):
            self.assertNotIn(hand, seen)
            seen.add(hand)
            return [(Reply((1,), ("A",)), 1)] if "A" in hand else [(PASS, 1)]

        k = collapse("AABC", 2, 1, policy)
        self.assertEqual(len(seen), 4)
        # Given draw B, T=AAC. A is playable even with one A held out.
        cell = Cell(("B",), Reply((1,), ("A",)), ("A", "C"))
        self.assertEqual(k.cells[cell], F(1, 4))
        self.assertLess(len(k.cells), k.branches)
        self.assertEqual(k.nonempty, F(1, 6))
        self.assertEqual(k.interval({cell: (1, 1)}), (F(1, 4), 1))
        self.assertEqual(k.interval({cell: (0, 0)}), (0, F(3, 4)))

    def test_pass_empty_or_missing_and_partial_mass(self):
        k = collapse("ABC", 1, 1, lambda h: [(PASS, F(1, 2))])
        self.assertEqual((k.unmodeled, k.nonempty, k.cells), (F(1, 2), F(1, 2), {}))
        k = collapse("ABC", 1, 2, lambda h: [(PASS, 1)])
        self.assertEqual((k.unmodeled, k.nonempty, len(k.cells)), (0, 0, 3))
        self.assertEqual(k.interval({c: (0, 0) for c in k.cells}), (0, 0))
        for invalid in [(1, 0), (0, 2), (0, 0.99)]:
            with self.assertRaises(ValueError):
                k.interval({next(iter(k.cells)): invalid})
        with self.assertRaises(ValueError):
            k.interval({None: (1, 1)})

    def test_optimistic_bound_is_strict_and_respects_unmodeled_mass(self):
        k = collapse("AB", 1, 1, lambda h: [(PASS, 1)])
        # Two equal half-mass cells per action. Resolving one per side
        # most favorably reaches equality, never strict separation.
        self.assertEqual(optimistic_cost(k, k), 3)
        half = collapse("AB", 1, 1, lambda h: [(PASS, F(1, 2))])
        self.assertIsNone(optimistic_cost(half, half))
        self.assertEqual(optimistic_cost(k, half), 3)

    def test_bad_policy_fails_closed(self):
        for response in [[(PASS, 1), (PASS, 1)], [(PASS, -1)], [(PASS, 1.0)],
                         [(Reply((1,), ("B",)), 1)], [(PASS, 2)],
                         [(PASS, 1), (Reply((1,), ("A",)), F(1, 2))]]:
            with self.assertRaises(ValueError):
                collapse("AAA", 1, 1, lambda h: response)
        with self.assertRaises(ValueError):
            collapse("AB", 1, 2, toy_response)


if __name__ == "__main__":
    unittest.main()
