"""M-410 equal-evaluation paired-racing phase-transfer diagnostic."""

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
from scripts.m377_paired_sequential_move_identification import _draw_world, _root_context, _value
from scripts.m386_fresh_position_paired_racing import _sequential, _stream_seed, _uniform

EXPERIMENT_ID = "M-410"
METHODS = ("independent_uniform", "paired_uniform", "paired_sequential")
DISCOVERY_BUDGET = 96
HOLDOUT_WORLDS = 128
ROOT_CAP_SECONDS = 180.0
WHOLE_CAP_SECONDS = 900.0
U64_MASK = (1 << 64) - 1


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _seed(label: str, row: dict) -> int:
    raw = f"M410:{label}:{row['seed']}:{row['game_index']}:{row['turn_index']}".encode("ascii")
    return int.from_bytes(hashlib.sha256(raw).digest()[:8], "little")


def select_roots(trace: Path, audit_path: Path, lexicon):
    audit = json.loads(audit_path.read_text(encoding="utf-8"))
    summary = audit.get("summary", {})
    if (audit.get("experiment_id") != "M-407-control-screen" or not audit.get("integrity_pass")
            or summary.get("scheduled_games") != 5 or summary.get("completed_valid_games") != 5
            or summary.get("excluded_games") or summary.get("privacy_violations")):
        raise ValueError("M-407 control M-310 audit failed frozen integrity checks")
    games: dict[tuple[int, int], list[dict]] = defaultdict(list)
    with trace.open(encoding="utf-8") as stream:
        for line in stream:
            if line.strip():
                row = json.loads(line)
                if row.get("experiment_id") != "M-407-control-screen":
                    raise ValueError("M-407 control trace identity mismatch")
                games[(int(row["seed"]), int(row["game_index"]))].append(row)
    roots = []
    for (seed, game_index), raw_rows in sorted(games.items()):
        rows = _with_zero_streaks(sorted(raw_rows, key=lambda r: int(r["turn_index"])))
        for row in rows:
            if int(row["turn_index"]) >= 2 and row.get("agent_id") == "search":
                view, candidates, unseen, opponent_size = _root_context(row, lexicon)
                ids = [stable_candidate_id(move) for move in candidates]
                if len(candidates) != 12 or len(set(ids)) != 12:
                    raise ValueError("M-410 requires twelve unique native/Python-parity roots")
                roots.append({
                    "row": row, "view": view, "candidates": candidates,
                    "unseen": unseen, "opponent_size": opponent_size,
                    "seed": seed, "game_index": game_index,
                    "turn_index": int(row["turn_index"]),
                    "bag_count": int(row["bag_count_before"]),
                    "candidate_count": len(candidates),
                    "candidate_hash": hashlib.sha256(",".join(map(str, ids)).encode("ascii")).hexdigest(),
                })
                break
    if len(roots) != 5 or len({(r["seed"], r["game_index"]) for r in roots}) != 5:
        raise ValueError(f"expected five earliest per-game roots, found {len(roots)}")
    return roots


def analyze_root(root: dict, holdout_worlds: int = HOLDOUT_WORLDS) -> dict:
    started = time.perf_counter()
    deadline = started + ROOT_CAP_SECONDS
    row = root["row"]
    view, candidates = root["view"], root["candidates"]
    unseen, opponent_size = root["unseen"], root["opponent_size"]
    methods = {}
    stream_hashes = {}
    configurations = {
        "independent_uniform": ("uniform", False),
        "paired_uniform": ("uniform", True),
        "paired_sequential": ("sequential", True),
    }
    for label in METHODS:
        algorithm, paired = configurations[label]
        seed = _seed("discovery:" + label, row)
        stream_hashes[label] = hashlib.sha256(str(seed).encode("ascii")).hexdigest()
        if algorithm == "uniform":
            result = _uniform(candidates, view, unseen, opponent_size, seed, paired, deadline)
        else:
            result = _sequential(candidates, view, unseen, opponent_size, seed, paired, deadline)
        if result["evaluations"] != DISCOVERY_BUDGET or any(n < 0 for n in result["counts"]):
            raise ValueError(f"{label} violated the frozen 96-evaluation schedule")
        methods[label] = result

    holdout_seed = _seed("independent-holdout", row)
    holdout_hash = hashlib.sha256(str(holdout_seed).encode("ascii")).hexdigest()
    if holdout_hash in stream_hashes.values():
        raise ValueError("holdout stream collided with a discovery stream")
    rng = random.Random(holdout_seed)
    holdout = [[] for _ in candidates]
    for world_index in range(holdout_worlds):
        world = _draw_world(rng, unseen, opponent_size)
        world_seed = (holdout_seed + world_index) & U64_MASK
        for index, move in enumerate(candidates):
            holdout[index].append(_value(view, move, world, world_seed, deadline))
    means = [statistics.fmean(values) for values in holdout]
    oracle = max(range(len(candidates)), key=lambda i: (means[i], -i))
    for method in methods.values():
        method["holdout_regret"] = means[oracle] - means[method["choice"]]
        method["holdout_oracle_match"] = method["choice"] == oracle
    elapsed = time.perf_counter() - started
    if elapsed > ROOT_CAP_SECONDS:
        raise TimeoutError("M-410 root exceeded its frozen 180-second cap")
    # Persist only numeric diagnostics and a digest; no move notation or placements.
    return {
        "seed": root["seed"], "game_index": root["game_index"],
        "turn_index": root["turn_index"], "bag_count": int(row["bag_count_before"]),
        "candidate_hash": root["candidate_hash"], "candidate_count": len(candidates),
        "methods": methods, "holdout_worlds": holdout_worlds,
        "holdout_oracle_index": oracle, "holdout_candidate_means": means,
        "discovery_stream_hashes": stream_hashes, "holdout_stream_hash": holdout_hash,
        "elapsed_seconds": elapsed,
    }


