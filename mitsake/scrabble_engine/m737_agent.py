"""Opt-in M737 root action evaluator using the exact-parity batch kernel."""
from __future__ import annotations

import math
import random
import time

from .agents import SearchAgent, _rank_search_candidates
from .moves import generate_plays
from .native_bridge import native_diagnostic_depth2_trial_values


class BatchDiagnosticAgent:
    """Evaluate a broad root support on common sampled racks under a hard budget."""

    def __init__(self, *, seed: int = 0, decision_budget_ms: float = 1100.0,
                 outer_budget_ms: float = 1200.0, max_worlds: int = 4,
                 batch_worlds: int = 4):
        if decision_budget_ms <= 0 or outer_budget_ms < decision_budget_ms:
            raise ValueError("invalid M737 decision budget")
        if max_worlds != 4 or batch_worlds != 4:
            raise ValueError("M737 preregisters exactly one 4-world batch")
        self.rng = random.Random(int(seed))
        self.decision_budget_ms = float(decision_budget_ms)
        self.outer_budget_ms = float(outer_budget_ms)
        self.max_worlds = int(max_worlds)
        self.batch_worlds = int(batch_worlds)
        self.fallback = SearchAgent(
            seed=int(seed) ^ 0x737,
            candidates=6,
            trials=4,
            exact_endgame=True,
            opponent_rack_model="uniform",
            reply_eval="max_score",
            rollout_utility="legacy",
            pair_trial_samples=False,
            isolated_trial_sampling=False,
            rollout_depth=1,
            rollout_depth_ms_cap=900.0,
            reject_score_sacrifice_override=True,
            candidate_pool="equity",
        )
        self.last_decision_stats: dict[str, object] = {}

    def choose(self, view):
        started = time.perf_counter()

        def fallback(reason: str):
            self.last_decision_stats = {
                "mode": "champion_fallback", "reason": reason,
                "elapsed_ms": (time.perf_counter() - started) * 1000.0,
                "worlds": 0,
            }
            return self.fallback.choose(view)

        if (len(view.rack) != 7 or int(view.bag_count) < 8
                or int(view.opponent_rack_size) < 1):
            return fallback("outside_registered_state_gate")
        plays = generate_plays(view.board, view.rack, view.lexicon)
        if len(plays) < 12:
            return fallback("fewer_than_12_legal_plays")
        candidates = _rank_search_candidates(
            plays, view, candidates=12, candidate_pool="equity_score_union"
        )[:12]
        if len(candidates) != 12:
            return fallback("support_below_12")
        if (time.perf_counter() - started) * 1000.0 >= self.decision_budget_ms - 100.0:
            return fallback("insufficient_time_for_complete_batch")

        unseen = [token for token, count in sorted(view.unseen.items())
                  for _ in range(int(count))]
        opponent_size = int(view.opponent_rack_size)
        if opponent_size > len(unseen):
            return fallback("public_inventory_inconsistent")
        worlds = [{
            "rack": self.rng.sample(unseen, opponent_size),
            "evaluator_seed": self.rng.getrandbits(64),
        } for _ in range(self.batch_worlds)]
        batch_started = time.perf_counter()
        matrix = native_diagnostic_depth2_trial_values(view, candidates, worlds)
        batch_ms = (time.perf_counter() - batch_started) * 1000.0
        if (len(matrix) != len(candidates)
                or any(len(row) != self.batch_worlds for row in matrix)
                or any(not math.isfinite(value) for row in matrix for value in row)):
            return fallback("invalid_batch_matrix")
        means = [sum(row) / self.batch_worlds for row in matrix]
        best = max(range(len(means)), key=lambda i: (means[i], -i))
        elapsed_ms = (time.perf_counter() - started) * 1000.0
        self.last_decision_stats = {
            "mode": "batch_diagnostic", "worlds": self.batch_worlds,
            "candidates": len(candidates), "elapsed_ms": elapsed_ms,
            "batch_ms": batch_ms,
        }
        if elapsed_ms > self.outer_budget_ms:
            raise TimeoutError(f"M737 decision exceeded outer budget: {elapsed_ms:.3f}ms")
        return candidates[best]
