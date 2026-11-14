"""M-414 equal-budget test of independent versus shared KG warm starts."""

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
REPO = ROOT.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.search_sampling import stable_candidate_id
from scripts.m310_candidate_audit import _with_zero_streaks
from scripts.m377_paired_sequential_move_identification import (
    _draw_world,
    _root_context,
    _value,
)
from scripts.m386_fresh_position_paired_racing import _sequential, _uniform
from scripts.m411_multiphase_paired_racing_interaction import PHASES
from scripts.m412_paired_knowledge_gradient_allocator import (
    DISCOVERY_BUDGET,
    HOLDOUT_WORLDS,
    ROOT_CAP_SECONDS as IMPORTED_ROOT_CAP_SECONDS,
    _normal_ei,
    paired_kg as paired_kg_common_start,
)

EXPERIMENT_ID = "M-414"
ROOT_CAP_SECONDS = 240.0
BASE_SEED = 20267145
GAME_COUNT = 10
SEEDS = tuple(range(BASE_SEED, BASE_SEED + GAME_COUNT))
METHODS = (
    "independent_uniform",
    "paired_uniform",
    "paired_sequential",
    "kg_common_start",
    "kg_independent_start",
)
WHOLE_CAP_SECONDS = 1800.0
U64_MASK = (1 << 64) - 1


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _seed(label: str, root: dict) -> int:
    payload = (f"M414:{label}:{root['seed']}:{root['game_index']}"
               f":{root['turn_index']}:{root['phase']}").encode("ascii")
    return int.from_bytes(hashlib.sha256(payload).digest()[:8], "little")


def select_roots(trace: Path, audit_path: Path, lexicon) -> list[dict]:
    audit = json.loads(audit_path.read_text(encoding="utf-8"))
    summary = audit.get("summary", {})
    if (audit.get("experiment_id") != "M-414-observation"
            or not audit.get("integrity_pass")
            or summary.get("scheduled_games") != GAME_COUNT
            or summary.get("completed_valid_games") != GAME_COUNT
            or summary.get("excluded_games") or summary.get("privacy_violations")):
        raise ValueError("M-414 M-310 observation audit failed its frozen cohort gate")

    grouped: dict[tuple[int, int], list[dict]] = defaultdict(list)
    with trace.open(encoding="utf-8") as stream:
        for line in stream:
            if not line.strip():
                continue
            row = json.loads(line)
            if row.get("experiment_id") != "M-414-observation":
                raise ValueError("M-414 trace experiment identity mismatch")
            grouped[(int(row["seed"]), int(row["game_index"]))].append(row)

    expected = {(seed, seed - BASE_SEED) for seed in SEEDS}
    if set(grouped) != expected:
        raise ValueError("M-414 trace seed/index coverage differs from frozen ten-game block")

    roots = []
    for key in sorted(expected):
        rows = _with_zero_streaks(sorted(grouped[key], key=lambda r: int(r["turn_index"])))
        for phase, low, high in PHASES:
            eligible = [row for row in rows if row.get("agent_id") == "search"
                        and low <= int(row["bag_count_before"]) <= high]
            if not eligible:
                raise ValueError(f"missing {phase} root for frozen game {key}; no substitutions")
            row = min(eligible, key=lambda r: int(r["turn_index"]))
            view, candidates, unseen, opponent_size = _root_context(row, lexicon)
            if len(candidates) != 12:
                raise ValueError(f"expected 12 legal candidates for {phase} root {key}")
            ids = ",".join(str(stable_candidate_id(move)) for move in candidates).encode("ascii")
            roots.append({
                "row": row, "phase": phase, "seed": int(row["seed"]),
                "game_index": int(row["game_index"]),
                "turn_index": int(row["turn_index"]),
                "bag_count": int(row["bag_count_before"]), "view": view,
                "candidates": candidates, "unseen": unseen,
                "opponent_size": opponent_size,
                "candidate_hash": hashlib.sha256(ids).hexdigest(),
            })
    if len(roots) != 30:
        raise ValueError(f"expected 30 roots (10 per phase), found {len(roots)}")
    return roots


