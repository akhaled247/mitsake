"""Checks for matched donor and search support controls."""
from math import sqrt
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))

from collections import Counter

from opening_geometry import crossfit, donor_pairs, orbit, paired_jackknife, physical, transpose


class OpeningTest(unittest.TestCase):
    def test_held_out_sign_reversal_and_tie(self):
        # Each donor favors a different challenger. Reusing the training
        # evaluations to value that winner would reverse the conclusion.
        a = {1: 4, 2: 4}
        b = {1: 0, 2: 9}
        c = {1: 9, 2: 0}
        self.assertEqual(crossfit({"a": a, "b": b, "c": c}, "a"),
                         dict(switch=1, train=4, holdout=-5))
        self.assertEqual(crossfit({"a": a, "z": a}, "z")["switch"], 0)
        with self.assertRaises(ValueError):
            crossfit({"a": a, "b": {2: 0}}, "a")
        with self.assertRaises(ValueError):
            crossfit({"a": {1: 3, 3: 0}}, "a")

    def test_held_out_pairs_use_different_compatible_donors(self):
        donors = [Counter(x) for x in "AABB"]
        self.assertEqual(list(donor_pairs([0, 1, 2, 3], donors, Counter("AB"))),
                         [(0, 2), (1, 2), (2, 0), (3, 0)])
        with self.assertRaises(ValueError):
            list(donor_pairs([0, 1, 2, 3], donors, Counter("A")))

    def test_two_roles_per_deal(self):
        # Sparse design. Omitting board i alone incorrectly retains its
        # role as a probe of the other two boards.
        rows = {0: {1: 6, 2: 2}, 1: {0: 8, 2: 0}, 2: {0: 0, 1: 2}}
        result = paired_jackknife(rows, 3)
        self.assertEqual(result["difference"], 3)
        # Delete 0,1,2 gives means 1,1,7.
        self.assertAlmostEqual(result["jackknife_se"], sqrt(2/3*(4+4+16)))
        with self.assertRaises(ValueError):
            paired_jackknife({0: {0: 1, 1: 2}, 1: {0: 3, 2: 4}}, 3)

    def test_blank_and_direction(self):
        a = ((7, 7, "A", False), (7, 8, "B", True))
        b = ((7, 7, "B", True), (7, 8, "A", False))
        self.assertEqual(physical(a), ("?", "A"))
        self.assertEqual(physical(a), physical(b))
        self.assertEqual(transpose(transpose(a)), a)
        self.assertEqual(orbit(a), orbit(transpose(a)))
        self.assertNotEqual(orbit(a), orbit(b))


if __name__ == "__main__":
    unittest.main()
