"""M-415 equal-budget test of independent versus shared KG warm starts."""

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

EXPERIMENT_ID = "M-415"
ROOT_CAP_SECONDS = 240.0
BASE_SEED = 20267155
GAME_COUNT = 10
SEEDS = tuple(range(BASE_SEED, BASE_SEED + GAME_COUNT))
METHODS = (
    "independent_uniform",
    "paired_uniform",
    "paired_sequential",
    "kg_common_start",
    "top_two_probability",
)
WHOLE_CAP_SECONDS = 1800.0
U64_MASK = (1 << 64) - 1


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _seed(label: str, root: dict) -> int:
    payload = (f"M415:{label}:{root['seed']}:{root['game_index']}"
               f":{root['turn_index']}:{root['phase']}").encode("ascii")
    return int.from_bytes(hashlib.sha256(payload).digest()[:8], "little")


def select_roots(trace: Path, audit_path: Path, lexicon) -> list[dict]:
    audit = json.loads(audit_path.read_text(encoding="utf-8"))
    summary = audit.get("summary", {})
    if (audit.get("experiment_id") != "M-415-observation"
            or not audit.get("integrity_pass")
            or summary.get("scheduled_games") != GAME_COUNT
            or summary.get("completed_valid_games") != GAME_COUNT
            or summary.get("excluded_games") or summary.get("privacy_violations")):
        raise ValueError("M-415 M-310 observation audit failed its frozen cohort gate")

    grouped: dict[tuple[int, int], list[dict]] = defaultdict(list)
    with trace.open(encoding="utf-8") as stream:
        for line in stream:
            if not line.strip():
                continue
            row = json.loads(line)
            if row.get("experiment_id") != "M-415-observation":
                raise ValueError("M-415 trace experiment identity mismatch")
            grouped[(int(row["seed"]), int(row["game_index"]))].append(row)

    expected = {(seed, seed - BASE_SEED) for seed in SEEDS}
    if set(grouped) != expected:
        raise ValueError("M-415 trace seed/index coverage differs from frozen ten-game block")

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


def top_two_probability_sampling(root: dict, seed: int, posterior_seed: int, deadline: float) -> dict:
    candidates = root["candidates"]
    view, unseen = root["view"], root["unseen"]
    opponent_size = root["opponent_size"]
    world_rng = random.Random(seed)
    posterior_rng = random.Random(posterior_seed)
    deltas: list[list[float]] = [[] for _ in candidates]
    counts = [0] * len(candidates)
    allocations = [0] * len(candidates)
    evaluations = 0

    # Two shared worlds give every move the same paired initialization.
    for world_index in range(2):
        world = _draw_world(world_rng, unseen, opponent_size)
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

    query_log = []
    for query in range(36):
        means = [0.0] + [statistics.fmean(deltas[i]) for i in range(1, len(candidates))]
        posterior_sd = [0.0] + [math.sqrt(observation_variance / counts[i])
                                 for i in range(1, len(candidates))]
        best_counts = [0] * len(candidates)
        for _ in range(2048):
            draw = [0.0] + [means[i] + posterior_sd[i] * posterior_rng.gauss(0.0, 1.0)
                            for i in range(1, len(candidates))]
            winner = max(range(len(candidates)), key=lambda i: (draw[i], -i))
            best_counts[winner] += 1
        probabilities = [n / 2048.0 for n in best_counts]
        top_two = sorted(range(len(candidates)), key=lambda i: (probabilities[i], -i), reverse=True)[:2]
        if 0 in top_two:
            selected = next(i for i in top_two if i != 0)
        else:
            selected = top_two[0] if posterior_rng.random() < 0.5 else top_two[1]
        query_log.append({"query": query, "top_two": top_two,
                          "posterior_best_probabilities": probabilities,
                          "selected_arm": selected})
        world = _draw_world(world_rng, unseen, opponent_size)
        world_seed = (seed + 1009 + query) & U64_MASK
        baseline = _value(view, candidates[0], world, world_seed, deadline)
        value = _value(view, candidates[selected], world, world_seed, deadline)
        deltas[selected].append(value - baseline)
        counts[selected] += 1
        allocations[selected] += 1
        evaluations += 2

    if evaluations != DISCOVERY_BUDGET or sum(allocations) != 36:
        raise AssertionError("Top-Two Probability violated its frozen 96-evaluation schedule")
    means = [0.0] + [statistics.fmean(deltas[i]) for i in range(1, len(candidates))]
    choice = max(range(len(candidates)), key=lambda i: (means[i], -i))
    return {
        "choice": choice, "means": means, "counts": counts,
        "top_two_pair_queries": allocations, "evaluations": evaluations,
        "initial_shared_worlds": 2, "adaptive_paired_queries": 36,
        "distinct_paired_worlds": 38,
        "posterior_best_probabilities": query_log[-1]["posterior_best_probabilities"],
        "query_log": query_log,
        "pooled_observation_variance": observation_variance,
        "prior_model": "flat normal mean; pooled common variance; posterior best-probability Monte Carlo",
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
    ttp_seed = _seed("discovery:top_two_probability", root)
    ttp_posterior_seed = _seed("posterior:top_two_probability", root)
    holdout_seed = _seed("holdout", root)
    streams["kg_common_start"] = hashlib.sha256(str(common_seed).encode("ascii")).hexdigest()
    streams["top_two_probability"] = hashlib.sha256(str(ttp_seed).encode("ascii")).hexdigest()
    streams["top_two_posterior"] = hashlib.sha256(str(ttp_posterior_seed).encode("ascii")).hexdigest()
    holdout_hash = hashlib.sha256(str(holdout_seed).encode("ascii")).hexdigest()
    if len(set(streams.values())) != len(streams) or holdout_hash in streams.values():
        raise ValueError("M-415 discovery/posterior and holdout streams collided")
    methods["kg_common_start"] = paired_kg_common_start(root, common_seed, deadline)
    methods["top_two_probability"] = top_two_probability_sampling(root, ttp_seed, ttp_posterior_seed, deadline)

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
        raise TimeoutError("M-415 root exceeded its 240-second cap")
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
    rng = random.Random(4150001)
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
                raise TimeoutError("M-415 exceeded its 1,800-second offline cap")
            result = _analyze_root(root)
            root_results.append(result)
            stream.write(json.dumps({"kind": "root", "root_index": index, **result}) + "\n")
            stream.flush()

    by_game: dict[int, list[float]] = defaultdict(list)
    for root in root_results:
        by_game[root["seed"]].append(
            root["methods"]["top_two_probability"]["holdout_regret"]
            - root["methods"]["paired_sequential"]["holdout_regret"]
        )
    if len(by_game) != GAME_COUNT or any(len(values) != 3 for values in by_game.values()):
        raise ValueError("M-415 requires three roots for each of ten audited games")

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

    contrast = [root["methods"]["top_two_probability"]["holdout_regret"]
                - root["methods"]["paired_sequential"]["holdout_regret"]
                for root in root_results]
    ci = _cluster_bootstrap(by_game)
    result = {
        "experiment_id": EXPERIMENT_ID, "status": "complete",
        "trace_sha256": sha256(trace), "audit_sha256": sha256(audit),
        "seed_block": [BASE_SEED, BASE_SEED + GAME_COUNT - 1],
        "roots": root_results, "phase_summary": phase_summary,
        "top_two_minus_paired_sequential_root_deltas": contrast,
        "top_two_minus_paired_sequential_mean": statistics.fmean(contrast),
        "top_two_minus_paired_sequential_game_cluster_bootstrap_95": ci,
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
