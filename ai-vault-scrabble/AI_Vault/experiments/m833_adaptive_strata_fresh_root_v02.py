"""One-shot fresh-root transfer diagnostic for M832 adaptive rack-strata allocation."""
from __future__ import annotations

import hashlib
import itertools
import json
import math
import random
import statistics
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
EXP = Path(__file__).resolve().parent
MITSAKE = REPO / "mitsake"
sys.path.insert(0, str(EXP))
import m828_real_position_crossfit as capture  # noqa: E402
import m831_blank_stratified_sampling as fixed_alloc  # noqa: E402
import m832_adaptive_contrast_strata as adaptive_alloc  # noqa: E402

PREREG = EXP / "M-833_adaptive_strata_fresh_root_preregistration.md"
AMENDMENT = EXP / "M-833_amendment01.md"
SLATE = EXP / "M-833_research_slate.md"
FREEZE = EXP / "M-833_source_freeze_v02.json"
POSITIONS = EXP / "M-833_positions.json"
PROGRESS = EXP / "M-833_progress_v02.jsonl"
RESULT = EXP / "M-833_results_v02.json"
TELEMETRY = EXP / "M-833_run_telemetry_v02.json"
STOP = EXP / "M-833_stop_v02.json"
MANIFEST = EXP / "M-833_manifest_v02.json"
SEEDS = range(8330101, 8330201)
ROOTS_PER_BAND = 2
REPLICATES = 3
WORLDS_PER_ARM = 64
REFERENCE_WORLDS = 256
CAP_TOTAL = 500.0
CAP_ROOT = 100.0
BOOTSTRAPS = 10_000


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical(value) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"),
                                  ensure_ascii=True, allow_nan=False).encode("ascii")).hexdigest()


def atomic(path: Path, value) -> None:
    temp = path.with_name(path.name + f".{__import__('os').getpid()}.tmp")
    temp.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n",
                    encoding="utf-8")
    temp.replace(path)


def verify_freeze() -> dict:
    frozen = json.loads(FREEZE.read_text(encoding="utf-8"))
    body = dict(frozen)
    digest = body.pop("freeze_sha256", None)
    if frozen.get("status") != "FROZEN_PRE_VALUE_EVALUATION" or digest != canonical(body):
        raise RuntimeError("M833 source freeze invalid")
    for item in frozen["files"]:
        path = REPO / item["path"]
        if not path.is_file() or path.stat().st_size != item["bytes"] or sha(path) != item["sha256"]:
            raise RuntimeError(f"frozen input changed: {item['path']}")
    prior = json.loads((EXP / "M-832_results.json").read_text(encoding="utf-8"))
    if not prior.get("registered_gate_pass"):
        raise RuntimeError("M832 registered transfer gate did not pass")
    return frozen


def collect(lexicon) -> dict:
    from scrabble_engine.game import Game, play_match

    quotas = {"low": 0, "medium": 0, "high": 0}
    roots, attempted = [], []
    for seed in SEEDS:
        capture_agent = capture.Capture(Game.new(lexicon, seed=seed), seed)
        game = capture_agent.game
        play_match(game, lambda _player: capture_agent, max_turns=120)
        if not game.over:
            raise RuntimeError(f"capture game {seed} did not terminate")
        game.assert_tile_invariant()
        row = capture_agent.row
        accepted = bool(row is not None and quotas[row["branch_band"]] < ROOTS_PER_BAND)
        if accepted:
            roots.append(row)
            quotas[row["branch_band"]] += 1
        attempted.append({"seed": seed, "terminal": True, "plies": len(game.history),
                          "eligible": row is not None, "accepted": accepted})
        if all(n == ROOTS_PER_BAND for n in quotas.values()):
            break
    return {"status": "CAPTURED" if all(n == ROOTS_PER_BAND for n in quotas.values()) else "CAPTURE_SHORTFALL",
            "seed_frame": [SEEDS.start, SEEDS.stop - 1], "games_attempted": attempted,
            "branch_quotas": quotas, "roots": roots}


