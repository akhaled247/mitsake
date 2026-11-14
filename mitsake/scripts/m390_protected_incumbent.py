"""M-390 equal-budget protected-incumbent candidate scouting."""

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

from scripts import m388_candidate_support as base

base.HOLDOUT_WORLDS = 64


def _seed(label: str, row: dict) -> int:
    payload = f"M390:{label}:{row['seed']}:{row['game_index']}:{row['turn_index']}".encode("ascii")
    return int.from_bytes(hashlib.sha256(payload).digest()[:8], "little")


def _value(view, move, world, seed: int, deadline: float) -> float:
    if time.perf_counter() > deadline:
        raise TimeoutError("M-390 root exceeded the frozen 120-second cap")
    import scrabble_engine.native_bridge as bridge

    value = bridge.native_diagnostic_depth2_trial_value(
        view, move, world, seed=seed & ((1 << 64) - 1), transition="legacy",
    )
    if not (-float("inf") < value < float("inf")):
        raise ValueError("M-390 evaluator returned a nonfinite value")
    return float(value)


def _protected(view, candidates, unseen, opponent_size, seed, deadline):
    if len(candidates) != 48:
        raise ValueError("M-390 requires exactly 48 candidates")
    rng = random.Random(seed)
    core = candidates[:12]
    challengers = candidates[12:20]
    core_samples = [[] for _ in core]
    challenger_samples = [[] for _ in challengers]
    calls = 0

    for round_index in range(4):
        world = base._draw_world(rng, unseen, opponent_size)
        for index, move in enumerate(core):
            core_samples[index].append(_value(view, move, world, seed + round_index * 1009 + index, deadline))
            calls += 1
    incumbent = max(range(12), key=lambda i: (statistics.fmean(core_samples[i]), -i))

    for round_index in range(3):
        world = base._draw_world(rng, unseen, opponent_size)
        for index, move in enumerate(challengers):
            challenger_samples[index].append(
                _value(view, move, world, seed + 50_000 + round_index * 1009 + index, deadline)
            )
            calls += 1
    top_challengers = sorted(
        range(8), key=lambda i: (-statistics.fmean(challenger_samples[i]), i),
    )[:3]
    finalists = [incumbent] + [12 + i for i in top_challengers]
    final_samples = [[] for _ in finalists]
    for round_index in range(6):
        world = base._draw_world(rng, unseen, opponent_size)
        for finalist_index, candidate_index in enumerate(finalists):
            final_samples[finalist_index].append(
                _value(view, candidates[candidate_index], world,
                       seed + 100_000 + round_index * 1009 + candidate_index, deadline)
            )
            calls += 1
    if calls != 96:
        raise AssertionError(f"M-390 protected arm used {calls} calls")
    winner = max(range(4), key=lambda i: (statistics.fmean(final_samples[i]), -i))
    return {
        "choice": finalists[winner], "evaluations": calls,
        "counts_core": [len(x) for x in core_samples],
        "counts_challengers": [len(x) for x in challenger_samples],
        "finalists": finalists, "protected_incumbent": incumbent,
        "chosen_finalist_index": winner,
    }


def _analyze_root(row: dict, lexicon) -> dict:
    started = time.perf_counter()
    deadline = started + 120.0
    view, narrow, unseen, opponent_size = base._root_context(row, lexicon)
    wide = base.native_rank_search_candidates(view, candidates=48, candidate_pool="equity_score_union")[:48]
    python_plays = base.generate_plays(view.board, view.rack, lexicon)
    python_wide = base._rank_search_candidates(
        python_plays, view, candidates=48, candidate_pool="equity_score_union",
    )[:48]
    keys = [base._placements_key(m) for m in wide]
    if keys != [base._placements_key(m) for m in python_wide]:
        raise ValueError("M-390 Python/Rust wide-pool order mismatch")
    if len(wide) != 48 or len(set(keys)) != 48 or keys[:12] != [base._placements_key(m) for m in narrow]:
        raise ValueError("M-390 candidate uniqueness or nested-prefix check failed")
    legal = {base._placements_key(m) for m in python_plays}
    if any(k not in legal for k in keys):
        raise ValueError("M-390 candidate legality failure")

    base._value = _value
    baseline = base._sequential(
        narrow, view, unseen, opponent_size, _seed("discovery:narrow", row),
        base.ACTIVE_NARROW, base.ROUNDS_NARROW, deadline,
    )
    protected = _protected(
        view, wide, unseen, opponent_size, _seed("discovery:protected", row), deadline,
    )
    holdout_seed = _seed("holdout:wide48", row)
    rng = random.Random(holdout_seed)
    sums = [0.0] * 48
    for world_index in range(64):
        world = base._draw_world(rng, unseen, opponent_size)
        for i, move in enumerate(wide):
            sums[i] += _value(view, move, world, holdout_seed + world_index, deadline)
    means = [x / 64 for x in sums]
    oracle = max(range(48), key=lambda i: (means[i], -i))
    narrow_choice = baseline["choice"]
    protected_choice = protected["choice"]
    narrow_wide_index = keys.index(base._placements_key(narrow[narrow_choice]))
    elapsed = time.perf_counter() - started
    if elapsed > 120.0:
        raise TimeoutError("M-390 root exceeded the frozen 120-second cap")
    return {
        "seed": int(row["seed"]), "game_index": int(row["game_index"]),
        "turn_index": int(row["turn_index"]), "bag_count": int(row["bag_count_before"]),
        "narrow": {"choice_wide_index": narrow_wide_index, "evaluations": baseline["evaluations"]},
        "protected": {**protected, "elapsed_seconds": protected.get("elapsed_seconds")},
        "holdout_worlds": 64, "oracle_index": oracle,
        "narrow_holdout_regret": means[oracle] - means[narrow_wide_index],
        "protected_holdout_regret": means[oracle] - means[protected_choice],
        "protected_selected_challenger": protected_choice >= 12,
        "protected_displaced_core_incumbent": protected_choice != protected["protected_incumbent"],
        "elapsed_seconds": elapsed,
    }


