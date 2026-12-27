"""Independent finite enumeration checks for the offline scientific references."""
from collections import Counter
from fractions import Fraction
from itertools import combinations, product
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))

import plateau_references as ref
import selector_distribution as sel


def brute_selector(constants, replies, feasible, k):
    """Enumerate numbered tickets, no use of the polynomial or CDF formulas."""
    assignments = [list(product(row, repeat=k)) for row in replies]
    n = veto = 0
    frequencies = [Counter(), Counter()]
    for draws in product(*assignments):
        utilities = [Fraction(c) - Fraction(sum(d), k) for c, d in zip(constants, draws)]
        best = utilities.index(max(utilities))
        possible = [i for i, ok in enumerate(feasible) if ok]
        safe = max(possible, key=utilities.__getitem__)
        frequencies[0][best if feasible[best] else 0] += 1
        frequencies[1][safe] += 1
        veto += int(not feasible[best])
        n += 1
    laws = [[Fraction(count[i], n) for i in range(len(constants))] for count in frequencies]
    return (*laws, Fraction(veto, n))


class EvidenceMath(unittest.TestCase):
    def test_gate_signs_not_independent_endpoints(self):
        for rows in [[(2, -6), (-2, 6), (0, 0), (1, 0)],
                     [(3, 10), (2, -3), (1, -7), (-3, 0), (0, 5)],
                     [(0, 0)], [(2, 0)]]:
            expected = Counter()
            for signs in product([-1, 1], repeat=len(rows)):
                effect = sum(s * a for s, (a, b) in zip(signs, rows))
                spread = sum(s * b for s, (a, b) in zip(signs, rows))
                if Fraction(effect, 4 * len(rows)) >= Fraction(2, 100) and spread > 0:
                    expected[effect] += 1
            self.assertEqual(ref.screen_counts(rows), expected)

    def test_guard_and_physical_leave_groups(self):
        a = ((1, 2, "A", False),)
        b = ((1, 3, "A", False),)
        c = ((1, 2, "A", True),)
        d = ((1, 2, "B", True),)
        ranks = {a: 6, b: 6, c: 5, d: 6}
        row = ref.support_counts(ranks, b)
        self.assertEqual((row["reachable"], row["same_leave_override"]), (3, 1))
        self.assertFalse(ref.support_counts(ranks, d)["same_leave_override"])
        self.assertTrue(ref.support_counts({c: 2, d: 3}, d)["same_leave_override"])
        self.assertTrue(ref.support_counts({a: 6, b: 5}, a)["anchor_only_by_guard"])
        with self.assertRaises(ValueError):
            ref.support_counts(ranks, c)

    def test_cluster_rate_includes_zero_exposure_and_common_shocks(self):
        rates = ref.paired_rates([Counter(S=1, O=1, S1=1), Counter(S=1, O=1, O1=1)])
        self.assertEqual(rates["difference"], 0)
        self.assertEqual(rates["cluster_se"], 1)
        rates = ref.paired_rates([Counter(S=2, O=1, S1=2, O1=1), Counter(S=2, O=1), Counter()])
        self.assertEqual(rates["cluster_se"], 0)
        self.assertAlmostEqual(ref.paired_rates(
            [Counter(S=2, S1=1, O=1, O1=1), Counter(S=1, O=1)]
        )["difference"], 1/6)
        with self.assertRaises(ValueError):
            ref.paired_rates([Counter(S=1, O=1), Counter(O1=1)])
        with self.assertRaises(ValueError):
            ref.control_data("UNRELEASED")

    def test_project_all_actual_numbered_subsets(self):
        # Duplicate faces, a voluntary blank substitution, no reply, and a
        # higher score with the same demand. Physical multiplicity matters.
        demands = [("AB", 7), ("A?", 6), ("?", 1), ("AA", 3), ("AB", 11), ("BCA", 19)]
        for pool in ["AAABB?", "AABB??CC", "CCCC", "ABC"]:
            for size in range(1, min(4, len(pool)) + 1):
                bag = sel.ReplyRacks(Counter(pool), size)
                projected = bag.histogram(bag.maxima([
                    (x, y) for x, y in demands if not Counter(x) - Counter(pool)
                ]))
                brute = Counter()
                for hand in combinations(pool, size):
                    brute[max([0] + [v for need, v in demands
                                     if not Counter(need) - Counter(hand)])] += 1
                self.assertEqual(brute, projected)

    def test_integer_convolution_carry_bound(self):
        self.assertEqual(sel.sum_distribution({12: 2}, 16), {192: 2**16})
        for k in (1, 2, 4):
            choices = [0, 0, 3, 7, 7]
            actual = sel.sum_distribution(Counter(choices), k)
            self.assertEqual(actual, Counter(map(sum, product(choices, repeat=k))))

    def test_independent_arms_ties_and_rejection(self):
        for constants, draws in [
            ([6, 5, 5], [[0, 1, 2], [0, 2], [0, 1]]),
            ([5.25, 5.25, 4.75], [[1, 0], [0, 1], [0, 0, 3]]),
            ([4, 4, 4], [[0], [0], [0]]),
        ]:
            for ok in ([True] * 3, [True, False, True], [True, True, False],
                       [True, False, False]):
                for k in (1, 2):
                    result = sel.decision(constants, list(map(Counter, draws)), ok, k)
                    self.assertEqual(result, brute_selector(constants, draws, ok, k))

    def test_more_samples_can_increase_loss_even_on_the_search_metric(self):
        row = sel._metrics([10, 9, 8], [{9: 1}, {4: 1}, {0: 3, 8: 1}],
                           [True, True, False], 0)
        self.assertEqual(row["fallback_loss"], 4)
        self.assertGreater(row["legacy_loss_16"], row["legacy_loss_4"])
        self.assertEqual(row["feasible_loss_4"], 0)
        # Conversely a veto can protect the best feasible leader from noise.
        row = sel._metrics([10, 9, 8], [{5: 1}, {2: 1, 8: 1}, {0: 1}],
                           [True, True, False], 0)
        self.assertLess(row["guard_cost_1"], 0)

    def test_signed_policy_difference_and_total_variation(self):
        p = [Fraction(i, 10) for i in (6, 1, 2, 1)]
        q = [Fraction(i, 10) for i in (2, 2, 1, 5)]
        self.assertEqual(sel.residual_pair(p, p), (0, (), ()))
        tv, pos, neg = sel.residual_pair(p, q)
        self.assertEqual(tv, Fraction(1, 2))
        self.assertEqual((sum(pos), sum(neg)), (1, 1))
        for rewards in product([0, Fraction(1, 2), 1], repeat=4):
            target = sum((b-a)*r for a, b, r in zip(p, q, rewards))
            self.assertEqual(target, tv*sum((a-b)*r for a, b, r in zip(pos, neg, rewards)))
            self.assertLessEqual(abs(target), tv)
        with self.assertRaises(ValueError):
            sel.residual_pair([1], [2, -1])
        with self.assertRaises(ValueError):
            sel.residual_pair([1, 0], [2, -1])

    def test_bad_mass_or_projection_fails_closed(self):
        with self.assertRaises(ValueError):
            sel.ReplyRacks(Counter(A=3, B=-1), 1)
        with self.assertRaises(ValueError):
            sel.ReplyRacks(Counter(A=1, B=2), 2).maxima([("AA", 100)])
        with self.assertRaises(ValueError):
            sel.decision([1], [{0: 0}], [True], 4)
        with self.assertRaises(ValueError):
            sel.decision([1], [{0: 1}], [False], 4)


if __name__ == "__main__":
    unittest.main()
