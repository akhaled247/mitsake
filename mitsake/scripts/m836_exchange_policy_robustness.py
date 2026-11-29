"""Exact finite-state robustness study for M835 exchange rack beliefs."""
from __future__ import annotations

import json
import time
from collections import Counter
from fractions import Fraction
from itertools import combinations
from math import comb
from pathlib import Path
import sys

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "mitsake"))
from scrabble_engine.m835_exchange_belief import exchange_conditioned_rack_belief


ROOT = REPO_ROOT
OUT = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments" / "M-836_synthetic_results.json"
POOLS = (
    ({"A": 2, "B": 2, "?": 1, "C": 3}, 1),
    ({"A": 3, "B": 2, "?": 1, "C": 3}, 2),
    ({"A": 3, "B": 2, "?": 1, "C": 3, "D": 1}, 3),
    ({"A": 2, "B": 2, "?": 2, "C": 3, "D": 1}, 3),
    ({"A": 3, "B": 2, "?": 1, "C": 3, "D": 2}, 4),
)
VOWELS = frozenset("AEIOU")


def actions(rack: tuple[str, ...], maximum: int) -> tuple[tuple[str, ...], ...]:
    result = set()
    for n in range(1, min(len(rack), maximum) + 1):
        for indexes in combinations(range(len(rack)), n):
            result.add(tuple(sorted(rack[i] for i in indexes)))
    return tuple(sorted(result))


def choose_action(policy: str, rack: tuple[str, ...], legal: tuple[tuple[str, ...], ...]):
    if policy == "matched_uniform":
        return {action: Fraction(1, len(legal)) for action in legal}
    if policy == "target_vowels":
        choices = []
        rack_counts = Counter(rack)
        for action in legal:
            kept = rack_counts - Counter(action)
            vowels = sum(kept[t] for t in VOWELS)
            choices.append(((abs(vowels - 2), -len(action), action), action))
        return {min(choices)[1]: Fraction(1)}
    if policy == "duplicate_removal":
        counts = Counter(rack)
        duplicate_action = tuple(sorted(
            tile for tile, count in counts.items() for _ in range(max(0, count - 1))
        ))
        if duplicate_action and duplicate_action in legal:
            return {duplicate_action: Fraction(1)}
        return {min((action for action in legal if len(action) == 1)): Fraction(1)}
    raise ValueError(policy)


def composition_brier(prediction: dict[str, float], target: Counter[str], size: int, faces) -> float:
    return sum((prediction.get(face, 0.0) - target[face] / size) ** 2 for face in faces)


def run_pool(pool: dict[str, int], rack_size: int, policy: str) -> dict:
    faces = tuple(sorted(pool))
    physical = tuple((face, i) for face in faces for i in range(pool[face]))
    bag_size = len(physical) - rack_size
    prior_den = comb(len(physical), rack_size)
    base = {face: pool[face] / len(physical) for face in faces}
    posterior_cache = {}
    loss_base = 0.0
    loss_treatment = 0.0
    action_mass = 0.0
    rack_world_count = 0
    draw_world_count = 0

    for rack_indexes in combinations(range(len(physical)), rack_size):
        rack_world_count += 1
        rack_tiles = tuple(physical[i] for i in rack_indexes)
        rack = tuple(sorted(face for face, _ in rack_tiles))
        legal = actions(rack, bag_size)
        action_distribution = choose_action(policy, rack, legal)
        old_rack_probability = 1.0 / prior_den
        for exchanged, action_probability in action_distribution.items():
            if exchanged not in posterior_cache:
                belief = exchange_conditioned_rack_belief(pool, rack_size, exchanged)
                posterior_cache[exchanged] = {
                    face: sum(float(p) * rack.count(face) / rack_size
                              for rack, p in belief.probabilities)
                    for face in faces
                }
            prediction = posterior_cache[exchanged]
            remaining_indexes = list(rack_indexes)
            returned = []
            for face in exchanged:
                match = next(i for i in remaining_indexes if physical[i][0] == face)
                remaining_indexes.remove(match)
                returned.append((face, len(physical) + len(returned)))
            bag = [physical[i] for i in range(len(physical)) if i not in rack_indexes]
            bag.extend(returned)
            draw_size = len(exchanged)
            draw_den = comb(len(bag), draw_size)
            common_weight = old_rack_probability * float(action_probability)
            action_mass += common_weight
            kept_faces = Counter(physical[i][0] for i in remaining_indexes)
            for draw_indexes in combinations(range(len(bag)), draw_size):
                draw_world_count += 1
                target = kept_faces + Counter(bag[i][0] for i in draw_indexes)
                weight = common_weight / draw_den
                loss_base += weight * composition_brier(base, target, rack_size, faces)
                loss_treatment += weight * composition_brier(prediction, target, rack_size, faces)

    if abs(action_mass - 1.0) > 1e-12:
        raise AssertionError((policy, "joint action probability", action_mass))
    return {
        "expected_brier_uniform": loss_base,
        "expected_brier_m835": loss_treatment,
        "relative_brier_reduction": 1.0 - loss_treatment / loss_base if loss_base else 0.0,
        "posterior_support_actions": len(posterior_cache),
        "old_rack_physical_worlds": rack_world_count,
        "redraw_subsets_enumerated": draw_world_count,
        "joint_action_probability_sum": action_mass,
    }


def main() -> None:
    started = time.perf_counter()
    policies = ("matched_uniform", "target_vowels", "duplicate_removal")
    rows = []
    for index, (pool, rack_size) in enumerate(POOLS, 1):
        for policy in policies:
            row = run_pool(pool, rack_size, policy)
            rows.append({"pool_index": index, "pool": pool, "rack_size": rack_size,
                         "policy": policy, **row})
    summary = {}
    for policy in policies:
        selected = [row for row in rows if row["policy"] == policy]
        b0 = sum(row["expected_brier_uniform"] for row in selected) / len(selected)
        b1 = sum(row["expected_brier_m835"] for row in selected) / len(selected)
        improved = sum(row["expected_brier_m835"] < row["expected_brier_uniform"] for row in selected)
        summary[policy] = {
            "equal_pool_brier_uniform": b0,
            "equal_pool_brier_m835": b1,
            "equal_pool_relative_reduction": 1.0 - b1 / b0 if b0 else 0.0,
            "pools_improved": improved,
            "matched_gate": policy != "matched_uniform" or (improved >= 4 and 1.0 - b1 / b0 >= 0.05),
            "mismatch_gate": policy == "matched_uniform" or (b1 <= b0 and improved >= 3),
        }
    output = {
        "experiment_id": "M-836",
        "status": "COMPLETED_EXACT_SYNTHETIC",
        "stage": "Tier 2 exact synthetic robustness diagnostic",
        "policies": list(policies),
        "pools": len(POOLS),
        "rows": rows,
        "summary": summary,
        "all_action_masses_normalized": all(abs(row["joint_action_probability_sum"] - 1) < 1e-12 for row in rows),
        "elapsed_seconds": time.perf_counter() - started,
        "interpretation": "Synthetic only; no real-opponent rack prediction, strength, or production inference.",
    }
    OUT.write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": output["status"], "summary": summary,
                      "elapsed_seconds": output["elapsed_seconds"]}, indent=2))


if __name__ == "__main__":
    main()
