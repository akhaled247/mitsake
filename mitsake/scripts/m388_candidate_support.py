"""M-388 equal-budget candidate-support diagnostic."""

from __future__ import annotations

import argparse
import hashlib
import json
import random
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.m310_candidate_audit import _placements_key, _rank_search_candidates
from scripts.m377_paired_sequential_move_identification import _draw_world, _eligible_roots, _root_context
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_plays
from scrabble_engine.native_bridge import native_diagnostic_depth2_trial_value, native_rank_search_candidates

ACTIVE_NARROW = (12, 6, 3, 2)
ROUNDS_NARROW = (2, 4, 8, 12)
ACTIVE_WIDE = (48, 24, 12, 6, 3)
ROUNDS_WIDE = (1, 1, 1, 1, 2)
DISCOVERY_BUDGET = 96
HOLDOUT_WORLDS = 256
ROOT_CAP_SECONDS = 120.0
ANALYSIS_CAP_SECONDS = 7200.0
MIN_COMPLETE_ROOTS = 30
U64_MASK = (1 << 64) - 1
TRACE_SHA256 = "9e19b76bc058db0492570418110d33b795d4e131732f626ffaeb346e50ba2ea6"
AUDIT_SHA256 = "b443fbc18e7cc006d8b00dc75c75da3c6c31195943d432bade5a3d7183ed3345"
assert sum(n * r for n, r in zip(ACTIVE_NARROW, ROUNDS_NARROW)) == DISCOVERY_BUDGET
assert sum(n * r for n, r in zip(ACTIVE_WIDE, ROUNDS_WIDE)) == DISCOVERY_BUDGET


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _seed(label: str, row: dict) -> int:
    raw = f"M388:{label}:{row['seed']}:{row['game_index']}:{row['turn_index']}".encode("ascii")
    return int.from_bytes(hashlib.sha256(raw).digest()[:8], "little")


def _value(view, move, world, seed: int, deadline: float) -> float:
    if time.perf_counter() > deadline:
        raise TimeoutError("M-388 root exceeded the frozen 120-second cap")
    value = native_diagnostic_depth2_trial_value(
        view, move, world, seed=seed & U64_MASK, transition="legacy",
    )
    if not (-float("inf") < value < float("inf")):
        raise ValueError("M-388 evaluator returned a nonfinite value")
    return float(value)


def _sequential(candidates, view, unseen, opponent_size, seed, active_counts, rounds, deadline):
    if len(candidates) != active_counts[0]:
        raise ValueError("M-388 candidate pool size differs from frozen schedule")
    rng = random.Random(seed)
    samples = [[] for _ in candidates]
    active = list(range(len(candidates)))
    started = time.perf_counter()
    for stage, round_count in enumerate(rounds):
        if len(active) != active_counts[stage]:
            raise AssertionError("M-388 sequential schedule drift")
        for round_index in range(round_count):
            world = _draw_world(rng, unseen, opponent_size)
            for candidate_index in active:
                world_seed = seed + stage * 100_003 + round_index * 1009 + candidate_index
                samples[candidate_index].append(
                    _value(view, candidates[candidate_index], world, world_seed, deadline)
                )
        if stage < len(rounds) - 1:
            means = {i: statistics.fmean(samples[i]) for i in active}
            keep = (len(active) + 1) // 2
            active = sorted(active, key=lambda i: (-means[i], i))[:keep]
    chosen = max(active, key=lambda i: (statistics.fmean(samples[i]), -i))
    evaluations = sum(map(len, samples))
    if evaluations != DISCOVERY_BUDGET:
        raise ValueError(f"M-388 used {evaluations}, expected {DISCOVERY_BUDGET} discovery calls")
    return {
        "choice": chosen,
        "counts": [len(x) for x in samples],
        "evaluations": evaluations,
        "elapsed_seconds": time.perf_counter() - started,
        "finalists": active,
    }