def bootstrap(values: list[float], seed: int = 4100001) -> list[float]:
    rng = random.Random(seed)
    n = len(values)
    samples = sorted(statistics.fmean(rng.choices(values, k=n)) for _ in range(10_000))
    return [samples[249], samples[9749]]


def run(trace: Path, audit: Path, output: Path) -> dict:
    if output.exists():
        raise FileExistsError(f"refusing to overwrite M-410 output: {output}")
    progress = output.with_suffix(output.suffix + ".progress.jsonl")
    if progress.exists():
        raise FileExistsError(f"refusing to overwrite M-410 progress: {progress}")
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    roots = select_roots(trace, audit, lexicon)
    started = time.perf_counter()
    rows = []
    with progress.open("x", encoding="utf-8") as stream:
        stream.write(json.dumps({
            "kind": "manifest", "experiment_id": EXPERIMENT_ID,
            "trace_sha256": sha256(trace), "audit_sha256": sha256(audit),
            "root_keys": [{k: r[k] for k in ("seed", "game_index", "turn_index", "bag_count", "candidate_count", "candidate_hash")} for r in roots],
            "discovery_budget_each": DISCOVERY_BUDGET, "holdout_worlds": HOLDOUT_WORLDS,
        }) + "\n")
        stream.flush()
        for index, root in enumerate(roots):
            if time.perf_counter() - started > WHOLE_CAP_SECONDS:
                raise TimeoutError("M-410 exceeded its 900-second whole-run cap")
            result = analyze_root(root)
            rows.append(result)
            stream.write(json.dumps({"kind": "root", "root_index": index, **result}) + "\n")
            stream.flush()
    primary = [r["methods"]["paired_sequential"]["holdout_regret"]
               - r["methods"]["independent_uniform"]["holdout_regret"] for r in rows]
    paired = [r["methods"]["paired_uniform"]["holdout_regret"]
              - r["methods"]["independent_uniform"]["holdout_regret"] for r in rows]
    seq_vs_paired = [r["methods"]["paired_sequential"]["holdout_regret"]
                     - r["methods"]["paired_uniform"]["holdout_regret"] for r in rows]
    result = {
        "experiment_id": EXPERIMENT_ID, "status": "complete",
        "trace_sha256": sha256(trace), "audit_sha256": sha256(audit),
        "roots": rows, "primary_paired_sequential_minus_independent_uniform": primary,
        "primary_mean": statistics.fmean(primary), "primary_median": statistics.median(primary),
        "primary_descriptive_root_bootstrap_95": bootstrap(primary),
        "paired_uniform_minus_independent_uniform": paired,
        "paired_uniform_mean": statistics.fmean(paired),
        "sequential_minus_paired_uniform": seq_vs_paired,
        "sequential_minus_paired_uniform_mean": statistics.fmean(seq_vs_paired),
        "all_methods_exact_96_discovery_evaluations": all(
            r["methods"][m]["evaluations"] == DISCOVERY_BUDGET for r in rows for m in METHODS
        ),
        "interpretation_limit": "Five development early-game positions; move-identification diagnostic only, no strength inference.",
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
    summary = {k: v for k, v in result.items() if k != "roots"}
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
