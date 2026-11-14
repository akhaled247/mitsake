"""M-389 reduced-holdout candidate-support diagnostic."""

from __future__ import annotations

import argparse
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

# Freeze the M-389 workload and use a distinct deterministic stream namespace.
M388_SEED = base._seed
base.HOLDOUT_WORLDS = 64


def _seed(label: str, row: dict) -> int:
    import hashlib

    payload = f"M389:{label}:{row['seed']}:{row['game_index']}:{row['turn_index']}".encode("ascii")
    return int.from_bytes(hashlib.sha256(payload).digest()[:8], "little")


base._seed = _seed


def run(trace_path: Path, audit_path: Path, output_path: Path) -> dict:
    if output_path.exists():
        raise FileExistsError(f"refusing to overwrite M-389 output: {output_path}")
    roots = base._inputs(trace_path, audit_path)
    lexicon = base.get_cached_lexicon(str(base.default_lexicon_path()))
    deadline = time.perf_counter() + 7200.0
    progress_path = output_path.with_suffix(output_path.suffix + ".progress.jsonl")
    if progress_path.exists():
        raise FileExistsError(f"refusing to overwrite M-389 progress: {progress_path}")
    input_hashes = {"trace": base._sha256(trace_path), "audit": base._sha256(audit_path)}
    with progress_path.open("w", encoding="utf-8") as stream:
        stream.write(json.dumps({"kind": "manifest", "experiment_id": "M-389", "input_sha256": input_hashes}) + "\n")

    complete, incomplete = [], []
    for index, row in enumerate(roots, 1):
        if time.perf_counter() >= deadline:
            rec = {"kind": "not_started_cap", "root_index": index, "reason": "two-hour analysis cap"}
            incomplete.append(rec)
            with progress_path.open("a", encoding="utf-8") as stream:
                stream.write(json.dumps(rec) + "\n")
            continue
        started = {"kind": "started", "root_index": index, "seed": row["seed"], "game_index": row["game_index"]}
        with progress_path.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps(started) + "\n")
        try:
            analysis = base._analyze_root(row, lexicon)
        except TimeoutError as exc:
            rec = {**started, "kind": "timeout", "reason": str(exc)}
            incomplete.append(rec)
            with progress_path.open("a", encoding="utf-8") as stream:
                stream.write(json.dumps(rec) + "\n")
            print(f"root {index}/40 timed out", flush=True)
            continue
        except Exception as exc:
            rec = {**started, "kind": "error", "reason": f"{type(exc).__name__}: {exc}"}
            incomplete.append(rec)
            with progress_path.open("a", encoding="utf-8") as stream:
                stream.write(json.dumps(rec) + "\n")
            print(f"root {index}/40 error: {rec['reason']}", flush=True)
            continue
        rec = {"kind": "complete", "root_index": index, "analysis": analysis}
        complete.append(analysis)
        with progress_path.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps(rec, separators=(",", ":")) + "\n")
        print(f"root {index}/40 complete", flush=True)

    errors = any(x.get("kind") == "error" for x in incomplete)
    if errors:
        status = "INVALID_INTEGRITY_OR_IMPLEMENTATION_ERROR"
    elif len(complete) < 30:
        status = "INCONCLUSIVE_INSUFFICIENT_ROOTS"
    else:
        status = "CANDIDATE_SUPPORT_GATE_FAILED"
    if len(complete) >= 30 and not errors:
        deltas = [x["wide_holdout_regret"] - x["narrow_holdout_regret"] for x in complete]
        mean = statistics.fmean(deltas)
        ci = base._bootstrap(deltas, 3890001)
        passed = mean <= -1.0 and ci[1] < 0
        status = "CANDIDATE_SUPPORT_SIGNAL" if passed else "CANDIDATE_SUPPORT_GATE_FAILED"
    else:
        mean, ci, passed = None, None, False
    result = {
        "schema_version": 1,
        "experiment_id": "M-389",
        "status": status,
        "interpretation_limit": "64-world same-state mechanism diagnostic on reused M-386 public positions; no strength inference.",
        "selected_roots": len(roots),
        "complete_roots": len(complete),
        "incomplete_roots": incomplete,
        "error_free": not errors,
        "wide_pool_size": 48,
        "narrow_pool_size": 12,
        "discovery_budget_per_arm": 96,
        "holdout_worlds": 64,
        "primary_mean_regret_delta": mean,
        "primary_bootstrap_95": ci,
        "primary_signal_gate": "mean <= -1 and bootstrap 95% upper endpoint < 0",
        "primary_signal_observed": passed,
        "bootstrap_seed": 3890001,
        "wide_oracle_outside_narrow12_rate": statistics.fmean(x["wide_oracle_outside_narrow12"] for x in complete) if complete else None,
        "mean_narrow_regret": statistics.fmean(x["narrow_holdout_regret"] for x in complete) if complete else None,
        "mean_wide_regret": statistics.fmean(x["wide_holdout_regret"] for x in complete) if complete else None,
        "mean_root_elapsed_seconds": statistics.fmean(x["elapsed_seconds"] for x in complete) if complete else None,
        "roots": complete,
        "input_sha256": input_hashes,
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
    print(json.dumps({key: value for key, value in result.items() if key != "roots"}, indent=2))


if __name__ == "__main__":
    main()
