"""M840 exact synthetic test of persistent latent exchange-policy inference."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import random
import sys
import time
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))

from scrabble_engine.m840_latent_exchange_policy import (  # noqa: E402
    TYPES,
    action_probability,
    exchange_actions,
    exchange_sequence_posterior,
    preferred_action,
    rack_brier,
    type_probability,
)
from scrabble_engine.m840_physical_oracle import (  # noqa: E402
    physical_instance_posterior,
)


POOLS = (
    Counter({"A": 2, "B": 2, "C": 1, "D": 1, "E": 1, "F": 1, "G": 1, "?": 1}),
    Counter({"A": 3, "B": 1, "C": 2, "D": 1, "E": 1, "F": 1, "G": 1}),
    Counter({face: 1 for face in "ABCDEFGHIJ"}),
)
EPISODES_PER_POOL_TYPE = 24
DEADLINE_SECONDS = 60.0


def _draw(rng: random.Random, rack: list[str], bag: list[str], action: tuple[str, ...]):
    needed = Counter(action)
    kept = []
    for face in rack:
        if needed[face]:
            needed[face] -= 1
        else:
            kept.append(face)
    if any(needed.values()):
        raise AssertionError("sampled exchange action is absent from rack")
    indices = rng.sample(range(len(bag)), len(action))
    selected = set(indices)
    replacement = [bag[i] for i in indices]
    remainder = [face for i, face in enumerate(bag) if i not in selected]
    remainder.extend(action)
    return sorted(kept + replacement), remainder


def sample_episode(pool: Counter[str], true_type: str, seed: int) -> dict:
    rng = random.Random(seed)
    physical = [face for face, n in sorted(pool.items()) for _ in range(n)]
    rack_ids = sorted(rng.sample(range(len(physical)), 3))
    rack = [physical[i] for i in rack_ids]
    bag = [face for i, face in enumerate(physical) if i not in set(rack_ids)]
    evidence = []
    for _ in range(2):
        actions = exchange_actions(rack)
        preferred = preferred_action(rack, true_type)
        if rng.randrange(4) == 0:
            action = actions[rng.randrange(len(actions))]
        else:
            action = preferred
        evidence.append(action)
        rack, bag = _draw(rng, rack, bag, action)
    if len(rack) != 3 or len(bag) != 7:
        raise AssertionError("M840 episode changed rack or bag size")
    return {
        "seed": seed,
        "true_type": true_type,
        "observed_exchanges": [list(a) for a in evidence],
        "true_current_rack": sorted(rack),
    }


def _marginal_rack(posterior) -> dict[tuple[str, ...], Fraction]:
    return dict(posterior.rack_probabilities)


def _physical_rack_marginal(joint: dict, persistent: bool) -> dict:
    if not persistent:
        return joint
    result: dict[tuple[str, ...], Fraction] = {}
    for (_, rack), probability in joint.items():
        result[rack] = result.get(rack, Fraction(0)) + probability
    return result


def preflight() -> dict:
    pool = POOLS[0]
    observations = (("A",), ("B",))
    for persistent in (True, False):
        predicted = exchange_sequence_posterior(
            pool, 3, observations, persistent_type=persistent
        )
        oracle, _ = physical_instance_posterior(
            pool, 3, observations, persistent_type=persistent
        )
        if _physical_rack_marginal(oracle, persistent) != _marginal_rack(predicted):
            raise AssertionError("seed-free M840 posterior differs from physical oracle")
    one = (("A",),)
    persistent_one = exchange_sequence_posterior(pool, 3, one, persistent_type=True)
    reset_one = exchange_sequence_posterior(pool, 3, one, persistent_type=False)
    if _marginal_rack(persistent_one) != _marginal_rack(reset_one):
        raise AssertionError("one-observation persistent/reset null control differs")
    return {
        "status": "PASS",
        "physical_oracle_cases": 2,
        "one_observation_null_exact": True,
        "episode_seed_frame_touched": False,
        "episode_count": 0,
    }


def run_experiment() -> dict:
    started = time.perf_counter()
    deadline = started + DEADLINE_SECONDS
    episodes = []
    seed = 8400001
    for pool_index, pool in enumerate(POOLS):
        for type_index, true_type in enumerate(TYPES):
            for replicate in range(EPISODES_PER_POOL_TYPE):
                expected_seed = 8400001 + pool_index * 48 + type_index * 24 + replicate
                if seed != expected_seed:
                    raise AssertionError("M840 episode seed assignment drift")
                episodes.append({"pool_index": pool_index, **sample_episode(pool, true_type, seed)})
                seed += 1

    posterior_cache = {}
    oracle_cache = {}
    episode_rows = []
    pool_scores = defaultdict(lambda: {"persistent": [], "reset": []})
    type_accuracy = []
    for index, episode in enumerate(episodes):
        if time.perf_counter() > deadline:
            raise TimeoutError("M840 episode evaluation exceeded its 60s cap")
        pidx = episode["pool_index"]
        pool = POOLS[pidx]
        evidence = tuple(tuple(a) for a in episode["observed_exchanges"])
        pair_key = (pidx, evidence)
        for persistent, label in ((True, "persistent"), (False, "reset")):
            cache_key = (*pair_key, persistent)
            if cache_key not in posterior_cache:
                posterior_cache[cache_key] = exchange_sequence_posterior(
                    pool, 3, evidence, persistent_type=persistent, deadline=deadline
                )
                oracle_cache[cache_key] = physical_instance_posterior(
                    pool, 3, evidence, persistent_type=persistent, deadline=deadline
                )
                oracle_joint, oracle_evidence = oracle_cache[cache_key]
                predicted = posterior_cache[cache_key]
                predicted_joint = (
                    {(kind, rack): probability
                     for kind, rack, probability in predicted.type_rack_probabilities}
                    if persistent else _marginal_rack(predicted)
                )
                if oracle_joint != predicted_joint:
                    raise AssertionError(f"M840 physical oracle mismatch for {cache_key}")
                if oracle_evidence != predicted.evidence_probability:
                    raise AssertionError(f"M840 evidence mass mismatch for {cache_key}")
            posterior = posterior_cache[cache_key]
            episode_rows.append({
                "seed": episode["seed"],
                "pool_index": pidx,
                "true_type": episode["true_type"],
                "observed_exchanges": episode["observed_exchanges"],
                "true_current_rack": episode["true_current_rack"],
                f"{label}_rack_brier": str(rack_brier(posterior, episode["true_current_rack"])),
                f"{label}_rack_support": len(posterior.rack_probabilities),
                f"{label}_evidence_probability": str(posterior.evidence_probability),
                **({"persistent_true_type_probability": str(
                    type_probability(posterior, episode["true_type"])
                )} if persistent else {}),
            })
            pool_scores[pidx][label].append(rack_brier(posterior, episode["true_current_rack"]))
            if persistent:
                type_accuracy.append(type_probability(posterior, episode["true_type"]))

        first_only = exchange_sequence_posterior(
            pool, 3, (evidence[0],), persistent_type=True, deadline=deadline
        )
        first_reset = exchange_sequence_posterior(
            pool, 3, (evidence[0],), persistent_type=False, deadline=deadline
        )
        if _marginal_rack(first_only) != _marginal_rack(first_reset):
            raise AssertionError("M840 one-observation posterior null control failed")

    pool_results = []
    pooled_persistent = []
    pooled_reset = []
    for pidx in range(len(POOLS)):
        persistent_scores = pool_scores[pidx]["persistent"]
        reset_scores = pool_scores[pidx]["reset"]
        pmean = sum(persistent_scores, Fraction(0)) / len(persistent_scores)
        rmean = sum(reset_scores, Fraction(0)) / len(reset_scores)
        pooled_persistent.extend(persistent_scores)
        pooled_reset.extend(reset_scores)
        pool_results.append({
            "pool_index": pidx,
            "episodes": len(persistent_scores),
            "persistent_mean_brier": float(pmean),
            "reset_mean_brier": float(rmean),
            "persistent_better": pmean < rmean,
        })
    persistent_mean = sum(pooled_persistent, Fraction(0)) / len(pooled_persistent)
    reset_mean = sum(pooled_reset, Fraction(0)) / len(pooled_reset)
    relative_reduction = float((reset_mean - persistent_mean) / reset_mean) if reset_mean else 0.0
    better_pools = sum(row["persistent_better"] for row in pool_results)
    exact_pass = len(posterior_cache) > 0 and len(episode_rows) == 288
    brier_pass = better_pools >= 2 and relative_reduction >= 0.05
    status = "SYNTHETIC_PASS" if exact_pass and brier_pass else "SYNTHETIC_GATE_FAIL"
    return {
        "experiment_id": "M-840",
        "status": status,
        "episode_count": len(episodes),
        "posterior_model_episode_rows": len(episode_rows),
        "unique_pool_evidence_pairs": len(posterior_cache) // 2,
        "oracle_comparisons": len(oracle_cache),
        "all_oracle_posteriors_exact": True,
        "one_observation_null_exact": True,
        "pool_results": pool_results,
        "pooled_persistent_brier": float(persistent_mean),
        "pooled_reset_brier": float(reset_mean),
        "pooled_relative_brier_reduction": relative_reduction,
        "persistent_better_pool_count": better_pools,
        "mean_true_type_posterior": float(sum(type_accuracy, Fraction(0)) / len(type_accuracy)),
        "gates": {
            "physical_oracle_exact_all_unique_evidence": exact_pass,
            "one_observation_null": True,
            "persistent_better_at_least_2_of_3_pools": better_pools >= 2,
            "pooled_relative_brier_reduction_at_least_5pct": relative_reduction >= 0.05,
        },
        "elapsed_seconds": time.perf_counter() - started,
        "seed_frame": [8400001, 8400144],
        "nwl23": False,
        "macondo": False,
        "episode_rows": episode_rows,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--preflight", action="store_true")
    parser.add_argument(
        "--output",
        type=Path,
        default=ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments" / "M-840_results.json",
    )
    args = parser.parse_args()
    if args.preflight:
        result = preflight()
    else:
        try:
            result = run_experiment()
        except TimeoutError as error:
            result = {
                "experiment_id": "M-840", "status": "RESOURCE_STOP",
                "error": str(error), "seed_frame": [8400001, 8400144],
                "seed_frame_touched": True, "nwl23": False, "macondo": False,
            }
        except Exception as error:
            result = {
                "experiment_id": "M-840", "status": "CORRECTNESS_FAILURE",
                "error_type": type(error).__name__, "error": str(error),
                "seed_frame": [8400001, 8400144], "seed_frame_touched": True,
                "nwl23": False, "macondo": False,
            }
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
    if result.get("status") not in ("PASS", "SYNTHETIC_PASS", "SYNTHETIC_GATE_FAIL"):
        raise SystemExit(2)


if __name__ == "__main__":
    main()
