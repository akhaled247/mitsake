"""M-386 equal-budget candidate selection and independent holdout diagnostic."""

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
REPO = ROOT.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.m377_paired_sequential_move_identification import (  # noqa: E402
    _draw_world,
    _eligible_roots,
    _root_context,
    _value,
)
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402

ACTIVE_COUNTS = (12, 6, 3, 2)
STAGE_ROUNDS = (2, 4, 8, 12)
DISCOVERY_BUDGET = 96
HOLDOUT_WORLDS = 256
ROOT_CAP_SECONDS = 240.0
ANALYSIS_CAP_SECONDS = 3 * 60 * 60
U64_MASK = (1 << 64) - 1
assert sum(n * r for n, r in zip(ACTIVE_COUNTS, STAGE_ROUNDS)) == DISCOVERY_BUDGET


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def _stream_seed(label: str, row: dict) -> int:
    payload = f"M386:{label}:{row['seed']}:{row['game_index']}:{row['turn_index']}".encode("ascii")
    return int.from_bytes(hashlib.sha256(payload).digest()[:8], "little")


def _uniform(candidates, view, unseen, opponent_size, seed: int, paired: bool, deadline: float):
    rng = random.Random(seed)
    samples = [[] for _ in candidates]
    started = time.perf_counter()
    for round_index in range(8):
        shared = _draw_world(rng, unseen, opponent_size) if paired else None
        for candidate_index, move in enumerate(candidates):
            world = shared if paired else _draw_world(rng, unseen, opponent_size)
            world_seed = (seed + round_index if paired else seed + round_index * 1009 + candidate_index) & U64_MASK
            samples[candidate_index].append(_value(view, move, world, world_seed, deadline))
    means = [statistics.fmean(values) for values in samples]
    choice = max(range(len(candidates)), key=lambda index: (means[index], -index))
    return {
        "choice": choice,
        "means": means,
        "counts": [len(values) for values in samples],
        "evaluations": sum(map(len, samples)),
        "elapsed_seconds": time.perf_counter() - started,
    }


def _sequential(candidates, view, unseen, opponent_size, seed: int, paired: bool, deadline: float):
    rng = random.Random(seed)
    samples = [[] for _ in candidates]
    active = list(range(len(candidates)))
    started = time.perf_counter()
    for stage_index, rounds in enumerate(STAGE_ROUNDS):
        if len(active) == 1:
            break
        if len(active) != ACTIVE_COUNTS[stage_index]:
            raise AssertionError("M-386 sequential schedule drift")
        for _ in range(rounds):
            shared = _draw_world(rng, unseen, opponent_size) if paired else None
            for candidate_index in active:
                world = shared if paired else _draw_world(rng, unseen, opponent_size)
                world_seed = (
                    seed + len(samples[candidate_index])
                    if paired
                    else seed + candidate_index * 1009 + len(samples[candidate_index])
                ) & U64_MASK
                samples[candidate_index].append(
                    _value(view, candidates[candidate_index], world, world_seed, deadline)
                )
        means = {index: statistics.fmean(samples[index]) for index in active}
        keep = (len(active) + 1) // 2
        active = sorted(active, key=lambda index: (-means[index], index))[:keep]
    return {
        "choice": max(active, key=lambda index: (statistics.fmean(samples[index]), -index)),
        "means": [statistics.fmean(values) if values else None for values in samples],
        "counts": [len(values) for values in samples],
        "evaluations": sum(map(len, samples)),
        "elapsed_seconds": time.perf_counter() - started,
        "finalists": active,
    }


def _analyze_root(row: dict, lexicon) -> dict:
    started = time.perf_counter()
    deadline = started + ROOT_CAP_SECONDS
    view, candidates, unseen, opponent_size = _root_context(row, lexicon)
    if len(candidates) != 12:
        raise ValueError("M-386 requires exactly 12 legal candidates")
    arms = {
        "independent_uniform": ("uniform", False),
        "paired_uniform": ("uniform", True),
        "independent_sequential": ("sequential", False),
        "paired_sequential": ("sequential", True),
    }
    methods = {}
    stream_ids = {}
    for label, (algorithm, paired) in arms.items():
        stream_seed = _stream_seed(f"discovery:{label}", row)
        stream_ids[label] = hashlib.sha256(str(stream_seed).encode("ascii")).hexdigest()
        if algorithm == "uniform":
            method = _uniform(candidates, view, unseen, opponent_size, stream_seed, paired, deadline)
        else:
            method = _sequential(candidates, view, unseen, opponent_size, stream_seed, paired, deadline)
        if method["evaluations"] != DISCOVERY_BUDGET or any(
            count < 0 for count in method["counts"]
        ):
            raise ValueError(f"{label} violated the fixed 96-evaluation schedule")
        methods[label] = method

    holdout_seed = _stream_seed("holdout", row)
    holdout_stream_id = hashlib.sha256(str(holdout_seed).encode("ascii")).hexdigest()
    if holdout_stream_id in set(stream_ids.values()):
        raise ValueError("M-386 holdout/discovery stream collision")
    holdout_rng = random.Random(holdout_seed)
    holdout = [[] for _ in candidates]
    for world_index in range(HOLDOUT_WORLDS):
        world = _draw_world(holdout_rng, unseen, opponent_size)
        for candidate_index, move in enumerate(candidates):
            holdout[candidate_index].append(
                _value(view, move, world, (holdout_seed + world_index) & U64_MASK, deadline)
            )
    holdout_means = [statistics.fmean(values) for values in holdout]
    oracle = max(range(len(candidates)), key=lambda index: (holdout_means[index], -index))
    for method in methods.values():
        choice = method["choice"]
        method["holdout_regret"] = holdout_means[oracle] - holdout_means[choice]
        method["holdout_oracle_match"] = choice == oracle
    elapsed = time.perf_counter() - started
    if elapsed > ROOT_CAP_SECONDS:
        raise TimeoutError("M-386 root exceeded the frozen 240-second cap")
    return {
        "seed": int(row["seed"]),
        "game_index": int(row["game_index"]),
        "turn_index": int(row["turn_index"]),
        "bag_count": int(row["bag_count_before"]),
        "candidate_placements": [
            [[placement.row, placement.col, placement.letter, bool(placement.is_blank)]
             for placement in sorted(move.placements, key=lambda p: (p.row, p.col))]
            for move in candidates
        ],
        "methods": methods,
        "holdout_worlds": HOLDOUT_WORLDS,
        "holdout_candidate_means": holdout_means,
        "holdout_oracle_index": oracle,
        "discovery_stream_ids": stream_ids,
        "holdout_stream_id": holdout_stream_id,
        "elapsed_seconds": elapsed,
    }


