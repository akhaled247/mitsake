"""Independent integrity and preregistered summary audit for M1247 holdout."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import statistics
from pathlib import Path
from typing import Any

import numpy as np

EXPERIMENT_ID = "M1247"
CLUSTERS = 24
BASE_SEED = 20302611
WORLDS = 32
MASTER_SEED = 12_470_001
BOOTSTRAPS = 20_000
BOOTSTRAP_SEED = 124_703_001


def _key(value: Any) -> str:
    return json.dumps(value, separators=(",", ":"), ensure_ascii=True)


def _read_jsonl(path: Path) -> list[dict[str, Any]]:
    records = []
    with path.open(encoding="utf-8") as stream:
        for line_no, line in enumerate(stream, 1):
            if not line.strip():
                continue
            row = json.loads(line)
            if not isinstance(row, dict):
                raise ValueError(f"{path}:{line_no}: expected object")
            records.append(row)
    return records


def _bootstrap(values: list[float], rng: np.random.Generator) -> list[float]:
    draws = rng.integers(0, len(values), size=(BOOTSTRAPS, len(values)))
    means = np.asarray(values)[draws].mean(axis=1)
    return [float(x) for x in np.quantile(means, [0.025, 0.975], method="linear")]


def audit_records(frozen: dict[str, Any], progress: list[dict[str, Any]],
                  summary: dict[str, Any]) -> dict[str, Any]:
    errors: list[str] = []
    selected = frozen.get("selected", [])
    if frozen.get("status") != "ACTIONS_FROZEN_BEFORE_HOLDOUT" or len(selected) != CLUSTERS:
        errors.append("frozen action manifest missing or has wrong cohort size")
    view_seeds = [int(row.get("seed", -1)) for row in selected]
    if view_seeds != list(range(BASE_SEED, BASE_SEED + CLUSTERS)):
        errors.append("frozen view seed identity mismatch")
    action_changes = 0
    ratios = []
    for index, row in enumerate(selected):
        roots = row.get("candidate_roots", [])
        if len(roots) != 6:
            errors.append(f"view {index}: expected six frozen roots")
        root_keys = {_key(root.get("key")) for root in roots if isinstance(root, dict)}
        actions = row.get("actions", {})
        for arm in ("independent", "common_world"):
            if _key(actions.get(arm, {}).get("key")) not in root_keys:
                errors.append(f"view {index}: {arm} action is outside frozen roots")
        if row.get("simulations") != {"independent": 24, "common_world": 30}:
            errors.append(f"view {index}: completed root trial count mismatch")
        action_changes += int(actions.get("independent", {}).get("key")
                              != actions.get("common_world", {}).get("key"))
        try:
            ratios.append(float(row["search_wall_ms"]["common_world"])
                          / float(row["search_wall_ms"]["independent"]))
        except (KeyError, TypeError, ValueError, ZeroDivisionError):
            errors.append(f"view {index}: missing or invalid search wall")
    wall_geo = math.exp(statistics.fmean(math.log(x) for x in ratios)) if len(ratios) == CLUSTERS and all(x > 0 for x in ratios) else None
    if action_changes < 12 or wall_geo is None or wall_geo > 1.05:
        errors.append("registered pre-holdout behavior/work gate failed")

    expected_pairs = {(i, w) for i in range(CLUSTERS) for w in range(WORLDS)}
    observed_pairs: set[tuple[int, int]] = set()
    cluster_points: list[list[float]] = [[] for _ in range(CLUSTERS)]
    cluster_spreads: list[list[float]] = [[] for _ in range(CLUSTERS)]
    games = 0
    for record in progress:
        i, w = record.get("view_index"), record.get("world_index")
        if not isinstance(i, int) or not isinstance(w, int) or (i, w) not in expected_pairs or (i, w) in observed_pairs:
            errors.append("invalid or duplicate holdout world identity")
            continue
        observed_pairs.add((i, w))
        row = selected[i]
        assignment_seed = int.from_bytes(hashlib.sha256(
            f"{EXPERIMENT_ID}:holdout:{row['source']}:{row['seed']}:{w}:{MASTER_SEED}".encode()
        ).digest()[:8], "big")
        expected_world_id = hashlib.sha256(f"{assignment_seed}:{EXPERIMENT_ID}".encode()).hexdigest()[:20]
        if record.get("seed_cluster") != row["seed"] or record.get("world_id") != expected_world_id:
            errors.append(f"view {i}, world {w}: seed/world mapping mismatch")
        arms = {arm: record.get(arm) for arm in ("independent", "common_world")}
        for arm, result in arms.items():
            if not isinstance(result, dict) or result.get("terminal") is not True:
                errors.append(f"view {i}, world {w}: incomplete {arm} game")
                continue
            games += 1
            if result.get("world_id") != expected_world_id or result.get("world_index") != w:
                errors.append(f"view {i}, world {w}: arm mapping mismatch")
            if result.get("arm") != arm:
                errors.append(f"view {i}, world {w}: arm label mismatch")
            if result.get("root_action") != row["actions"][arm]["notation"]:
                errors.append(f"view {i}, world {w}: root action mismatch")
            if not isinstance(result.get("public_action_trace_sha256"), str) or len(result["public_action_trace_sha256"]) != 64:
                errors.append(f"view {i}, world {w}: missing public trace digest")
            elif any(ch not in "0123456789abcdef" for ch in result["public_action_trace_sha256"].lower()):
                errors.append(f"view {i}, world {w}: malformed public trace digest")
            spread = result.get("spread_actor_minus_opponent")
            points = result.get("match_points")
            outcome = result.get("outcome")
            if not isinstance(spread, (int, float)) or not math.isfinite(spread):
                errors.append(f"view {i}, world {w}: invalid terminal spread")
            else:
                expected_points = 1.0 if spread > 0 else 0.5 if spread == 0 else 0.0
                expected_outcome = "W" if spread > 0 else "D" if spread == 0 else "L"
                if points != expected_points or outcome != expected_outcome:
                    errors.append(f"view {i}, world {w}: terminal result fields inconsistent")
            clocks = result.get("charged_wall_ms_by_seat")
            if not isinstance(clocks, list) or len(clocks) != 2 or any(
                not isinstance(x, (int, float)) or not math.isfinite(x) or x < 0 for x in clocks
            ):
                errors.append(f"view {i}, world {w}: invalid charged game wall")
            else:
                searches = result.get("continuation_searches")
                counts = result.get("decisions_by_seat")
                root_wall = result.get("root_selection_wall_ms")
                total_wall = result.get("game_total_charged_wall_ms")
                if (not isinstance(searches, list) or not isinstance(counts, list) or len(counts) != 2
                        or not isinstance(root_wall, (int, float)) or not math.isfinite(root_wall)
                        or not isinstance(total_wall, (int, float)) or not math.isfinite(total_wall)):
                    errors.append(f"view {i}, world {w}: missing game-total time accounting")
                elif any(not isinstance(call, dict) for call in searches):
                    errors.append(f"view {i}, world {w}: malformed continuation search record")
                else:
                    observed_counts = [sum(1 for call in searches if call.get("player") == seat) for seat in (0, 1)]
                    valid_walls = all(isinstance(call.get("wall_ms"), (int, float))
                                      and math.isfinite(call["wall_ms"]) and call["wall_ms"] >= 0
                                      for call in searches)
                    observed_walls = [sum(float(call["wall_ms"]) for call in searches
                                          if call.get("player") == seat) if valid_walls else float("nan")
                                      for seat in (0, 1)]
                    observed_walls[0] += float(root_wall)
                    if counts != observed_counts or any(abs(x - y) > 1e-3 for x, y in zip(clocks, observed_walls)):
                        errors.append(f"view {i}, world {w}: charged wall/count reconciliation failed")
                    if abs(float(total_wall) - sum(clocks)) > 1e-3:
                        errors.append(f"view {i}, world {w}: game-total wall mismatch")
                    if abs(float(root_wall) - float(row["search_wall_ms"][arm])) > 1e-6:
                        errors.append(f"view {i}, world {w}: root search wall mismatch")
                    for call in searches:
                        elapsed = call.get("wall_ms")
                        if (not isinstance(elapsed, (int, float)) or not math.isfinite(elapsed)
                                or elapsed < 0 or call.get("deadline_overrun_ms") not in (0, 0.0)):
                            errors.append(f"view {i}, world {w}: continuation clock/fallback failure")
        a, b = arms["independent"], arms["common_world"]
        if (isinstance(a, dict) and isinstance(b, dict)
                and isinstance(a.get("match_points"), (int, float))
                and isinstance(b.get("match_points"), (int, float))
                and isinstance(a.get("spread_actor_minus_opponent"), (int, float))
                and isinstance(b.get("spread_actor_minus_opponent"), (int, float))):
            delta = b.get("match_points") - a.get("match_points")
            spread_delta = b.get("spread_actor_minus_opponent") - a.get("spread_actor_minus_opponent")
            if record.get("paired_match_point_delta") != delta or record.get("paired_spread_delta") != spread_delta:
                errors.append(f"view {i}, world {w}: paired deltas mismatch")
            cluster_points[i].append(float(delta))
            cluster_spreads[i].append(float(spread_delta))
    if observed_pairs != expected_pairs or len(progress) != CLUSTERS * WORLDS:
        errors.append("holdout world coverage mismatch")
    if any(len(x) != WORLDS for x in cluster_points + cluster_spreads):
        errors.append("incomplete cluster outcomes")

    means = [statistics.fmean(x) for x in cluster_points if x]
    spreads = [statistics.fmean(x) for x in cluster_spreads if x]
    if len(means) == CLUSTERS and len(spreads) == CLUSTERS:
        mean_points = statistics.fmean(means)
        rng = np.random.default_rng(BOOTSTRAP_SEED)
        points_ci = _bootstrap(means, rng)
        mean_spread = statistics.fmean(spreads)
        spread_ci = _bootstrap(spreads, rng)
    else:
        mean_points = mean_spread = None
        points_ci = spread_ci = None
    expected_summary = {
        "games": 2 * CLUSTERS * WORLDS,
        "independent_clusters": CLUSTERS,
        "paired_worlds_per_cluster": WORLDS,
        "cluster_match_point_delta_mean": mean_points,
        "cluster_match_point_delta_bootstrap_95_ci": points_ci,
        "cluster_spread_delta_mean": mean_spread,
        "cluster_spread_delta_bootstrap_95_ci": spread_ci,
    }
    for key, value in expected_summary.items():
        actual = summary.get(key)
        if isinstance(value, list) and isinstance(actual, list):
            if len(value) != len(actual) or any(abs(float(x) - float(y)) > 1e-12 for x, y in zip(value, actual)):
                errors.append(f"summary mismatch: {key}")
        elif isinstance(value, float) and isinstance(actual, (int, float)):
            if not math.isclose(value, float(actual), rel_tol=1e-12, abs_tol=1e-12):
                errors.append(f"summary mismatch: {key}")
        elif actual != value:
            errors.append(f"summary mismatch: {key}")
    if summary.get("status") != "COMPLETE_SEEDLESS_FULLGAME_DIAGNOSTIC":
        errors.append("summary status mismatch")
    return {
        "experiment": EXPERIMENT_ID,
        "stage": "integrity_failed" if errors else "integrity_pass",
        "clusters": len(selected),
        "paired_worlds": len(progress),
        "complete_games": games,
        "action_changes": action_changes,
        "search_wall_geomean_ratio": wall_geo,
        "mean_paired_match_point_delta": mean_points,
        "match_point_delta_cluster_bootstrap_95_ci": points_ci,
        "mean_spread_delta": mean_spread,
        "spread_delta_cluster_bootstrap_95_ci": spread_ci,
        "integrity_errors": errors,
        "champion_promotion_authorized": False,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--frozen", type=Path, required=True)
    parser.add_argument("--progress", type=Path, required=True)
    parser.add_argument("--summary", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args(argv)
    result = audit_records(json.loads(args.frozen.read_text(encoding="utf-8-sig")),
                           _read_jsonl(args.progress),
                           json.loads(args.summary.read_text(encoding="utf-8-sig")))
    result["input_sha256"] = {
        p.name: hashlib.sha256(p.read_bytes()).hexdigest()
        for p in (args.frozen, args.progress, args.summary)
    }
    with args.out.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(result, stream, indent=2, allow_nan=False)
        stream.write("\n")
    print(json.dumps({k: v for k, v in result.items() if k != "integrity_errors"}
                     | {"integrity_error_count": len(result["integrity_errors"])}, indent=2))
    return 0 if result["stage"] == "integrity_pass" else 2


if __name__ == "__main__":
    raise SystemExit(main())
