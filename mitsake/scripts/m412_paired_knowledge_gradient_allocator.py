"""M-412 paired knowledge-gradient allocation diagnostic (research only)."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import random
import statistics
import sys
import time
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scripts.m377_paired_sequential_move_identification import _draw_world, _value
from scripts.m386_fresh_position_paired_racing import _sequential, _uniform
from scripts.m411_multiphase_paired_racing_interaction import select_roots

EXPERIMENT_ID = "M-412"
METHODS = ("independent_uniform", "paired_uniform", "paired_sequential", "paired_kg")
DISCOVERY_BUDGET = 96
HOLDOUT_WORLDS = 128
ROOT_CAP_SECONDS = 180.0
WHOLE_CAP_SECONDS = 1800.0
U64_MASK = (1 << 64) - 1


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _seed(label: str, root: dict) -> int:
    raw = (f"M412:{label}:{root['seed']}:{root['game_index']}:{root['turn_index']}"
           f":{root['phase']}").encode("ascii")
    return int.from_bytes(hashlib.sha256(raw).digest()[:8], "little")


def _normal_ei(mean: float, threshold: float, sd: float) -> float:
    """E[(Normal(mean, sd)-threshold)+], with deterministic zero-sd limit."""
    delta = mean - threshold
    if sd <= 0.0:
        return max(delta, 0.0)
    z = delta / sd
    cdf = 0.5 * (1.0 + math.erf(z / math.sqrt(2.0)))
    density = math.exp(-0.5 * z * z) / math.sqrt(2.0 * math.pi)
    return delta * cdf + sd * density


def paired_kg(root: dict, seed: int, deadline: float) -> dict:
    candidates = root["candidates"]
    view = root["view"]
    unseen = root["unseen"]
    opponent_size = root["opponent_size"]
    rng = random.Random(seed)
    deltas: list[list[float]] = [[] for _ in candidates]
    counts = [0] * len(candidates)
    allocations = [0] * len(candidates)
    evaluations = 0

    # Two shared worlds give every candidate an initial paired comparison.
    for world_index in range(2):
        world = _draw_world(rng, unseen, opponent_size)
        world_seed = (seed + world_index) & U64_MASK
        baseline = _value(view, candidates[0], world, world_seed, deadline)
        evaluations += 1
        for i in range(1, len(candidates)):
            value = _value(view, candidates[i], world, world_seed, deadline)
            deltas[i].append(value - baseline)
            counts[i] += 1
            evaluations += 1

    pooled_ss = 0.0
    pooled_df = 0
    for i in range(1, len(candidates)):
        mu = statistics.fmean(deltas[i])
        pooled_ss += sum((x - mu) ** 2 for x in deltas[i])
        pooled_df += len(deltas[i]) - 1
    observation_variance = max(1.0, pooled_ss / max(pooled_df, 1))

    # Two initial shared worlds cost 24 evaluations; 36 paired queries use the rest.
    for query_index in range(36):
        means = [statistics.fmean(deltas[i]) if deltas[i] else -math.inf
                 for i in range(len(candidates))]
        scores = []
        for i in range(1, len(candidates)):
            n = counts[i]
            threshold = max(0.0, *(means[j] for j in range(1, len(candidates)) if j != i))
            # Flat-normal posterior: the next posterior mean has variance
            # sigma^2/[n(n+1)] under the frozen common-variance approximation.
            next_mean_sd = math.sqrt(observation_variance / (n * (n + 1)))
            expected_terminal_value = threshold + _normal_ei(means[i], threshold, next_mean_sd)
            scores.append((expected_terminal_value, -i, i))
        _, _, selected = max(scores)
        world = _draw_world(rng, unseen, opponent_size)
        world_seed = (seed + 1009 + query_index) & U64_MASK
        baseline = _value(view, candidates[0], world, world_seed, deadline)
        value = _value(view, candidates[selected], world, world_seed, deadline)
        deltas[selected].append(value - baseline)
        counts[selected] += 1
        allocations[selected] += 1
        evaluations += 2

    if evaluations != DISCOVERY_BUDGET:
        raise AssertionError(f"PKG used {evaluations} evaluations, expected {DISCOVERY_BUDGET}")
    means = [0.0] + [statistics.fmean(deltas[i]) for i in range(1, len(candidates))]
    choice = max(range(len(candidates)), key=lambda i: (means[i], -i))
    return {
        "choice": choice, "means": means, "counts": counts,
        "adaptive_pair_queries": allocations, "evaluations": evaluations,
        "paired_world_queries": 38,
        "pooled_observation_variance": observation_variance,
        "prior_model": "flat normal mean; empirical pooled common observation variance",
    }


def _analyze_root(root: dict) -> dict:
    started = time.perf_counter()
    deadline = started + ROOT_CAP_SECONDS
    view, candidates = root["view"], root["candidates"]
    unseen, opponent_size = root["unseen"], root["opponent_size"]
    methods = {}
    stream_hashes = {}
    config = {
        "independent_uniform": ("uniform", False),
        "paired_uniform": ("uniform", True),
        "paired_sequential": ("sequential", True),
    }
    for name, (kind, paired) in config.items():
        seed = _seed("discovery:" + name, root)
        stream_hashes[name] = hashlib.sha256(str(seed).encode("ascii")).hexdigest()
        if kind == "uniform":
            method = _uniform(candidates, view, unseen, opponent_size, seed, paired, deadline)
        else:
            method = _sequential(candidates, view, unseen, opponent_size, seed, paired, deadline)
        if method["evaluations"] != DISCOVERY_BUDGET:
            raise ValueError(f"{name} did not use the frozen 96-evaluation budget")
        methods[name] = method

    kg_seed = _seed("discovery:paired_kg", root)
    stream_hashes["paired_kg"] = hashlib.sha256(str(kg_seed).encode("ascii")).hexdigest()
    methods["paired_kg"] = paired_kg(root, kg_seed, deadline)

    holdout_seed = _seed("holdout", root)
    holdout_hash = hashlib.sha256(str(holdout_seed).encode("ascii")).hexdigest()
    if holdout_hash in stream_hashes.values() or len(set(stream_hashes.values())) != len(METHODS):
        raise ValueError("M-412 discovery/holdout streams collided")
    rng = random.Random(holdout_seed)
    holdout = [[] for _ in candidates]
    for world_index in range(HOLDOUT_WORLDS):
        world = _draw_world(rng, unseen, opponent_size)
        world_seed = (holdout_seed + world_index) & U64_MASK
        for i, move in enumerate(candidates):
            holdout[i].append(_value(view, move, world, world_seed, deadline))
    holdout_means = [statistics.fmean(x) for x in holdout]
    oracle = max(range(len(candidates)), key=lambda i: (holdout_means[i], -i))
    for method in methods.values():
        method["holdout_regret"] = holdout_means[oracle] - holdout_means[method["choice"]]
        method["holdout_oracle_match"] = method["choice"] == oracle
    elapsed = time.perf_counter() - started
    if elapsed > ROOT_CAP_SECONDS:
        raise TimeoutError("M-412 root exceeded its frozen 180-second cap")
    return {
        "seed": root["seed"], "game_index": root["game_index"],
        "turn_index": root["turn_index"], "phase": root["phase"],
        "bag_count": root["bag_count"], "candidate_count": len(candidates),
        "candidate_hash": root["candidate_hash"], "methods": methods,
        "holdout_worlds": HOLDOUT_WORLDS, "holdout_oracle_index": oracle,
        "holdout_candidate_means": holdout_means,
        "discovery_stream_hashes": stream_hashes, "holdout_stream_hash": holdout_hash,
        "elapsed_seconds": elapsed,
    }


def _cluster_bootstrap(seed_deltas: dict[int, list[float]]) -> list[float]:
    games = sorted(seed_deltas)
    rng = random.Random(4120001)
    samples = []
    for _ in range(10_000):
        selected = rng.choices(games, k=len(games))
        values = [x for game in selected for x in seed_deltas[game]]
        samples.append(statistics.fmean(values))
    samples.sort()
    return [samples[249], samples[9749]]


def run(trace: Path, audit: Path, output: Path) -> dict:
    if output.exists():
        raise FileExistsError(f"refusing to overwrite {output}")
    progress = output.with_suffix(output.suffix + ".progress.jsonl")
    if progress.exists():
        raise FileExistsError(f"refusing to overwrite {progress}")
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    roots = select_roots(trace, audit, lexicon)
    started = time.perf_counter()
    raw_roots = []
    with progress.open("x", encoding="utf-8") as stream:
        stream.write(json.dumps({
            "kind": "manifest", "experiment_id": EXPERIMENT_ID,
            "trace_sha256": sha256(trace), "audit_sha256": sha256(audit),
            "roots": [{k: r[k] for k in ("phase", "seed", "game_index", "turn_index", "bag_count", "candidate_hash")} for r in roots],
            "methods": METHODS, "discovery_evaluations_each": DISCOVERY_BUDGET,
            "holdout_worlds": HOLDOUT_WORLDS,
        }) + "\n")
        stream.flush()
        for index, root in enumerate(roots):
            if time.perf_counter() - started > WHOLE_CAP_SECONDS:
                raise TimeoutError("M-412 exceeded its 1,800-second whole-run cap")
            row = _analyze_root(root)
            raw_roots.append(row)
            stream.write(json.dumps({"kind": "root", "root_index": index, **row}) + "\n")
            stream.flush()

    by_game: dict[int, list[float]] = defaultdict(list)
    phase_results = {}
    for phase in ("early", "middle", "late"):
        subset = [r for r in raw_roots if r["phase"] == phase]
        phase_results[phase] = {}
        for method in METHODS:
            phase_results[phase][method] = {
                "mean_regret": statistics.fmean(r["methods"][method]["holdout_regret"] for r in subset),
                "oracle_matches": sum(r["methods"][method]["holdout_oracle_match"] for r in subset),
            }
        for root in subset:
            by_game[root["seed"]].append(
                root["methods"]["paired_kg"]["holdout_regret"]
                - root["methods"]["paired_sequential"]["holdout_regret"]
            )
    if len(by_game) != 10 or any(len(v) != 3 for v in by_game.values()):
        raise ValueError("M-412 requires three complete phase roots for each of ten games")
    per_root = [r["methods"]["paired_kg"]["holdout_regret"]
                - r["methods"]["paired_sequential"]["holdout_regret"] for r in raw_roots]
    ci = _cluster_bootstrap(by_game)
    result = {
        "experiment_id": EXPERIMENT_ID, "status": "complete",
        "trace_sha256": sha256(trace), "audit_sha256": sha256(audit),
        "roots": raw_roots, "phase_results": phase_results,
        "paired_kg_minus_paired_sequential_root_deltas": per_root,
        "paired_kg_minus_paired_sequential_mean": statistics.fmean(per_root),
        "paired_kg_minus_paired_sequential_game_cluster_bootstrap_95": ci,
        "mechanism_followup_gate_pass": statistics.fmean(per_root) <= -1.0 and ci[1] < 0,
        "all_methods_exact_96_evaluations": all(
            r["methods"][m]["evaluations"] == DISCOVERY_BUDGET for r in raw_roots for m in METHODS
        ),
        "interpretation_limit": "Reused M-411 public roots; fixed-evaluator move-identification only, no strength inference.",
    }
    output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--trace", type=Path, required=True)
    parser.add_argument("--audit", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = run(args.trace, args.audit, args.output)
    print(json.dumps({k: v for k, v in result.items() if k != "roots"}, indent=2))


if __name__ == "__main__":
    main()