def _analyze_root(row: dict, lexicon) -> dict:
    started = time.perf_counter()
    deadline = started + ROOT_CAP_SECONDS
    view, narrow, unseen, opponent_size = _root_context(row, lexicon)
    wide = native_rank_search_candidates(view, candidates=48, candidate_pool="equity_score_union")[:48]
    python_plays = generate_plays(view.board, view.rack, lexicon)
    python_wide = _rank_search_candidates(
        python_plays, view, candidates=48, candidate_pool="equity_score_union",
    )[:48]
    wide_keys = [_placements_key(m) for m in wide]
    if wide_keys != [_placements_key(m) for m in python_wide]:
        raise ValueError("M-388 wide-pool Python/Rust order parity failed")
    if len(wide) != 48 or len(set(wide_keys)) != 48 or len(narrow) != 12:
        raise ValueError("M-388 requires 48 distinct wide and 12 narrow candidates")
    if [_placements_key(m) for m in narrow] != wide_keys[:12]:
        raise ValueError("M-388 narrow pool is not the exact prefix of the wide pool")
    legal = {_placements_key(m) for m in python_plays}
    if any(key not in legal for key in wide_keys):
        raise ValueError("M-388 wide candidate legality check failed")

    narrow_method = _sequential(
        narrow, view, unseen, opponent_size, _seed("discovery:narrow", row),
        ACTIVE_NARROW, ROUNDS_NARROW, deadline,
    )
    wide_method = _sequential(
        wide, view, unseen, opponent_size, _seed("discovery:wide", row),
        ACTIVE_WIDE, ROUNDS_WIDE, deadline,
    )
    holdout_rng = random.Random(_seed("holdout:wide48", row))
    holdout_seed = _seed("holdout:wide48", row)
    holdout_sums = [0.0] * len(wide)
    for world_index in range(HOLDOUT_WORLDS):
        world = _draw_world(holdout_rng, unseen, opponent_size)
        for candidate_index, move in enumerate(wide):
            holdout_sums[candidate_index] += _value(
                view, move, world, holdout_seed + world_index, deadline,
            )
    holdout_means = [x / HOLDOUT_WORLDS for x in holdout_sums]
    oracle = max(range(48), key=lambda i: (holdout_means[i], -i))
    narrow_choice = narrow_method["choice"]
    wide_choice = wide_method["choice"]
    narrow_wide_index = wide_keys.index(_placements_key(narrow[narrow_choice]))
    elapsed = time.perf_counter() - started
    if elapsed > ROOT_CAP_SECONDS:
        raise TimeoutError("M-388 root exceeded the frozen 120-second cap")
    return {
        "seed": int(row["seed"]), "game_index": int(row["game_index"]),
        "turn_index": int(row["turn_index"]), "bag_count": int(row["bag_count_before"]),
        "wide_candidates": wide_keys,
        "narrow": {**narrow_method, "chosen_wide_index": narrow_wide_index},
        "wide": wide_method,
        "holdout_worlds": HOLDOUT_WORLDS,
        "holdout_oracle_index": oracle,
        "holdout_oracle_mean": holdout_means[oracle],
        "narrow_holdout_regret": holdout_means[oracle] - holdout_means[narrow_wide_index],
        "wide_holdout_regret": holdout_means[oracle] - holdout_means[wide_choice],
        "wide_oracle_outside_narrow12": oracle not in {
            wide_keys.index(_placements_key(m)) for m in narrow
        },
        "elapsed_seconds": elapsed,
    }


def _bootstrap(values: list[float], seed: int) -> list[float]:
    rng = random.Random(seed)
    draws = sorted(statistics.fmean(rng.choices(values, k=len(values))) for _ in range(10_000))
    return [draws[249], draws[9749]]


def _inputs(trace_path: Path, audit_path: Path):
    if _sha256(trace_path) != TRACE_SHA256 or _sha256(audit_path) != AUDIT_SHA256:
        raise ValueError("M-388 source trace/audit hash differs from registration")
    audit = json.loads(audit_path.read_text(encoding="utf-8"))
    summary = audit.get("summary", {})
    if audit.get("experiment_id") != "M-386-observation" or not audit.get("integrity_pass"):
        raise ValueError("M-310 M-386 integrity audit failed")
    if (summary.get("scheduled_games") != 40 or summary.get("completed_valid_games") != 40
            or summary.get("unseen_multiset_checks_passed") != 477
            or summary.get("excluded_games") or summary.get("privacy_violations")):
        raise ValueError("M-310 audit does not match frozen cohort")
    rows = [json.loads(x) for x in trace_path.read_text(encoding="utf-8").splitlines() if x.strip()]
    expected = {(seed, seed - 20266819) for seed in range(20266819, 20266859)}
    if ({(int(x["seed"]), int(x["game_index"])) for x in rows} != expected
            or any(x.get("experiment_id") != "M-386-observation" for x in rows)):
        raise ValueError("M-386 trace identity/seed coverage mismatch")
    roots = _eligible_roots(rows)
    if len(roots) != 40:
        raise ValueError("M-388 requires exact frozen M-386 root selection")
    return roots