def paired_kg_independent_start(root: dict, seed: int, deadline: float) -> dict:
    candidates = root["candidates"]
    view = root["view"]
    unseen = root["unseen"]
    opponent_size = root["opponent_size"]
    deltas: list[list[float]] = [[] for _ in candidates]
    counts = [0] * len(candidates)
    allocations = [0] * len(candidates)
    arm_rngs = {
        i: random.Random(_seed(f"independent-start-arm-{i}", root))
        for i in range(1, len(candidates))
    }
    arm_world_counts = {i: 0 for i in range(1, len(candidates))}
    evaluations = 0

    # Each challenger gets two paired observations on its own independent
    # world stream; only candidate-vs-baseline values share a world.
    for i in range(1, len(candidates)):
        rng = arm_rngs[i]
        for _ in range(2):
            world = _draw_world(rng, unseen, opponent_size)
            world_seed = rng.getrandbits(64)
            baseline = _value(view, candidates[0], world, world_seed, deadline)
            value = _value(view, candidates[i], world, world_seed, deadline)
            deltas[i].append(value - baseline)
            counts[i] += 1
            arm_world_counts[i] += 1
            evaluations += 2

    pooled_ss = 0.0
    pooled_df = 0
    for i in range(1, len(candidates)):
        mu = statistics.fmean(deltas[i])
        pooled_ss += sum((x - mu) ** 2 for x in deltas[i])
        pooled_df += len(deltas[i]) - 1
    observation_variance = max(1.0, pooled_ss / max(pooled_df, 1))

    # 44 initialization calls leave exactly 52 calls: 26 paired queries.
    for _ in range(26):
        means = [0.0] + [statistics.fmean(deltas[i]) for i in range(1, len(candidates))]
        scores = []
        for i in range(1, len(candidates)):
            threshold = max(0.0, *(means[j] for j in range(1, len(candidates)) if j != i))
            n = counts[i]
            next_mean_sd = math.sqrt(observation_variance / (n * (n + 1)))
            terminal = threshold + _normal_ei(means[i], threshold, next_mean_sd)
            scores.append((terminal, -i, i))
        _, _, selected = max(scores)
        rng = arm_rngs[selected]
        world = _draw_world(rng, unseen, opponent_size)
        world_seed = rng.getrandbits(64)
        baseline = _value(view, candidates[0], world, world_seed, deadline)
        value = _value(view, candidates[selected], world, world_seed, deadline)
        deltas[selected].append(value - baseline)
        counts[selected] += 1
        allocations[selected] += 1
        arm_world_counts[selected] += 1
        evaluations += 2

    means = [0.0] + [statistics.fmean(deltas[i]) for i in range(1, len(candidates))]
    choice = max(range(len(candidates)), key=lambda i: (means[i], -i))
    if evaluations != DISCOVERY_BUDGET or sum(allocations) != 26:
        raise AssertionError("independent-start KG violated its frozen evaluation schedule")
    return {
        "choice": choice, "means": means, "counts": counts,
        "adaptive_pair_queries": allocations, "evaluations": evaluations,
        "initial_paired_queries": 22, "adaptive_paired_queries": 26,
        "distinct_paired_worlds": sum(arm_world_counts.values()),
        "pooled_observation_variance": observation_variance,
        "prior_model": "flat normal mean; pooled common variance; independent challenger world streams",
        "arm_world_stream_hashes": {
            str(i): hashlib.sha256(str(_seed(f"independent-start-arm-{i}", root)).encode("ascii")).hexdigest()
            for i in range(1, len(candidates))
        },
    }