def make_worlds(unseen, opp_size, root_seed):
    from scrabble_engine.tiles import Tile

    probs = fixed_alloc.exact_stratum_probabilities(unseen, opp_size)
    rng = random.Random(root_seed)
    queues = {rep: {h: [] for h in probs} for rep in range(REPLICATES)}
    worlds = []
    used_keys = set()

    def add(rack_tokens, label):
        world_seed = int.from_bytes(hashlib.sha256(
            f"M833-world:{root_seed}:{label}:{len(worlds)}".encode()).digest()[:8], "little")
        key = (tuple(sorted(rack_tokens)), world_seed)
        if key in used_keys:
            raise AssertionError("duplicate rack/evaluator key")
        used_keys.add(key)
        idx = len(worlds)
        worlds.append({"rack": [Tile("?", True) if t == "?" else Tile(t) for t in rack_tokens],
                       "evaluator_seed": world_seed, "blank_count": rack_tokens.count("?")})
        return idx

    for rep in range(REPLICATES):
        for h in sorted(probs):
            for sample_index in range(64):
                rack = fixed_alloc.sample_conditional(unseen, h, opp_size, rng)
                if rack.count("?") != h:
                    raise AssertionError("conditional world has wrong blank count")
                queues[rep][h].append(add(rack, f"dev:{rep}:{h}:{sample_index}"))
    reference_indices = []
    for i in range(REFERENCE_WORLDS):
        rack = rng.sample(unseen, opp_size)
        reference_indices.append(add(rack, f"reference:{i}"))
    if len(worlds) != REPLICATES * len(probs) * 64 + REFERENCE_WORLDS:
        raise AssertionError("world bank has wrong size")
    if any(len(queues[rep][h]) != 64 for rep in queues for h in probs):
        raise AssertionError("development world stratum quotas failed")
    if len({(tuple(sorted(t.token() for t in w["rack"])), w["evaluator_seed"]) for w in worlds}) != len(worlds):
        raise AssertionError("world bank contains duplicate rack/evaluator keys")
    return probs, queues, reference_indices, worlds


def vector_at(matrix, world_index):
    return [matrix[a][world_index] for a in range(len(matrix))]


def estimate_fixed(matrix, queues, probabilities, rep):
    counts = fixed_alloc.allocate_counts(probabilities, WORLDS_PER_ARM)
    records = {h: [vector_at(matrix, idx) for idx in queues[rep][h][:counts[h]]]
               for h in probabilities}
    return fixed_alloc.estimate_by_stratum(records, probabilities), counts


def estimate_adaptive(matrix, queues, probabilities, rep):
    records = {h: [] for h in probabilities}
    counts = {h: 0 for h in probabilities}
    sums = {h: [0.0] * len(adaptive_alloc.ACTION_MEANS) for h in probabilities}
    sumsquares = {h: [0.0] * len(adaptive_alloc.ACTION_MEANS) for h in probabilities}
    cursor = {h: 0 for h in probabilities}

    def reveal(h):
        idx = queues[rep][h][cursor[h]]
        cursor[h] += 1
        row = vector_at(matrix, idx)
        records[h].append(row)
        centered = adaptive_alloc.centered_vector(row)
        counts[h] += 1
        for a, value in enumerate(centered):
            sums[h][a] += value
            sumsquares[h][a] += value * value

    for h in sorted(probabilities):
        reveal(h)
        reveal(h)
    while sum(counts.values()) < WORLDS_PER_ARM:
        h = adaptive_alloc.adaptive_pick_sufficient(probabilities, counts, sums, sumsquares)
        reveal(h)
    estimate = adaptive_alloc.estimate_by_stratum(records, probabilities)
    if sum(counts.values()) != WORLDS_PER_ARM or any(n < 2 for n in counts.values()):
        raise AssertionError("adaptive world budget/minimum violated")
    return estimate, counts


def center(values):
    mean = statistics.fmean(values)
    return [x - mean for x in values]


