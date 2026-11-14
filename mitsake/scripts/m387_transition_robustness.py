"""M-387 same-state evaluator-transition by allocator diagnostic."""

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

from scripts.m377_paired_sequential_move_identification import (  # noqa: E402
    _draw_world,
    _eligible_roots,
    _root_context,
)
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402
from scrabble_engine.native_bridge import native_diagnostic_depth2_trial_value  # noqa: E402

TRANSITIONS = ("legacy", "legal_state")
ARMS = {
    "independent_uniform": ("uniform", False),
    "paired_uniform": ("uniform", True),
    "independent_sequential": ("sequential", False),
    "paired_sequential": ("sequential", True),
}
ACTIVE_COUNTS = (12, 6, 3, 2)
STAGE_ROUNDS = (2, 4, 8, 12)
DISCOVERY_BUDGET = 96
HOLDOUT_WORLDS = 256
ROOT_CAP_SECONDS = 240.0
ANALYSIS_CAP_SECONDS = 3 * 60 * 60
MIN_COMPLETE_ROOTS = 30
U64_MASK = (1 << 64) - 1
M386_TRACE_SHA256 = "9e19b76bc058db0492570418110d33b795d4e131732f626ffaeb346e50ba2ea6"
M386_AUDIT_SHA256 = "b443fbc18e7cc006d8b00dc75c75da3c6c31195943d432bade5a3d7183ed3345"
assert sum(n * r for n, r in zip(ACTIVE_COUNTS, STAGE_ROUNDS)) == DISCOVERY_BUDGET


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _seed(label: str, row: dict) -> int:
    payload = f"M387:{label}:{row['seed']}:{row['game_index']}:{row['turn_index']}".encode("ascii")
    return int.from_bytes(hashlib.sha256(payload).digest()[:8], "little")


def _value(view, move, world, seed: int, deadline: float, transition: str) -> float:
    if time.perf_counter() > deadline:
        raise TimeoutError("M-387 root exceeded the frozen 240-second cap")
    value = native_diagnostic_depth2_trial_value(
        view, move, world, seed=seed & U64_MASK, transition=transition,
    )
    if not (-float("inf") < value < float("inf")):
        raise ValueError("fixed-world evaluator returned a nonfinite value")
    return float(value)


def _uniform(candidates, view, unseen, opponent_size, seed, paired, deadline, transition):
    rng = random.Random(seed)
    samples = [[] for _ in candidates]
    started = time.perf_counter()
    for round_index in range(8):
        shared = _draw_world(rng, unseen, opponent_size) if paired else None
        for candidate_index, move in enumerate(candidates):
            world = shared if paired else _draw_world(rng, unseen, opponent_size)
            world_seed = seed + round_index if paired else seed + round_index * 1009 + candidate_index
            samples[candidate_index].append(
                _value(view, move, world, world_seed, deadline, transition)
            )
    means = [statistics.fmean(values) for values in samples]
    choice = max(range(len(candidates)), key=lambda index: (means[index], -index))
    return {
        "choice": choice, "means": means, "counts": [len(x) for x in samples],
        "evaluations": sum(map(len, samples)), "elapsed_seconds": time.perf_counter() - started,
    }


