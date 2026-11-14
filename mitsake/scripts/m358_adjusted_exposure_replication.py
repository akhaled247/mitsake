"""Post-hoc rank-association sensitivity for M-355 candidate exposure."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import random
import statistics
import time
from collections import defaultdict
from pathlib import Path

EXPECTED_TRACE_SHA256 = "007e5158d41034020cbb8c9341b80e0e6f226c46219c5d532e206aaee989085a"
EXPECTED_POSITIONS = 222
PHASES = ("61+", "31-60", "15-30", "0-14")


def _sha(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def _rank(values: list[float]) -> list[float]:
    order = sorted(range(len(values)), key=values.__getitem__)
    result = [0.0] * len(values)
    i = 0
    while i < len(order):
        j = i + 1
        while j < len(order) and values[order[j]] == values[order[i]]:
            j += 1
        rank = (i + 1 + j) / 2.0
        for k in range(i, j):
            result[order[k]] = rank
        i = j
    return result


def _corr(x: list[float], y: list[float]) -> float | None:
    if len(x) != len(y) or len(x) < 3:
        return None
    mx, my = statistics.mean(x), statistics.mean(y)
    dx, dy = [v - mx for v in x], [v - my for v in y]
    den = math.sqrt(sum(v * v for v in dx) * sum(v * v for v in dy))
    return sum(a * b for a, b in zip(dx, dy)) / den if den else None


def _basis(columns: list[list[float]]) -> list[list[float]]:
    """Modified Gram-Schmidt; skips constant or collinear adjustment columns."""
    orthogonal: list[list[float]] = []
    for source in columns:
        vector = [float(value) for value in source]
        for axis in orthogonal:
            scale = sum(a * b for a, b in zip(vector, axis))
            vector = [a - scale * b for a, b in zip(vector, axis)]
        norm = math.sqrt(sum(value * value for value in vector))
        if norm > 1e-8:
            orthogonal.append([value / norm for value in vector])
    return orthogonal


def _residual(values: list[float], basis: list[list[float]]) -> list[float]:
    result = [float(value) for value in values]
    for axis in basis:
        scale = sum(a * b for a, b in zip(result, axis))
        result = [a - scale * b for a, b in zip(result, axis)]
    return result


def _adjusted_corr(rows: list[dict], outcome: str, predictor: str = "chosen_mean_opponent_best_score") -> float | None:
    if len(rows) < 3:
        return None
    x = _rank([float(row[predictor]) for row in rows])
    y = _rank([float(row[outcome]) for row in rows])
    equity = _rank([float(row["chosen_static_equity"]) for row in rows])
    exposure = _rank([float(row["chosen_mean_opponent_best_score"]) for row in rows])
    bag = _rank([float(row["bag_count"]) for row in rows])
    legal = _rank([math.log1p(float(row["legal_action_count"])) for row in rows])
    elapsed = _rank([math.log1p(float(row["decision_elapsed_ms"])) for row in rows])
    phase = [row["phase_bin"] for row in rows]
    peer_predictor = exposure if predictor == "chosen_static_equity" else equity
    controls = [[1.0] * len(rows), peer_predictor, bag, legal, elapsed]
    controls.extend([[float(value == label) for value in phase] for label in PHASES[1:]])
    basis = _basis(controls)
    return _corr(_residual(x, basis), _residual(y, basis))


def _percentile(values: list[float], fraction: float) -> float:
    ordered = sorted(values)
    index = min(len(ordered) - 1, max(0, math.ceil(fraction * len(ordered)) - 1))
    return ordered[index]


def _cluster_bootstrap(rows: list[dict], outcome: str, predictor: str, count: int, seed: int) -> list[float]:
    groups: dict[tuple[int, int], list[dict]] = defaultdict(list)
    for row in rows:
        groups[(row["seed"], row["game_index"])].append(row)
    keys = sorted(groups)
    rng = random.Random(seed)
    estimates = []
    for _ in range(count):
        sample = [row for key in rng.choices(keys, k=len(keys)) for row in groups[key]]
        estimate = _adjusted_corr(sample, outcome, predictor)
        if estimate is not None and math.isfinite(estimate):
            estimates.append(estimate)
    if len(estimates) != count:
        raise ValueError(f"only {len(estimates)}/{count} bootstrap estimates were finite")
    return [_percentile(estimates, .025), _percentile(estimates, .975)]


def _phase(bag: int) -> str:
    if bag > 60:
        return "61+"
    if bag > 30:
        return "31-60"
    if bag > 14:
        return "15-30"
    return "0-14"


def run(m357_path: Path, trace_path: Path, output_path: Path, bootstrap: int) -> dict:
    started = time.perf_counter()
    trace_sha = _sha(trace_path)
    if trace_sha != EXPECTED_TRACE_SHA256:
        raise ValueError("trace hash differs from frozen M-352 input")
    source = json.loads(m357_path.read_text(encoding="utf-8"))
    if not source.get("complete") or source.get("trace_sha256") != trace_sha:
        raise ValueError("M-355 artifact is incomplete or refers to another trace")
    if source.get("evaluated_positions") != EXPECTED_POSITIONS:
        raise ValueError("M-355 artifact has unexpected position count")

    telemetry = {}
    with trace_path.open("r", encoding="utf-8") as handle:
        for line in handle:
            if not line.strip():
                continue
            row = json.loads(line)
            if row.get("agent_id") == "search" and "acting_rack_before" in row:
                key = (int(row["seed"]), int(row["game_index"]), int(row["turn_index"]))
                telemetry[key] = row

    rows = []
    for item in source["position_rows"]:
        key = (int(item["seed"]), int(item["game_index"]), int(item["turn_index"]))
        observed = telemetry.get(key)
        if observed is None:
            raise ValueError(f"missing exact telemetry join {key}")
        elapsed = float(observed["decision_elapsed_ms"])
        if _phase(int(observed["bag_count_before"])) != item["phase_bin"]:
            raise ValueError(f"phase mismatch for {key}")
        rows.append({
            **item,
            "decision_elapsed_ms": elapsed,
            "decision_time_ge_6000ms": elapsed >= 6000.0,
        })
    game_keys = {(row["seed"], row["game_index"]) for row in rows}
    if len(rows) != EXPECTED_POSITIONS or len(game_keys) != 20:
        raise ValueError("position/game-cluster integrity mismatch")

    primary = _adjusted_corr(rows, "actual_reply_score")
    equity_adjusted = _adjusted_corr(rows, "actual_reply_score", "chosen_static_equity")
    ci = _cluster_bootstrap(
        rows, "actual_reply_score", "chosen_mean_opponent_best_score", bootstrap, 35601
    )
    strata = {}
    for label, predicate in (
        ("below_6000ms", lambda row: not row["decision_time_ge_6000ms"]),
        ("at_least_6000ms", lambda row: row["decision_time_ge_6000ms"]),
    ):
        sample = [row for row in rows if predicate(row)]
        strata[label] = {
            "positions": len(sample),
            "spearman_exposure_vs_raw_reply": _corr(
                _rank([float(row["chosen_mean_opponent_best_score"]) for row in sample]),
                _rank([float(row["actual_reply_score"]) for row in sample]),
            ),
            "spearman_equity_vs_raw_reply": _corr(
                _rank([float(row["chosen_static_equity"]) for row in sample]),
                _rank([float(row["actual_reply_score"]) for row in sample]),
            ),
        }
    low = strata["below_6000ms"]["spearman_exposure_vs_raw_reply"]
    high = strata["at_least_6000ms"]["spearman_exposure_vs_raw_reply"]
    report = {
        "schema_version": 1,
        "experiment_id": "M-358",
        "purpose": "independent-cohort adjusted exposure replication; not strength evidence",
        "m357_sha256": _sha(m357_path),
        "trace_sha256": trace_sha,
        "script_sha256": _sha(Path(__file__)),
        "positions": len(rows),
        "game_clusters": len(game_keys),
        "decision_elapsed_ge_6000ms_positions": sum(row["decision_time_ge_6000ms"] for row in rows),
        "decision_elapsed_max_ms": max(row["decision_elapsed_ms"] for row in rows),
        "adjusted_partial_spearman_exposure_vs_raw_reply": primary,
        "adjusted_exposure_game_cluster_bootstrap_ci95": ci,
        "adjusted_partial_spearman_equity_vs_raw_reply_comparator": equity_adjusted,
        "elapsed_strata": strata,
        "elapsed_strata_exposure_spearman_difference_high_minus_low": high - low,
        "bootstrap_requested": bootstrap,
        "bootstrap_completed": bootstrap,
        "adjusted_replication_signal": bool(primary is not None and ci[0] > 0),
        "wall_seconds": time.perf_counter() - started,
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--m357-json", type=Path, required=True)
    parser.add_argument("--turn-jsonl", type=Path, required=True)
    parser.add_argument("--output-json", type=Path, required=True)
    parser.add_argument("--bootstrap", type=int, default=10_000)
    args = parser.parse_args()
    if args.bootstrap != 10_000:
        parser.error("the frozen M-358 design requires exactly 10000 bootstrap replicates")
    report = run(args.m357_json, args.turn_jsonl, args.output_json, args.bootstrap)
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