def score_estimate(estimate, reference):
    err = statistics.fmean((a - b) ** 2 for a, b in zip(center(estimate), center(reference)))
    best = max(range(len(reference)), key=lambda i: (reference[i], -i))
    selected = max(range(len(estimate)), key=lambda i: (estimate[i], -i))
    return {"centered_contrast_mse": err, "selected_index": selected,
            "reference_best_index": best,
            "reference_regret": reference[best] - reference[selected],
            "selected_reference_best": selected == best}


def bootstrap_root_interval(values, seed):
    rng = random.Random(seed)
    n = len(values)
    draws = sorted(statistics.fmean(values[rng.randrange(n)] for _ in range(n))
                  for _ in range(BOOTSTRAPS))
    return [draws[int(0.025 * BOOTSTRAPS)], draws[min(BOOTSTRAPS - 1, int(0.975 * BOOTSTRAPS))]]


def preflight():
    small = ["?", "?", "A", "E", "I", "B", "C", "D"]
    probs = fixed_alloc.exact_stratum_probabilities(small, 3)
    combos = list(itertools.combinations(range(len(small)), 3))
    observed = {h: 0 for h in probs}
    for combo in combos:
        observed[sum(small[i] == "?" for i in combo)] += 1
    exact = {h: n / len(combos) for h, n in observed.items() if n}
    if set(exact) != set(probs) or any(abs(exact[h] - probs[h]) > 1e-12 for h in probs):
        raise AssertionError("small-bag exact blank probabilities differ from enumeration")
    test_probs = {0: 0.86, 1: 0.135, 2: 0.005}
    queues = {rep: {h: list(range(64)) for h in test_probs} for rep in range(REPLICATES)}
    matrix = [[math.sin(a * 0.7 + i * 0.23) + (i % 3) * 0.4
               for i in range(REPLICATES * 3 * 64)] for a in range(12)]
    one, counts1 = estimate_adaptive(matrix, queues, test_probs, 0)
    two, counts2 = estimate_adaptive(matrix, queues, test_probs, 0)
    if one != two or counts1 != counts2 or sum(counts1.values()) != WORLDS_PER_ARM:
        raise AssertionError("adaptive estimator deterministic replay or budget failed")
    fixed_counts = fixed_alloc.allocate_counts(test_probs, WORLDS_PER_ARM)
    if fixed_counts != {0: 54, 1: 9, 2: 1}:
        raise AssertionError("fixed control allocation does not match M831")
    return {"status": "PASS", "small_bag_brute_force": True,
            "adaptive_replay": True, "adaptive_budget": sum(counts1.values()),
            "fixed_counts": {str(h): n for h, n in fixed_counts.items()}}