def _bootstrap_mean(values: list[float], seed: int) -> list[float] | None:
    if not values:
        return None
    rng = random.Random(seed)
    means = sorted(statistics.fmean(rng.choices(values, k=len(values))) for _ in range(10_000))
    return [means[249], means[9749]]


def _validate_cohort(audit: dict, rows: list[dict]) -> list[dict]:
    audit_summary = audit.get("summary", {})
    if audit.get("experiment_id") != "M-386-observation" or not audit.get("integrity_pass"):
        raise ValueError("M-310 M-386 observation audit failed")
    if (audit_summary.get("scheduled_games") != 40
            or audit_summary.get("completed_valid_games") != 40
            or audit_summary.get("excluded_games")
            or audit_summary.get("privacy_violations")
            or audit_summary.get("unseen_multiset_checks_passed", 0) < 1):
        raise ValueError("M-310 audit does not establish the frozen complete, private-safe cohort")
    if any(row.get("experiment_id") != "M-386-observation" for row in rows):
        raise ValueError("M-386 trace identity mismatch")
    trace_keys = {(int(row["seed"]), int(row["game_index"])) for row in rows}
    expected = {(seed, seed - 20266819) for seed in range(20266819, 20266859)}
    if trace_keys != expected:
        raise ValueError("M-386 trace seed/index coverage mismatch")
    roots = _eligible_roots(rows)
    if len(roots) != 40:
        raise ValueError(f"frozen M-386 filter expected 40 roots, found {len(roots)}")
    if {(int(row["seed"]), int(row["game_index"])) for row in roots} != expected:
        raise ValueError("M-386 root cohort is not exactly one fresh eligible root per game")
    return roots


