"""Measure shared-world return covariance on fresh bag-positive Scrabble roots."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import random
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from m310_candidate_audit import (  # noqa: E402
    _board, _placements_key, _public_unseen, _rack, _rank_search_candidates,
    _with_zero_streaks,
)
from scrabble_engine.game import PublicView  # noqa: E402
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402
from scrabble_engine.moves import generate_plays  # noqa: E402
from scrabble_engine.native_bridge import (  # noqa: E402
    native_diagnostic_depth2_trial_value, native_rank_search_candidates,
)


BASE_SEED = 20266599
PANEL_GAMES = 40
WORLD_COUNT = 64
EXPECTED_SEEDS = tuple(range(BASE_SEED, BASE_SEED + PANEL_GAMES))


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def validate_inputs(panel: dict, integrity: dict, rows: list[dict]) -> None:
    if panel.get("experiment_id") != "M-375-observation" or panel.get("scheduled_games") != PANEL_GAMES:
        raise ValueError("panel experiment identity/game count mismatch")
    if integrity.get("experiment_id") != "M-375-observation" or not integrity.get("integrity_pass"):
        raise ValueError("M-310 integrity audit did not pass for M-375")
    summary = integrity.get("summary", {})
    if summary.get("scheduled_games") != PANEL_GAMES or summary.get("completed_valid_games") != PANEL_GAMES:
        raise ValueError("M-310 scheduled/completed game count mismatch")
    if summary.get("privacy_violations"):
        raise ValueError("M-310 reported privacy violations")
    details = panel.get("games_detail", [])
    if len(details) != PANEL_GAMES:
        raise ValueError("panel game detail coverage mismatch")
    expected = set(EXPECTED_SEEDS)
    seen = set()
    starts = [0, 0]
    for index, game in enumerate(details):
        seed = int(game.get("seed", -1))
        if seed != BASE_SEED + index or seed not in expected or seed in seen:
            raise ValueError("panel seed/index mapping mismatch")
        seen.add(seed)
        if game.get("external_source") != "macondo-simming":
            raise ValueError("panel opponent identity mismatch")
        if game.get("truncated"):
            raise ValueError("panel contains a truncated game")
        starts[0 if game.get("agent_a_starts") else 1] += 1
    if seen != expected or starts != [20, 20]:
        raise ValueError("panel seed coverage or seat balance mismatch")
    trace_games = {(int(r.get("seed", -1)), int(r.get("game_index", -1))) for r in rows}
    want_games = {(seed, i) for i, seed in enumerate(EXPECTED_SEEDS)}
    if trace_games != want_games:
        raise ValueError("trace game coverage does not match preregistered panel")
    if any(r.get("experiment_id") != "M-375-observation" for r in rows):
        raise ValueError("trace experiment identity mismatch")


def selected_roots(rows: list[dict]) -> list[dict]:
    by_game: dict[tuple[int, int], list[dict]] = {}
    for row in rows:
        if row.get("agent_id") == "search" and "acting_rack_before" in row:
            key = (int(row["seed"]), int(row["game_index"]))
            by_game.setdefault(key, []).append(row)
    roots = []
    for game_rows in by_game.values():
        for row in _with_zero_streaks(game_rows):
            rack_sizes = row.get("rack_sizes_before", [])
            if (1 <= int(row.get("bag_count_before", -1)) <= 20 and len(rack_sizes) == 2
                    and sum(map(int, rack_sizes)) in (7, 8)):
                roots.append(row)
    roots.sort(key=lambda r: (int(r["seed"]), int(r["game_index"]), int(r["turn_index"])))
    # One earliest qualifying state per game is the preregistered cluster rule.
    selected = {}
    for row in roots:
        selected.setdefault((int(row["seed"]), int(row["game_index"])), row)
    return list(selected.values())


def analyze_root(row: dict, lexicon, cap_seconds: float = 120.0) -> dict:
    started = time.perf_counter()
    board = _board(row["board_before"])
    rack = _rack(row["acting_rack_before"])
    player = int(row["player"])
    opponent_size = int(row["rack_sizes_before"][1-player])
    unseen = _public_unseen(row["board_before"], rack)
    bag_count = int(row["bag_count_before"])
    if bag_count <= 0 or sum(unseen.values()) != opponent_size + bag_count:
        raise ValueError("bag-positive root unseen multiset must equal opponent rack plus bag")
    view = PublicView(
        board=board, rack=rack, unseen=unseen, opponent_rack_size=opponent_size,
        bag_count=bag_count, scores=tuple(row["scores_before"]), player=player,
        lexicon=lexicon, endgame_mode="wespa_double",
        consecutive_zeros=int(row["consecutive_zeros_before"]),
    )
    py_plays = generate_plays(board, rack, lexicon)
    candidates = native_rank_search_candidates(view, candidates=12, candidate_pool="equity_score_union")[:12]
    python_candidates = _rank_search_candidates(
        py_plays, view, candidates=12, candidate_pool="equity_score_union"
    )[:12]
    py_keys = [_placements_key(move) for move in py_plays]
    cand_keys = [_placements_key(move) for move in candidates]
    python_keys = [_placements_key(move) for move in python_candidates]
    if cand_keys != python_keys:
        raise ValueError("Rust/Python candidate ordering parity failed")
    if len(cand_keys) < 2:
        return {"seed": int(row["seed"]), "game_index": int(row["game_index"]),
                "turn_index": int(row["turn_index"]), "complete": False,
                "failure": "fewer_than_two_legal_candidates", "candidate_count": len(cand_keys)}
    if len(set(cand_keys)) != len(cand_keys) or any(key not in set(py_keys) for key in cand_keys):
        raise ValueError("candidate legality/uniqueness validation failed")

    unseen_tokens = [token for token, count in sorted(unseen.items()) for _ in range(count)]
    root_seed = int.from_bytes(hashlib.sha256(
        f"M374:{row['seed']}:{row['game_index']}:{row['turn_index']}".encode("ascii")
    ).digest()[:8], "little")
    rng = random.Random(root_seed)
    worlds = [rng.sample(unseen_tokens, opponent_size) for _ in range(WORLD_COUNT)]
    world_digests = [hashlib.sha256("".join(world).encode("ascii")).hexdigest() for world in worlds]
    unique_worlds = len({tuple(sorted(world)) for world in worlds})
    if unique_worlds < 8:
        return {"seed": int(row["seed"]), "game_index": int(row["game_index"]),
                "turn_index": int(row["turn_index"]), "complete": False,
                "failure": "fewer_than_eight_distinct_opponent_racks",
                "distinct_opponent_rack_multisets": unique_worlds}
    values = [[] for _ in candidates]
    eval_ms = []
    for world_index, world in enumerate(worlds):
        if time.perf_counter() - started > cap_seconds:
            raise TimeoutError("per-root 120-second diagnostic cap exceeded")
        for candidate_index, move in enumerate(candidates):
            call_started = time.perf_counter()
            value = native_diagnostic_depth2_trial_value(
                view, move, world, seed=root_seed + world_index
            )
            values[candidate_index].append(float(value))
            eval_ms.append((time.perf_counter() - call_started) * 1000.0)

    matrix = np.asarray(values, dtype=float)
    candidate_count = len(candidates)
    if matrix.shape != (candidate_count, WORLD_COUNT) or not np.isfinite(matrix).all():
        raise ValueError("paired candidate/world value matrix is incomplete or nonfinite")
    cov = np.cov(matrix, ddof=1)
    var = np.var(matrix, axis=1, ddof=1)
    pair_rows = []
    for i in range(candidate_count):
        for j in range(i+1, candidate_count):
            var_difference = float(np.var(matrix[i]-matrix[j], ddof=1))
            independent_variance = float(var[i]+var[j])
            pair_rows.append({
                "i": i, "j": j,
                "covariance": float(cov[i, j]),
                "correlation": float(cov[i, j]/math.sqrt(var[i]*var[j])) if var[i] > 0 and var[j] > 0 else None,
                "paired_difference_variance": var_difference,
                "independent_arm_variance_sum": independent_variance,
                "paired_to_independent_variance_ratio": var_difference/independent_variance if independent_variance > 0 else None,
                "mean_difference_i_minus_j": float(matrix[i].mean()-matrix[j].mean()),
            })
    return {
        "seed": int(row["seed"]), "game_index": int(row["game_index"]),
        "turn_index": int(row["turn_index"]), "bag_count": bag_count,
        "complete": True, "candidate_count": candidate_count,
        "distinct_opponent_rack_multisets": unique_worlds,
        "combined_rack_tiles": sum(map(int, row["rack_sizes_before"])),
        "opponent_rack_size": opponent_size,
        "candidates": [{"index": i, "placements": [list(p) for p in cand_keys[i]],
                        "world_values": values[i], "mean": float(matrix[i].mean()),
                        "variance": float(var[i]), "minimum": float(matrix[i].min()),
                        "maximum": float(matrix[i].max())} for i in range(candidate_count)],
        "world_racks": worlds, "world_digests": world_digests,
        "candidate_pairs": pair_rows,
        "fraction_positive_covariance": float(np.mean([p["covariance"] > 0 for p in pair_rows])),
        "fraction_variance_ratio_below_one": float(np.mean([
            p["paired_to_independent_variance_ratio"] is not None
            and p["paired_to_independent_variance_ratio"] < 1 for p in pair_rows
        ])),
        "mean_paired_to_independent_variance_ratio": (float(np.mean([
            p["paired_to_independent_variance_ratio"] for p in pair_rows
            if p["paired_to_independent_variance_ratio"] is not None
        ])) if any(p["paired_to_independent_variance_ratio"] is not None for p in pair_rows) else None),
        "observed_return_min": float(matrix.min()), "observed_return_max": float(matrix.max()),
        "observed_return_span": float(matrix.max()-matrix.min()),
        "observed_paired_difference_span": float(max(
            np.ptp(matrix[i]-matrix[j]) for i in range(candidate_count) for j in range(i+1,candidate_count)
        )),
        "evaluations": int(matrix.size),
        "evaluation_ms_p50": float(np.quantile(eval_ms, .5)),
        "evaluation_ms_p95": float(np.quantile(eval_ms, .95)),
        "elapsed_seconds": time.perf_counter()-started,
    }


def run(panel_path: Path, trace_path: Path, integrity_path: Path, output_path: Path,
        lexicon_path: str | None = None) -> dict:
    panel = json.loads(panel_path.read_text(encoding="utf-8"))
    integrity = json.loads(integrity_path.read_text(encoding="utf-8"))
    rows = [json.loads(line) for line in trace_path.read_text(encoding="utf-8").splitlines() if line]
    validate_inputs(panel, integrity, rows)
    roots = selected_roots(rows)
    if len(roots) < 8:
        raise ValueError(f"only {len(roots)} eligible roots; preregistered minimum is 8")
    lexicon = get_cached_lexicon(lexicon_path or str(default_lexicon_path()))
    analyses = [analyze_root(row, lexicon) for row in roots]
    complete = [a for a in analyses if a.get("complete")]
    if len(complete) < 8:
        raise ValueError(f"only {len(complete)} complete candidate roots; preregistered minimum is 8")
    root_metrics = np.array([a["fraction_variance_ratio_below_one"] for a in complete])
    rng = np.random.default_rng(3750001)
    bootstrap = np.median(rng.choice(root_metrics, size=(10_000, len(root_metrics)), replace=True), axis=1)
    report = {
        "schema_version": 1, "experiment_id": "M-375",
        "seed_block": list(EXPECTED_SEEDS), "worlds_per_root": WORLD_COUNT,
        "selected_roots": len(analyses), "complete_roots": len(complete),
        "pair_variance_saving_fraction_median": float(np.median(root_metrics)),
        "pair_variance_saving_fraction_median_root_bootstrap_95": [
            float(np.quantile(bootstrap, .025)), float(np.quantile(bootstrap, .975))
        ],
        "rng_seed": 3750001,
        "input_sha256": {"panel": sha256(panel_path), "trace": sha256(trace_path),
                         "integrity": sha256(integrity_path)},
        "positions": analyses,
        "interpretation_limit": "Descriptive paired-return covariance and empirical range; no certified payoff bound, confidence-sequence claim, or strength inference.",
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(report, indent=2)+"\n", encoding="utf-8")
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--panel", type=Path, required=True)
    parser.add_argument("--trace", type=Path, required=True)
    parser.add_argument("--integrity", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--lexicon")
    args = parser.parse_args()
    result = run(args.panel, args.trace, args.integrity, args.output, args.lexicon)
    print(json.dumps({k: v for k, v in result.items() if k != "positions"}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