def run():
    started = time.monotonic()
    outputs = (PROGRESS, RESULT, TELEMETRY, STOP, MANIFEST)
    if any(path.exists() for path in outputs):
        raise FileExistsError("M833 artifact exists; refusing rerun/overwrite")
    verify_freeze()
    pre = preflight()
    capture.check_exact_moments()
    from scrabble_engine.lexicon import get_cached_lexicon
    from scrabble_engine.m692_public_data import serialize_view
    from scrabble_engine.native_bridge import native_diagnostic_depth2_trial_values

    lexpath = MITSAKE / "lexicons" / "nwl23.txt"
    lexicon = get_cached_lexicon(str(lexpath))
    if not POSITIONS.is_file():
        raise FileNotFoundError("M833 frozen captured positions are required")
    cohort = json.loads(POSITIONS.read_text(encoding="utf-8"))
    if cohort.get("status") != "CAPTURED" or len(cohort.get("roots", [])) != 6:
        raise RuntimeError("M833 preserved cohort is incomplete or invalid")
    if cohort["status"] != "CAPTURED":
        result = {"experiment": "M833", "status": "CAPTURE_SHORTFALL",
                  "branch_quotas": cohort["branch_quotas"], "games_attempted": len(cohort["games_attempted"]),
                  "elapsed_seconds": time.monotonic() - started,
                  "preflight": pre,
                  "interpretation": "capture feasibility only; no value outcomes or strength inference"}
        atomic(RESULT, result)
        atomic(TELEMETRY, {"experiment": "M833", "elapsed_seconds": time.monotonic() - started,
                           "hard_cap_seconds": CAP_TOTAL, "status": "CAPTURE_SHORTFALL"})
        files = [PREREG, AMENDMENT, SLATE, FREEZE, POSITIONS, RESULT, TELEMETRY, Path(__file__).resolve()]
        atomic(MANIFEST, {"experiment": "M833", "files": [
            {"path": str(p.relative_to(REPO)), "bytes": p.stat().st_size, "sha256": sha(p)}
            for p in files], "generated_after_run": True})
        return result

    root_rows = []
    with PROGRESS.open("x", encoding="utf-8", newline="\n") as progress:
        for root_index, position in enumerate(cohort["roots"]):
            root_started = time.monotonic()
            if time.monotonic() - started >= CAP_TOTAL:
                raise TimeoutError("M833 total cap reached before root")
            view, candidates, unseen, opp_size = capture.root_context(position, lexicon)
            from m377_paired_sequential_move_identification import _placements_key
            probs, queues, reference_indices, worlds = make_worlds(
                unseen, opp_size, int.from_bytes(hashlib.sha256(
                    f"M833:{position['seed']}:{position['turn_index']}:{position['player']}".encode()
                ).digest()[:8], "little"))
            if abs(sum(probs.values()) - 1.0) > 1e-12 or not probs or any(p <= 0 for p in probs.values()):
                raise RuntimeError("invalid root-specific active blank strata or probabilities")
            if len(candidates) != 12 or len({_placements_key(m) for m in candidates}) != 12:
                raise RuntimeError("candidate support is not 12 unique actions")
            before = serialize_view(view)
            matrix = native_diagnostic_depth2_trial_values(view, candidates, worlds,
                                                            transition="legal_state")
            if serialize_view(view) != before:
                raise RuntimeError("public root mutated during diagnostic evaluation")
            if len(matrix) != 12 or any(len(row) != len(worlds) for row in matrix):
                raise RuntimeError("native batch returned wrong action/world shape")
            if any(not math.isfinite(value) for row in matrix for value in row):
                raise RuntimeError("native batch returned non-finite value")
            reference = [statistics.fmean(matrix[a][idx] for idx in reference_indices)
                         for a in range(12)]
            reps = []
            for rep in range(REPLICATES):
                fixed_est, fixed_counts = estimate_fixed(matrix, queues, probs, rep)
                adaptive_est, adaptive_counts = estimate_adaptive(matrix, queues, probs, rep)
                reps.append({"replicate": rep,
                             "fixed": score_estimate(fixed_est, reference),
                             "adaptive": score_estimate(adaptive_est, reference),
                             "fixed_counts": {str(h): n for h, n in fixed_counts.items()},
                             "adaptive_counts": {str(h): n for h, n in adaptive_counts.items()}})
            fixed_mse = statistics.fmean(row["fixed"]["centered_contrast_mse"] for row in reps)
            adapt_mse = statistics.fmean(row["adaptive"]["centered_contrast_mse"] for row in reps)
            fixed_regret = statistics.fmean(row["fixed"]["reference_regret"] for row in reps)
            adapt_regret = statistics.fmean(row["adaptive"]["reference_regret"] for row in reps)
            elapsed = time.monotonic() - root_started
            root_result = {"root_index": root_index, "seed": position["seed"],
                           "turn_index": position["turn_index"], "player": position["player"],
                           "branch_band": position["branch_band"],
                           "legal_move_count": position["legal_move_count"],
                           "bag_count": position["bag_count_before"], "candidate_count": len(candidates),
                           "worlds_evaluated": len(worlds), "estimator_worlds_per_arm_replicate": WORLDS_PER_ARM,
                           "reference_worlds": REFERENCE_WORLDS,
                           "blank_probabilities": {str(h): p for h, p in probs.items()},
                           "fixed_mean_centered_contrast_mse": fixed_mse,
                           "adaptive_mean_centered_contrast_mse": adapt_mse,
                           "mse_reduction_fraction": (fixed_mse - adapt_mse) / fixed_mse if fixed_mse else 0.0,
                           "fixed_mean_reference_regret": fixed_regret,
                           "adaptive_mean_reference_regret": adapt_regret,
                           "adaptive_minus_fixed_regret": adapt_regret - fixed_regret,
                           "replicates": reps, "elapsed_seconds": elapsed}
            if elapsed > CAP_ROOT:
                raise TimeoutError(f"M833 root {root_index} exceeded {CAP_ROOT}s cap")
            root_rows.append(root_result)
            progress.write(json.dumps({k: v for k, v in root_result.items() if k != "replicates"},
                                       sort_keys=True, allow_nan=False) + "\n")
            progress.flush()
            if time.monotonic() - started >= CAP_TOTAL:
                raise TimeoutError("M833 total cap reached after complete root")

    mse_diffs = [r["fixed_mean_centered_contrast_mse"] - r["adaptive_mean_centered_contrast_mse"]
                 for r in root_rows]
    fixed_total = sum(r["fixed_mean_centered_contrast_mse"] for r in root_rows)
    adaptive_total = sum(r["adaptive_mean_centered_contrast_mse"] for r in root_rows)
    worse_regret = sum(r["adaptive_minus_fixed_regret"] > 0 for r in root_rows)
    improved_roots = sum(d > 0 for d in mse_diffs)
    reduction = (fixed_total - adaptive_total) / fixed_total if fixed_total else 0.0
    result = {"experiment": "M833", "status": "COMPLETE_FRESH_ROOT_TRANSFER_DIAGNOSTIC",
              "primary_family": "compute allocation, sampling, and metareasoning",
              "root_count": len(root_rows), "replicates_per_root": REPLICATES,
              "estimator_world_budget": WORLDS_PER_ARM, "reference_worlds_per_root": REFERENCE_WORLDS,
              "fixed_total_centered_contrast_mse": fixed_total,
              "adaptive_total_centered_contrast_mse": adaptive_total,
              "aggregate_mse_reduction_fraction": reduction,
              "roots_with_lower_adaptive_mse": improved_roots,
              "roots_with_worse_adaptive_reference_regret": worse_regret,
              "adaptive_minus_fixed_root_mse_gain_bootstrap_95": bootstrap_root_interval(mse_diffs, 83302),
              "registered_gate_pass": (reduction >= 0.10 and improved_roots >= 4 and worse_regret <= 2),
              "amendment": "M-833_amendment01.md; active blank strata and fixed counts are root-specific",
              "reference_limit": "256 independent uniform rack worlds per root; noisy Monte Carlo reference, not exact",
              "preflight": pre,
              "strength_inference": "none; local estimator mechanism diagnostic only",
              "elapsed_seconds": time.monotonic() - started, "roots": root_rows}
    atomic(RESULT, result)
    atomic(TELEMETRY, {"experiment": "M833", "elapsed_seconds": time.monotonic() - started,
                       "hard_cap_seconds": CAP_TOTAL, "per_root_cap_seconds": CAP_ROOT,
                       "worlds_evaluated_per_root": [r["worlds_evaluated"] for r in root_rows]})
    files = [PREREG, AMENDMENT, SLATE, FREEZE, POSITIONS, PROGRESS, RESULT, TELEMETRY, Path(__file__).resolve()]
    atomic(MANIFEST, {"experiment": "M833", "files": [
        {"path": str(p.relative_to(REPO)), "bytes": p.stat().st_size, "sha256": sha(p)}
        for p in files], "generated_after_run": True})
    return result


if __name__ == "__main__":
    try:
        print(json.dumps(run(), indent=2, sort_keys=True, allow_nan=False))
    except TimeoutError as exc:
        atomic(STOP, {"experiment": "M833", "status": "RESOURCE_STOP",
                      "message": str(exc), "hard_cap_seconds": CAP_TOTAL})
        raise
