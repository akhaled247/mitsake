"""Independent path and discrete transport checks for policy contrasts."""
from fractions import Fraction as F
from itertools import permutations, product
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))

from policy_contrast import contrast_bounds, difference_sample, transport


class PolicyContrastTest(unittest.TestCase):
    def test_marginals_minimum_proxy_cost_and_complete_cancellation(self):
        p = [F(i, 6) for i in [1, 3, 2, 0, 0]]
        q = [F(i, 6) for i in [1, 0, 0, 2, 3]]
        prediction = [5, 0, 4, 9, 2]
        plan = transport(p, q, prediction)
        self.assertEqual(transport(p, p, prediction), ())
        self.assertLessEqual(len(plan), 3)
        self.assertEqual(contrast_bounds(plan, {}), (-F(5, 6), F(5, 6)))
        cost = sum(w*(prediction[a]-prediction[b])**2 for a, b, w in plan)
        self.assertEqual(cost, min(sum((prediction[i]-prediction[j])**2
            for i, j in zip(order, [1, 1, 1, 2, 2])) for order in permutations([3, 3, 4, 4, 4])) / F(6))
        for values in product([0, F(1, 2), 1], repeat=len(p)):
            truth = sum((y-x)*v for x, y, v in zip(p, q, values))
            self.assertEqual(contrast_bounds(plan, {i: (x, x) for i, x in enumerate(values)}),
                             (truth, truth))
            lo, hi = contrast_bounds(plan, {1: (values[1], values[1])})
            self.assertTrue(lo <= truth <= hi)

    def test_positive_sampling_and_adversarially_bad_predictor(self):
        p = [1, 0, 0]
        q = [F(1, 4), F(1, 2), F(1, 4)]
        m = [1, 0, F(1, 2)]
        edges = transport(p, q, m)
        for rewards in product([0, 1], repeat=3):
            truth = sum((y-x)*u for x, y, u in zip(p, q, rewards))
            prop = [F(1, 10), F(9, 10)]
            result = sum(prop[i] * difference_sample(edges, m, prop, i, rewards[a]-rewards[b])
                         for i, (a, b, _) in enumerate(edges))
            self.assertEqual(truth, result)
        for prop in ([0, 1], [F(1, 4), F(1, 4)]):
            with self.assertRaises(ValueError):
                difference_sample(edges, m, prop, 0, 0)
        with self.assertRaises(ValueError):
            transport([1.0, 0.0], [0.0, 1.0], [1, 0])

    def test_baseline_visits_require_candidate_continuation(self):
        # Two decisions. Stop now = draw. Enter stage two = win iff second action.
        # The revision makes both entry and the later win more likely.
        p, q = [F(3, 4), F(1, 4)], [F(1, 4), F(3, 4)]
        edges = transport(p, q, [0, 1])

        def value(policy):
            return policy[0]/2 + policy[1]**2

        def total(suffix, visits):
            first = sum(w*([F(1, 2), suffix[1]][a]-[F(1, 2), suffix[1]][b])
                        for a, b, w in edges)
            second = sum(w*(a-b) for a, b, w in edges)
            return first + visits[1]*second

        self.assertEqual(total(q, p), value(q)-value(p))
        self.assertEqual(total(p, q), value(q)-value(p))
        self.assertNotEqual(total(p, p), value(q)-value(p))


if __name__ == "__main__":
    unittest.main()