def _analyze_root(root: dict) -> dict:
    started = time.perf_counter()
    deadline = started + ROOT_CAP_SECONDS
    candidates = root["candidates"]
    methods = {}
    streams = {}
    configs = (
        ("independent_uniform", "uniform", False),
        ("paired_uniform", "uniform", True),
        ("paired_sequential", "sequential", True),
    )
    for name, kind, paired in configs:
        seed = _seed("discovery:" + name, root)
        streams[name] = hashlib.sha256(str(seed).encode("ascii")).hexdigest()
        if kind == "uniform":
            method = _uniform(candidates, root["view"], root["unseen"],
                              root["opponent_size"], seed, paired, deadline)
        else:
            method = _sequential(candidates, root["view"], root["unseen"],
                                 root["opponent_size"], seed, paired, deadline)
        if method["evaluations"] != DISCOVERY_BUDGET:
            raise ValueError(f"{name} failed its 96-evaluation budget")
        methods[name] = method

    common_seed = _seed("discovery:kg_common_start", root)
    independent_seed = _seed("discovery:kg_independent_start", root)
    holdout_seed = _seed("holdout", root)
    streams["kg_common_start"] = hashlib.sha256(str(common_seed).encode("ascii")).hexdigest()
    streams["kg_independent_start"] = hashlib.sha256(str(independent_seed).encode("ascii")).hexdigest()
    holdout_hash = hashlib.sha256(str(holdout_seed).encode("ascii")).hexdigest()
    if len(set(streams.values())) != len(METHODS) or holdout_hash in streams.values():
        raise ValueError("M-414 discovery and holdout streams collided")
    methods["kg_common_start"] = paired_kg_common_start(root, common_seed, deadline)
    methods["kg_independent_start"] = paired_kg_independent_start(root, independent_seed, deadline)

    rng = random.Random(holdout_seed)
    holdout_values = [[] for _ in candidates]
    holdout_world_vectors = []
    for world_index in range(HOLDOUT_WORLDS):
        world = _draw_world(rng, root["unseen"], root["opponent_size"])
        world_seed = (holdout_seed + world_index) & U64_MASK
        vector = [_value(root["view"], move, world, world_seed, deadline)
                  for move in candidates]
        holdout_world_vectors.append(vector)
        for i, value in enumerate(vector):
            holdout_values[i].append(value)
    holdout_means = [statistics.fmean(values) for values in holdout_values]
    oracle = max(range(len(candidates)), key=lambda i: (holdout_means[i], -i))
    for method in methods.values():
        method["holdout_regret"] = holdout_means[oracle] - holdout_means[method["choice"]]
        method["holdout_oracle_match"] = method["choice"] == oracle

    elapsed = time.perf_counter() - started
    if elapsed > ROOT_CAP_SECONDS:
        raise TimeoutError("M-414 root exceeded its 240-second cap")
    return {
        "seed": root["seed"], "game_index": root["game_index"],
        "turn_index": root["turn_index"], "phase": root["phase"],
        "bag_count": root["bag_count"], "candidate_count": len(candidates),
        "candidate_hash": root["candidate_hash"], "methods": methods,
        "holdout_worlds": HOLDOUT_WORLDS, "holdout_oracle_index": oracle,
        "holdout_candidate_means": holdout_means,
        "holdout_world_candidate_values": holdout_world_vectors,
        "discovery_stream_hashes": streams, "holdout_stream_hash": holdout_hash,
        "elapsed_seconds": elapsed,
    }


def _cluster_bootstrap(game_deltas: dict[int, list[float]]) -> list[float]:
    games = sorted(game_deltas)
    rng = random.Random(4140001)
    samples = []
    for _ in range(10_000):
        selected = rng.choices(games, k=len(games))
        values = [delta for game in selected for delta in game_deltas[game]]
        samples.append(statistics.fmean(values))
    samples.sort()
    return [samples[249], samples[9749]]