def run(trace_path: Path, audit_path: Path, output_path: Path) -> dict:
    if output_path.exists():
        raise FileExistsError(f"refusing to overwrite M-390 output: {output_path}")
    roots = base._inputs(trace_path, audit_path)
    lexicon = base.get_cached_lexicon(str(base.default_lexicon_path()))
    progress = output_path.with_suffix(output_path.suffix + ".progress.jsonl")
    if progress.exists():
        raise FileExistsError(f"refusing to overwrite M-390 progress: {progress}")
    input_hashes = {"trace": base._sha256(trace_path), "audit": base._sha256(audit_path)}
    with progress.open("w", encoding="utf-8") as f:
        f.write(json.dumps({"kind": "manifest", "experiment_id": "M-390", "input_sha256": input_hashes}) + "\n")
    deadline = time.perf_counter() + 7200.0
    complete, incomplete = [], []
    for index, row in enumerate(roots, 1):
        if time.perf_counter() >= deadline:
            rec = {"kind": "not_started_cap", "root_index": index, "reason": "two-hour analysis cap"}
            incomplete.append(rec)
            with progress.open("a", encoding="utf-8") as f: f.write(json.dumps(rec) + "\n")
            continue
        started = {"kind": "started", "root_index": index, "seed": row["seed"], "game_index": row["game_index"]}
        with progress.open("a", encoding="utf-8") as f: f.write(json.dumps(started) + "\n")
        try:
            analysis = _analyze_root(row, lexicon)
        except TimeoutError as exc:
            rec = {**started, "kind": "timeout", "reason": str(exc)}
            incomplete.append(rec)
            with progress.open("a", encoding="utf-8") as f: f.write(json.dumps(rec) + "\n")
            print(f"root {index}/40 timed out", flush=True)
            continue
        except Exception as exc:
            rec = {**started, "kind": "error", "reason": f"{type(exc).__name__}: {exc}"}
            incomplete.append(rec)
            with progress.open("a", encoding="utf-8") as f: f.write(json.dumps(rec) + "\n")
            print(f"root {index}/40 error: {rec['reason']}", flush=True)
            continue
        complete.append(analysis)
        with progress.open("a", encoding="utf-8") as f:
            f.write(json.dumps({"kind": "complete", "root_index": index, "analysis": analysis}, separators=(",", ":")) + "\n")
        print(f"root {index}/40 complete", flush=True)

    errors = any(x.get("kind") == "error" for x in incomplete)
    if errors:
        status = "INVALID_INTEGRITY_OR_IMPLEMENTATION_ERROR"
    elif len(complete) < 30:
        status = "INCONCLUSIVE_INSUFFICIENT_ROOTS"
    else:
        status = "PROTECTED_INCUMBENT_GATE_FAILED"
    if len(complete) >= 30 and not errors:
        delta = [x["protected_holdout_regret"] - x["narrow_holdout_regret"] for x in complete]
        mean = statistics.fmean(delta)
        ci = base._bootstrap(delta, 3900001)
        passed = mean <= -1.0 and ci[1] < 0
        status = "PROTECTED_INCUMBENT_SIGNAL" if passed else "PROTECTED_INCUMBENT_GATE_FAILED"
    else:
        mean, ci, passed = None, None, False
    result = {
        "schema_version": 1, "experiment_id": "M-390", "status": status,
        "interpretation_limit": "64-world same-state mechanism diagnostic on reused M-386 public roots; no strength inference.",
        "selected_roots": len(roots), "complete_roots": len(complete), "incomplete_roots": incomplete,
        "error_free": not errors, "discovery_budget_per_arm": 96, "holdout_worlds": 64,
        "primary_mean_regret_delta": mean, "primary_bootstrap_95": ci,
        "primary_signal_gate": "mean <= -1 and bootstrap 95% upper endpoint < 0",
        "primary_signal_observed": passed, "bootstrap_seed": 3900001,
        "protected_challenger_selection_rate": statistics.fmean(x["protected_selected_challenger"] for x in complete) if complete else None,
        "mean_narrow_regret": statistics.fmean(x["narrow_holdout_regret"] for x in complete) if complete else None,
        "mean_protected_regret": statistics.fmean(x["protected_holdout_regret"] for x in complete) if complete else None,
        "mean_root_elapsed_seconds": statistics.fmean(x["elapsed_seconds"] for x in complete) if complete else None,
        "roots": complete, "input_sha256": input_hashes,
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
    print(json.dumps({k: v for k, v in result.items() if k != "roots"}, indent=2))


if __name__ == "__main__":
    main()