def run(trace_path: Path, audit_path: Path, output_path: Path) -> dict:
    if output_path.exists():
        raise FileExistsError(f"refusing to overwrite M-388 output: {output_path}")
    roots = _inputs(trace_path, audit_path)
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    deadline = time.perf_counter() + ANALYSIS_CAP_SECONDS
    progress_path = output_path.with_suffix(output_path.suffix + ".progress.jsonl")
    if progress_path.exists():
        raise FileExistsError(f"refusing to overwrite M-388 progress journal: {progress_path}")
    hashes = {"trace": _sha256(trace_path), "audit": _sha256(audit_path)}
    records = [{"kind": "manifest", "experiment_id": "M-388", "input_sha256": hashes}]
    progress_path.parent.mkdir(parents=True, exist_ok=True)
    progress_path.write_text(json.dumps(records[0]) + "\n", encoding="utf-8")
    completed, incomplete = [], []
    for index, row in enumerate(roots, 1):
        if time.perf_counter() >= deadline:
            rec = {"kind": "skipped_cap", "root_index": index, "reason": "two-hour analysis cap"}
            incomplete.append(rec)
            with progress_path.open("a", encoding="utf-8") as f:
                f.write(json.dumps(rec) + "\n")
            continue
        start = {"kind": "started", "root_index": index, "seed": row["seed"], "game_index": row["game_index"]}
        with progress_path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(start) + "\n")
        try:
            analysis = _analyze_root(row, lexicon)
        except TimeoutError as exc:
            rec = {**start, "kind": "timeout", "reason": str(exc)}
            incomplete.append(rec)
            with progress_path.open("a", encoding="utf-8") as f:
                f.write(json.dumps(rec) + "\n")
            print(f"root {index}/40 timed out", flush=True)
            continue
        except Exception as exc:
            rec = {**start, "kind": "error", "reason": f"{type(exc).__name__}: {exc}"}
            incomplete.append(rec)
            with progress_path.open("a", encoding="utf-8") as f:
                f.write(json.dumps(rec) + "\n")
            print(f"root {index}/40 error: {rec['reason']}", flush=True)
            continue
        rec = {"kind": "complete", "root_index": index, "analysis": analysis}
        completed.append(analysis)
        with progress_path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(rec, separators=(",", ":")) + "\n")
        print(f"root {index}/40 complete", flush=True)

    has_errors = any(x.get("kind") == "error" for x in incomplete)
    if has_errors:
        status = "INVALID_INTEGRITY_OR_IMPLEMENTATION_ERROR"
    elif len(completed) < MIN_COMPLETE_ROOTS:
        status = "INCONCLUSIVE_INSUFFICIENT_ROOTS"
    else:
        deltas = [x["wide_holdout_regret"] - x["narrow_holdout_regret"] for x in completed]
        mean = statistics.fmean(deltas)
        ci = _bootstrap(deltas, 3880001)
        passed = mean <= -1.0 and ci[1] < 0
        status = "CANDIDATE_SUPPORT_SIGNAL" if passed else "CANDIDATE_SUPPORT_GATE_FAILED"
    if len(completed) >= MIN_COMPLETE_ROOTS:
        deltas = [x["wide_holdout_regret"] - x["narrow_holdout_regret"] for x in completed]
        mean = statistics.fmean(deltas)
        ci = _bootstrap(deltas, 3880001)
    else:
        deltas, mean, ci, passed = [], None, None, False
    result = {
        "schema_version": 1, "experiment_id": "M-388", "status": status,
        "interpretation_limit": "Same-state mechanism diagnostic on reused M-386 public positions; no strength inference.",
        "selected_roots": len(roots), "complete_roots": len(completed), "incomplete_roots": incomplete,
        "error_free": not has_errors,
        "wide_pool_size": 48, "narrow_pool_size": 12,
        "discovery_budget_per_arm": DISCOVERY_BUDGET, "holdout_worlds": HOLDOUT_WORLDS,
        "primary_mean_regret_delta": mean, "primary_bootstrap_95": ci,
        "primary_signal_gate": "mean <= -1 and bootstrap 95% upper endpoint < 0",
        "primary_signal_observed": passed, "bootstrap_seed": 3880001,
        "wide_oracle_outside_narrow12_rate": statistics.fmean(x["wide_oracle_outside_narrow12"] for x in completed) if completed else None,
        "mean_narrow_regret": statistics.fmean(x["narrow_holdout_regret"] for x in completed) if completed else None,
        "mean_wide_regret": statistics.fmean(x["wide_holdout_regret"] for x in completed) if completed else None,
        "mean_root_elapsed_seconds": statistics.fmean(x["elapsed_seconds"] for x in completed) if completed else None,
        "roots": completed, "input_sha256": hashes,
    }
    output_path.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return result


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--trace", type=Path, required=True)
    parser.add_argument("--audit", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = run(args.trace, args.audit, args.output)
    print(json.dumps({k: result[k] for k in result if k != "roots"}, indent=2))


if __name__ == "__main__":
    main()