def run(trace: Path, audit: Path, output: Path) -> dict:
    if output.exists():
        raise FileExistsError(f"refusing to overwrite {output}")
    progress = output.with_suffix(output.suffix + ".progress.jsonl")
    if progress.exists():
        raise FileExistsError(f"refusing to overwrite {progress}")
    roots = select_roots(trace, audit, get_cached_lexicon(str(default_lexicon_path())))
    started = time.perf_counter()
    root_results = []
    with progress.open("x", encoding="utf-8") as stream:
        stream.write(json.dumps({
            "kind": "manifest", "experiment_id": EXPERIMENT_ID,
            "trace_sha256": sha256(trace), "audit_sha256": sha256(audit),
            "roots": [{k: root[k] for k in ("seed", "game_index", "turn_index",
                                               "phase", "bag_count", "candidate_hash")}
                      for root in roots],
            "methods": METHODS, "evaluations_per_method": DISCOVERY_BUDGET,
            "holdout_worlds_per_root": HOLDOUT_WORLDS,
        }) + "\n")
        stream.flush()
        for index, root in enumerate(roots):
            if time.perf_counter() - started > WHOLE_CAP_SECONDS:
                raise TimeoutError("M-414 exceeded its 1,800-second offline cap")
            result = _analyze_root(root)
            root_results.append(result)
            stream.write(json.dumps({"kind": "root", "root_index": index, **result}) + "\n")
            stream.flush()

    by_game: dict[int, list[float]] = defaultdict(list)
    for root in root_results:
        by_game[root["seed"]].append(
            root["methods"]["kg_independent_start"]["holdout_regret"]
            - root["methods"]["kg_common_start"]["holdout_regret"]
        )
    if len(by_game) != GAME_COUNT or any(len(values) != 3 for values in by_game.values()):
        raise ValueError("M-414 requires three roots for each of ten audited games")

    phase_summary = {}
    for phase, _, _ in PHASES:
        subset = [root for root in root_results if root["phase"] == phase]
        phase_summary[phase] = {
            method: {
                "mean_regret": statistics.fmean(root["methods"][method]["holdout_regret"]
                                                  for root in subset),
                "oracle_matches": sum(root["methods"][method]["holdout_oracle_match"]
                                       for root in subset),
            }
            for method in METHODS
        }

    contrast = [root["methods"]["kg_independent_start"]["holdout_regret"]
                - root["methods"]["kg_common_start"]["holdout_regret"]
                for root in root_results]
    ci = _cluster_bootstrap(by_game)
    result = {
        "experiment_id": EXPERIMENT_ID, "status": "complete",
        "trace_sha256": sha256(trace), "audit_sha256": sha256(audit),
        "seed_block": [BASE_SEED, BASE_SEED + GAME_COUNT - 1],
        "roots": root_results, "phase_summary": phase_summary,
        "independent_start_minus_common_start_root_deltas": contrast,
        "independent_start_minus_common_start_mean": statistics.fmean(contrast),
        "independent_start_minus_common_start_game_cluster_bootstrap_95": ci,
        "mechanism_followup_gate_pass": statistics.fmean(contrast) <= -1.0 and ci[1] < 0,
        "all_methods_exact_96_evaluations": all(
            root["methods"][method]["evaluations"] == DISCOVERY_BUDGET
            for root in root_results for method in METHODS
        ),
        "all_holdout_vectors_retained": all(
            len(root["holdout_world_candidate_values"]) == HOLDOUT_WORLDS
            and all(len(vector) == root["candidate_count"]
                    for vector in root["holdout_world_candidate_values"])
            for root in root_results
        ),
        "sum_root_seconds": sum(root["elapsed_seconds"] for root in root_results),
        "interpretation_limit": "Fresh public-position move-identification only; no competitive strength or promotion inference.",
    }
    output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return result


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--trace", type=Path, required=True)
    parser.add_argument("--audit", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = run(args.trace, args.audit, args.output)
    print(json.dumps({key: value for key, value in result.items() if key != "roots"}, indent=2))


if __name__ == "__main__":
    main()