def run(trace_path: Path, audit_path: Path, output_path: Path) -> dict:
    if output_path.exists():
        raise FileExistsError(f"refusing to overwrite M-386 output: {output_path}")
    audit = json.loads(audit_path.read_text(encoding="utf-8"))
    rows = [
        json.loads(line)
        for line in trace_path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    roots = _validate_cohort(audit, rows)
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    analysis_deadline = time.perf_counter() + ANALYSIS_CAP_SECONDS
    progress_path = output_path.with_suffix(output_path.suffix + ".progress.jsonl")
    trace_hash, audit_hash = _sha256(trace_path), _sha256(audit_path)
    if progress_path.exists():
        progress = [
            json.loads(line)
            for line in progress_path.read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]
        if not progress or progress[0].get("kind") != "manifest" or (
            progress[0].get("trace_sha256") != trace_hash
            or progress[0].get("audit_sha256") != audit_hash
        ):
            raise ValueError("existing M-386 progress journal has mismatched provenance")
    else:
        progress = [{
            "kind": "manifest", "trace_sha256": trace_hash, "audit_sha256": audit_hash,
            "experiment_id": "M-386",
        }]
        progress_path.parent.mkdir(parents=True, exist_ok=True)
        progress_path.write_text(json.dumps(progress[0]) + "\n", encoding="utf-8")
    completed_by_index = {
        int(record["root_index"]): record["analysis"]
        for record in progress if record.get("kind") == "complete"
    }
    incomplete_by_index = {
        int(record["root_index"]): record
        for record in progress
        if record.get("kind") in ("timeout", "interrupted", "skipped_cap", "error")
    }
    started_indices = {
        int(record["root_index"])
        for record in progress if record.get("kind") == "started"
    }
    finished_indices = set(completed_by_index) | set(incomplete_by_index)
    for index in sorted(started_indices - finished_indices):
        record = {
            "kind": "interrupted", "root_index": index,
            "seed": int(roots[index - 1]["seed"]),
            "game_index": int(roots[index - 1]["game_index"]),
            "turn_index": int(roots[index - 1]["turn_index"]),
            "reason": "process stopped after root start; no retry per preregistration",
        }
        with progress_path.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps(record) + "\n")
        incomplete_by_index[index] = record
    complete = [completed_by_index[index] for index in sorted(completed_by_index)]
    incomplete = [incomplete_by_index[index] for index in sorted(incomplete_by_index)]
    for index, row in enumerate(roots, start=1):
        if index in finished_indices or index in started_indices:
            continue
        if time.perf_counter() >= analysis_deadline:
            for skipped_index, item in enumerate(roots[index - 1:], start=index):
                record = {
                    "kind": "skipped_cap", "root_index": skipped_index,
                    "seed": int(item["seed"]), "game_index": int(item["game_index"]),
                    "turn_index": int(item["turn_index"]), "reason": "three-hour cap",
                }
                with progress_path.open("a", encoding="utf-8") as stream:
                    stream.write(json.dumps(record) + "\n")
                incomplete.append(record)
            break
        started_record = {
            "kind": "started", "root_index": index,
            "seed": int(row["seed"]), "game_index": int(row["game_index"]),
            "turn_index": int(row["turn_index"]),
        }
        with progress_path.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps(started_record) + "\n")
        try:
            analysis = _analyze_root(row, lexicon)
        except TimeoutError as exc:
            record = {
                "kind": "timeout", "root_index": index,
                "seed": int(row["seed"]), "game_index": int(row["game_index"]),
                "turn_index": int(row["turn_index"]), "reason": str(exc),
            }
            with progress_path.open("a", encoding="utf-8") as stream:
                stream.write(json.dumps(record) + "\n")
            incomplete.append(record)
            print(f"root {index}/40 timed out", flush=True)
            continue
        except Exception as exc:
            record = {
                "kind": "error", "root_index": index,
                "seed": int(row["seed"]), "game_index": int(row["game_index"]),
                "turn_index": int(row["turn_index"]),
                "reason": f"{type(exc).__name__}: {exc}",
            }
            with progress_path.open("a", encoding="utf-8") as stream:
                stream.write(json.dumps(record) + "\n")
            raise
        complete.append(analysis)
        with progress_path.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps({
                "kind": "complete", "root_index": index, "analysis": analysis,
            }) + "\n")
        print(f"root {index}/40 complete", flush=True)

    has_errors = any(item.get("kind") == "error" for item in incomplete)
    if len(complete) >= 30:
        deltas = [
            root["methods"]["paired_sequential"]["holdout_regret"]
            - root["methods"]["independent_uniform"]["holdout_regret"]
            for root in complete
        ]
        mean_delta = statistics.fmean(deltas)
        interval = _bootstrap_mean(deltas, 3860001)
        signal = not has_errors and mean_delta <= -2.0 and interval[1] < 0.0
        status = (
            "EVALUATION_INVALID"
            if has_errors
            else "POSITION_CONFIRMATION_SIGNAL" if signal else "NO_FROZEN_SIGNAL"
        )
    else:
        deltas, mean_delta, interval, signal = [], None, None, False
        status = "EVALUATION_INVALID" if has_errors else "UNDERPOWERED_DESIGN"
    method_summary = {}
    for name in (
        "independent_uniform", "paired_uniform", "independent_sequential", "paired_sequential"
    ):
        regrets = [root["methods"][name]["holdout_regret"] for root in complete]
        method_summary[name] = {
            "mean_holdout_regret": statistics.fmean(regrets) if regrets else None,
            "median_holdout_regret": statistics.median(regrets) if regrets else None,
            "oracle_match_rate": statistics.fmean(
                float(root["methods"][name]["holdout_oracle_match"]) for root in complete
            ) if regrets else None,
            "mean_evaluations": statistics.fmean(
                root["methods"][name]["evaluations"] for root in complete
            ) if regrets else None,
            "mean_elapsed_seconds": statistics.fmean(
                root["methods"][name]["elapsed_seconds"] for root in complete
            ) if regrets else None,
        }
    result = {
        "schema_version": 1,
        "experiment_id": "M-386",
        "status": status,
        "fresh_position_only": True,
        "selected_roots": len(roots),
        "complete_roots": len(complete),
        "incomplete_roots": incomplete,
        "candidate_count": 12,
        "discovery_budget_per_method": DISCOVERY_BUDGET,
        "holdout_worlds_per_root": HOLDOUT_WORLDS,
        "primary_mean_regret_delta_paired_sequential_minus_independent_uniform": mean_delta,
        "primary_bootstrap_95": interval,
        "primary_signal_gate": "mean <= -2 and bootstrap upper < 0",
        "signal_observed": signal,
        "bootstrap_seed": 3860001,
        "methods": method_summary,
        "roots": complete,
        "input_sha256": {"trace": _sha256(trace_path), "audit": _sha256(audit_path)},
        "interpretation_limit": "Fresh-position move-identification evidence only; not playing-strength or promotion evidence.",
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