def _sequential(candidates, view, unseen, opponent_size, seed, paired, deadline, transition):
    rng = random.Random(seed)
    samples = [[] for _ in candidates]
    active = list(range(len(candidates)))
    started = time.perf_counter()
    for stage_index, rounds in enumerate(STAGE_ROUNDS):
        if len(active) == 1:
            break
        if len(active) != ACTIVE_COUNTS[stage_index]:
            raise AssertionError("M-387 sequential schedule drift")
        for _ in range(rounds):
            shared = _draw_world(rng, unseen, opponent_size) if paired else None
            for candidate_index in active:
                world = shared if paired else _draw_world(rng, unseen, opponent_size)
                world_seed = seed + len(samples[candidate_index]) if paired else (
                    seed + candidate_index * 1009 + len(samples[candidate_index])
                )
                samples[candidate_index].append(
                    _value(view, candidates[candidate_index], world, world_seed, deadline, transition)
                )
        means = {index: statistics.fmean(samples[index]) for index in active}
        active = sorted(active, key=lambda index: (-means[index], index))[: (len(active) + 1) // 2]
    return {
        "choice": max(active, key=lambda index: (statistics.fmean(samples[index]), -index)),
        "means": [statistics.fmean(x) if x else None for x in samples],
        "counts": [len(x) for x in samples], "evaluations": sum(map(len, samples)),
        "elapsed_seconds": time.perf_counter() - started, "finalists": active,
    }


def _analyze_root(row: dict, lexicon) -> dict:
    started = time.perf_counter()
    deadline = started + ROOT_CAP_SECONDS
    view, candidates, unseen, opponent_size = _root_context(row, lexicon)
    if len(candidates) != 12:
        raise ValueError("M-387 requires exactly 12 legal candidates")
    methods_by_transition = {}
    holdout_by_transition = {}
    stream_ids = {}
    for transition in TRANSITIONS:
        methods = {}
        for label, (algorithm, paired) in ARMS.items():
            stream_label = f"discovery:{transition}:{label}"
            stream_seed = _seed(stream_label, row)
            stream_ids[stream_label] = hashlib.sha256(str(stream_seed).encode("ascii")).hexdigest()
            fn = _uniform if algorithm == "uniform" else _sequential
            method = fn(
                candidates, view, unseen, opponent_size, stream_seed, paired,
                deadline, transition,
            )
            if method["evaluations"] != DISCOVERY_BUDGET:
                raise ValueError(f"{transition}/{label} violated the 96-call schedule")
            methods[label] = method

        holdout_seed = _seed(f"holdout:{transition}", row)
        holdout_id = hashlib.sha256(str(holdout_seed).encode("ascii")).hexdigest()
        if holdout_id in set(stream_ids.values()):
            raise ValueError("M-387 discovery/holdout stream collision")
        rng = random.Random(holdout_seed)
        holdout = [[] for _ in candidates]
        for world_index in range(HOLDOUT_WORLDS):
            world = _draw_world(rng, unseen, opponent_size)
            for candidate_index, move in enumerate(candidates):
                holdout[candidate_index].append(_value(
                    view, move, world, holdout_seed + world_index, deadline, transition,
                ))
        means = [statistics.fmean(values) for values in holdout]
        oracle = max(range(len(candidates)), key=lambda index: (means[index], -index))
        for method in methods.values():
            choice = method["choice"]
            method["holdout_regret"] = means[oracle] - means[choice]
            method["holdout_oracle_match"] = choice == oracle
        methods_by_transition[transition] = methods
        holdout_by_transition[transition] = {"means": means, "oracle_index": oracle, "stream_id": holdout_id}

    elapsed = time.perf_counter() - started
    if elapsed > ROOT_CAP_SECONDS:
        raise TimeoutError("M-387 root exceeded the frozen 240-second cap")
    placements = [
        [[p.row, p.col, p.letter, bool(p.is_blank)] for p in sorted(move.placements, key=lambda p: (p.row, p.col))]
        for move in candidates
    ]
    return {
        "seed": int(row["seed"]), "game_index": int(row["game_index"]),
        "turn_index": int(row["turn_index"]), "bag_count": int(row["bag_count_before"]),
        "candidate_placements": placements, "methods": methods_by_transition,
        "holdout_worlds": HOLDOUT_WORLDS, "holdouts": holdout_by_transition,
        "discovery_stream_ids": stream_ids, "elapsed_seconds": elapsed,
    }


def _bootstrap(values: list[float], seed: int) -> list[float] | None:
    if not values:
        return None
    rng = random.Random(seed)
    draws = sorted(statistics.fmean(rng.choices(values, k=len(values))) for _ in range(10_000))
    return [draws[249], draws[9749]]


def _validate_inputs(trace_path: Path, audit_path: Path):
    if _sha256(trace_path) != M386_TRACE_SHA256 or _sha256(audit_path) != M386_AUDIT_SHA256:
        raise ValueError("M-386 trace/audit hash differs from preregistered source")
    audit = json.loads(audit_path.read_text(encoding="utf-8"))
    summary = audit.get("summary", {})
    if audit.get("experiment_id") != "M-386-observation" or not audit.get("integrity_pass"):
        raise ValueError("M-310 M-386 audit failed")
    if (summary.get("scheduled_games") != 40 or summary.get("completed_valid_games") != 40
            or summary.get("unseen_multiset_checks_passed") != 477
            or summary.get("excluded_games") or summary.get("privacy_violations")):
        raise ValueError("M-310 audit does not match the frozen M-386 cohort")
    rows = [json.loads(line) for line in trace_path.read_text(encoding="utf-8").splitlines() if line.strip()]
    if any(row.get("experiment_id") != "M-386-observation" for row in rows):
        raise ValueError("M-386 trace identity mismatch")
    expected = {(seed, seed - 20266819) for seed in range(20266819, 20266859)}
    if {(int(row["seed"]), int(row["game_index"])) for row in rows} != expected:
        raise ValueError("M-386 trace seed/index coverage mismatch")
    roots = _eligible_roots(rows)
    if len(roots) != 40 or {(int(x["seed"]), int(x["game_index"])) for x in roots} != expected:
        raise ValueError("M-386 root identity/filter mismatch")
    return roots, audit


def run(trace_path: Path, audit_path: Path, output_path: Path) -> dict:
    if output_path.exists():
        raise FileExistsError(f"refusing to overwrite M-387 output: {output_path}")
    roots, audit = _validate_inputs(trace_path, audit_path)
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    deadline = time.perf_counter() + ANALYSIS_CAP_SECONDS
    progress_path = output_path.with_suffix(output_path.suffix + ".progress.jsonl")
    hashes = {"trace": _sha256(trace_path), "audit": _sha256(audit_path)}
    if progress_path.exists():
        records = [json.loads(x) for x in progress_path.read_text(encoding="utf-8").splitlines() if x.strip()]
        if not records or records[0].get("kind") != "manifest" or records[0].get("input_sha256") != hashes:
            raise ValueError("M-387 progress journal provenance mismatch")
    else:
        records = [{"kind": "manifest", "experiment_id": "M-387", "input_sha256": hashes}]
        progress_path.parent.mkdir(parents=True, exist_ok=True)
        progress_path.write_text(json.dumps(records[0]) + "\n", encoding="utf-8")
    complete_by_index = {int(x["root_index"]): x["analysis"] for x in records if x.get("kind") == "complete"}
    incomplete_by_index = {int(x["root_index"]): x for x in records if x.get("kind") in ("timeout", "interrupted", "skipped_cap", "error")}
    started = {int(x["root_index"]) for x in records if x.get("kind") == "started"}
    done = set(complete_by_index) | set(incomplete_by_index)
    for index in sorted(started - done):
        row = roots[index - 1]
        rec = {"kind": "interrupted", "root_index": index, "seed": row["seed"], "game_index": row["game_index"], "turn_index": row["turn_index"], "reason": "process stopped after root start; no retry"}
        with progress_path.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps(rec) + "\n")
        incomplete_by_index[index] = rec
    complete = [complete_by_index[i] for i in sorted(complete_by_index)]
    incomplete = [incomplete_by_index[i] for i in sorted(incomplete_by_index)]
    for index, row in enumerate(roots, 1):
        if index in done or index in started:
            continue
        if time.perf_counter() >= deadline:
            for j, skipped in enumerate(roots[index - 1:], index):
                rec = {"kind": "skipped_cap", "root_index": j, "seed": skipped["seed"], "game_index": skipped["game_index"], "turn_index": skipped["turn_index"], "reason": "three-hour analysis cap"}
                with progress_path.open("a", encoding="utf-8") as stream:
                    stream.write(json.dumps(rec) + "\n")
                incomplete.append(rec)
            break
        rec = {"kind": "started", "root_index": index, "seed": row["seed"], "game_index": row["game_index"], "turn_index": row["turn_index"]}
        with progress_path.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps(rec) + "\n")
        try:
            analysis = _analyze_root(row, lexicon)
        except TimeoutError as exc:
            rec = {**rec, "kind": "timeout", "reason": str(exc)}
            with progress_path.open("a", encoding="utf-8") as stream:
                stream.write(json.dumps(rec) + "\n")
            incomplete.append(rec)
            print(f"root {index}/40 timed out", flush=True)
            continue
        except Exception as exc:
            rec = {**rec, "kind": "error", "reason": f"{type(exc).__name__}: {exc}"}
            with progress_path.open("a", encoding="utf-8") as stream:
                stream.write(json.dumps(rec) + "\n")
            raise
        complete.append(analysis)
        with progress_path.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps({"kind": "complete", "root_index": index, "analysis": analysis}) + "\n")
        print(f"root {index}/40 complete", flush=True)

    has_errors = any(x.get("kind") == "error" for x in incomplete)
    primary_deltas = [
        root["methods"]["legacy"]["paired_sequential"]["holdout_regret"]
        - root["methods"]["legacy"]["independent_uniform"]["holdout_regret"]
        for root in complete
    ]
    legal_deltas = [
        root["methods"]["legal_state"]["paired_sequential"]["holdout_regret"]
        - root["methods"]["legal_state"]["independent_uniform"]["holdout_regret"]
        for root in complete
    ]
    interactions = [a - b for a, b in zip(primary_deltas, legal_deltas)]
    if len(complete) >= MIN_COMPLETE_ROOTS:
        primary_mean = statistics.fmean(primary_deltas)
        primary_ci = _bootstrap(primary_deltas, 3870001)
        signal = not has_errors and primary_mean <= -2.0 and primary_ci[1] < 0.0
        primary_status = "LEGACY_REGRET_SIGNAL" if signal else "NO_FROZEN_SIGNAL"
    else:
        primary_mean = None
        primary_ci = None
        signal = False
        primary_status = "UNDERPOWERED_DESIGN"
    summaries = {}
    for transition in TRANSITIONS:
        summaries[transition] = {}
        for label in ARMS:
            rows_for_arm = [root["methods"][transition][label] for root in complete]
            regrets = [x["holdout_regret"] for x in rows_for_arm]
            summaries[transition][label] = {
                "mean_holdout_regret": statistics.fmean(regrets) if regrets else None,
                "median_holdout_regret": statistics.median(regrets) if regrets else None,
                "oracle_match_rate": statistics.fmean(float(x["holdout_oracle_match"]) for x in rows_for_arm) if regrets else None,
                "mean_evaluations": statistics.fmean(x["evaluations"] for x in rows_for_arm) if regrets else None,
                "mean_elapsed_seconds": statistics.fmean(x["elapsed_seconds"] for x in rows_for_arm) if regrets else None,
            }
    result = {
        "schema_version": 1, "experiment_id": "M-387", "status": "EVALUATION_INVALID" if has_errors else primary_status,
        "same_state_mechanism_diagnostic_only": True, "selected_roots": len(roots),
        "complete_roots": len(complete), "incomplete_roots": incomplete,
        "candidate_count": 12, "discovery_budget_per_method_transition": 96,
        "holdout_worlds_per_root_transition": HOLDOUT_WORLDS,
        "primary_transition": "legacy", "primary_mean_regret_delta": primary_mean,
        "primary_bootstrap_95": primary_ci, "primary_signal_gate": "mean <= -2 and upper 95% < 0",
        "primary_signal_observed": signal, "bootstrap_seed": 3870001,
        "legal_state_mean_regret_delta_descriptive": statistics.fmean(legal_deltas) if legal_deltas else None,
        "transition_interaction_legacy_minus_legal_state": statistics.fmean(interactions) if interactions else None,
        "transition_interaction_bootstrap_95_descriptive": _bootstrap(interactions, 3870002),
        "methods": summaries, "roots": complete, "input_sha256": hashes,
        "interpretation_limit": "Same-state mechanism diagnostic on reused M-386 public positions; not independent position confirmation or game-strength evidence.",
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trace", type=Path, required=True)
    parser.add_argument("--audit", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = run(args.trace, args.audit, args.output)
    print(json.dumps({key: value for key, value in result.items() if key != "roots"}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
