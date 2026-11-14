"""M-368 full-list depth-one screen followed by top-eight deepening."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import random
import statistics
import sys
import tempfile
import time
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import scrabble_native
from scrabble_engine.endgame import game_from_public_view
from scrabble_engine.game import PublicView
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import Move, generate_plays, pass_move, tie_key
from scrabble_engine.native_bridge import (
    _ensure_trie,
    _normalize_rng_state,
    pack_board_cells,
)
from scripts.m310_candidate_audit import (
    _actual_key,
    _board,
    _placements_key,
    _public_unseen,
    _rack,
)
from scripts.m360_pooled_empty_bag_exact_oracle_audit import _sha
from scripts.m363_independent_endgame_salvage import (
    _exact_with_timeout,
    _native_key,
)

MIN_TILES, MAX_TILES = 7, 8
PER_CONTROL_ACTION_MS = 250
MAX_SHARED_BUDGET_MS = 2250
BOOTSTRAP_SEED = 3680001
MIN_PAIRED = 8
EXACT_SOLVE_TIMEOUT_SECONDS = 60


def _action_key(move: Move) -> tuple[str, tuple[tuple[int, int, str, bool], ...]]:
    return move.direction, _placements_key(move)


def _bootstrap_ci(values_by_game: dict[tuple[int, int], list[float]], reps: int = 10000):
    groups = sorted(values_by_game)
    if len(groups) < 2:
        return None
    rng = random.Random(BOOTSTRAP_SEED)
    means = []
    for _ in range(reps):
        sample_groups = [rng.choice(groups) for _ in groups]
        sample = [value for group in sample_groups for value in values_by_game[group]]
        means.append(statistics.mean(sample))
    means.sort()
    return [means[int(0.025 * reps)], means[min(reps - 1, int(0.975 * reps))]]


def _validate_collection(panel: dict, integrity: dict, rows: list[dict]) -> dict:
    if panel.get("games") != 40 or panel.get("truncated_games", 0) != 0:
        raise ValueError("M-368 panel must contain all 40 untruncated games")
    if panel.get("opponent_bot") != "macondo-simming":
        raise ValueError("panel opponent is not the preregistered macondo-simming")
    if not integrity.get("integrity_pass"):
        raise ValueError("M-310 integrity audit did not pass")
    audit_summary = integrity.get("summary", {})
    if audit_summary.get("completed_valid_games") != 40 or audit_summary.get("privacy_violations"):
        raise ValueError("M-310 audit does not certify all 40 games and privacy")

    search_seat_by_game: dict[tuple[int, int], int] = {}
    eligible = []
    macondo_rows = 0
    for row in rows:
        agent = row.get("agent_id")
        if agent not in {"search", "macondo-simming"}:
            raise ValueError(f"unexpected agent id in M-368 trace: {agent!r}")
        game_key = (int(row["seed"]), int(row["game_index"]))
        search_seat = int(row["search_seat"])
        if search_seat not in (0, 1):
            raise ValueError(f"invalid search_seat in trace row: {game_key}")
        previous = search_seat_by_game.setdefault(game_key, search_seat)
        if previous != search_seat:
            raise ValueError(f"search seat changed within game: {game_key}")
        if agent == "search":
            if int(row["player"]) != search_seat:
                raise ValueError(f"search row player/seat mismatch: {game_key}")
        else:
            macondo_rows += 1
            if int(row["player"]) != 1 - search_seat:
                raise ValueError(f"Macondo row player/seat mismatch: {game_key}")
        if agent != "search" or "acting_rack_before" not in row:
            continue
        if int(row["bag_count_before"]) != 0:
            continue
        rack = _rack(row["acting_rack_before"])
        opponent_size = int(row["rack_sizes_before"][1 - int(row["player"])])
        tile_total = len(rack) + opponent_size
        if tile_total not in (MIN_TILES, MAX_TILES):
            continue
        unseen = _public_unseen(row["board_before"], rack)
        if sum(unseen.values()) != opponent_size:
            raise ValueError(f"unseen multiset mismatch: {game_key}, turn {row['turn_index']}")
        eligible.append(row)

    if macondo_rows == 0:
        raise ValueError("trace has no macondo-simming rows")
    eligible.sort(key=lambda r: (int(r["seed"]), int(r["game_index"]), int(r["turn_index"])))
    if len(eligible) < MIN_PAIRED:
        raise ValueError(f"only {len(eligible)} eligible positions; minimum is {MIN_PAIRED}")
    return {
        "macondo_trace_rows": macondo_rows,
        "trace_games": len(search_seat_by_game),
        "eligible_positions": len(eligible),
        "eligible_by_tiles": dict(Counter(
            str(len(_rack(r["acting_rack_before"])) +
                int(r["rack_sizes_before"][1 - int(r["player"])])) for r in eligible
        )),
    }, eligible


def _make_game(row: dict, lexicon):
    rack = _rack(row["acting_rack_before"])
    opponent_size = int(row["rack_sizes_before"][1 - int(row["player"])])
    unseen = _public_unseen(row["board_before"], rack)
    view = PublicView(
        board=_board(row["board_before"]),
        rack=rack,
        unseen=unseen,
        opponent_rack_size=opponent_size,
        bag_count=0,
        scores=tuple(row["scores_before"]),
        player=int(row["player"]),
        lexicon=lexicon,
        endgame_mode="wespa_double",
        consecutive_zeros=int(row.get("consecutive_zeros_before", 0)),
    )
    return game_from_public_view(view), rack, opponent_size


def _root_arm(game, moves: list[Move], budget_ms: int, *, broad_screen: bool = False) -> dict:
    move_by_native = {_native_key(move)[0:1] + (tuple(_native_key(move)[1]),): move for move in moves}
    native_keys = [_native_key(move) for move in moves]
    if len(move_by_native) != len(moves):
        raise ValueError("native candidate identity collision")
    rng_state = _normalize_rng_state(game.to_dict()["rng_state"])
    started = time.perf_counter()
    evaluator = (scrabble_native.evaluate_bounded_peg_endgame_root_candidates_broad_screen
                 if broad_screen else scrabble_native.evaluate_bounded_peg_endgame_root_candidates)
    call_args = (
            game.endgame_mode,
            game.turn,
            (game.scores[0], game.scores[1]),
            game.consecutive_zeros,
            game.over,
            [tile.token() for tile in game.racks[0]],
            [tile.token() for tile in game.racks[1]],
            [tile.token() for tile in game.bag],
            pack_board_cells(game.board),
            rng_state,
            native_keys,
            budget_ms,
    )
    if broad_screen:
        result = evaluator(*call_args, 8, 4)
    else:
        result = evaluator(*call_args, 4)
    valid, selected_native, root_value, depth, nodes, elapsed_ms = result
    wall_ms = (time.perf_counter() - started) * 1000.0
    if not all(valid):
        raise ValueError("shared-root candidate legality mismatch")
    selected = None
    if selected_native is not None:
        key = (bool(selected_native[0]), tuple(tuple(p) for p in selected_native[1]))
        selected = move_by_native.get(key)
        if selected is None:
            raise ValueError("shared-root search selected an unknown candidate")
    if selected is None and moves:
        selected = moves[0]
        fallback = True
    else:
        fallback = False
    return {
        "selected": selected,
        "fallback": fallback,
        "root_value": int(root_value) if root_value is not None else None,
        "depth": int(depth),
        "nodes": int(nodes),
        "reported_elapsed_ms": float(elapsed_ms),
        "wall_ms": wall_ms,
    }


def run(trace_path: Path, panel_path: Path, integrity_path: Path,
        output_path: Path, lexicon_path: str, wall_cap_seconds: float) -> dict:
    started = time.perf_counter()
    panel = json.loads(panel_path.read_text(encoding="utf-8"))
    integrity = json.loads(integrity_path.read_text(encoding="utf-8"))
    trace_rows = [json.loads(line) for line in trace_path.read_text(encoding="utf-8").splitlines()
                  if line.strip()]
    collection_checks, eligible = _validate_collection(panel, integrity, trace_rows)
    lexicon = get_cached_lexicon(lexicon_path)
    _ensure_trie(lexicon)
    results = []
    exact_calls = 0
    exact_errors = Counter()

    with tempfile.TemporaryDirectory(prefix="m368_exact_") as tmp:
        temp_dir = Path(tmp)
        for index, row in enumerate(eligible, start=1):
            if time.perf_counter() - started >= wall_cap_seconds:
                raise TimeoutError("M-368 two-hour offline analysis cap reached")
            game, rack, opponent_size = _make_game(row, lexicon)
            legal = generate_plays(game.board, rack, lexicon)
            actual_key = _actual_key(row)
            actual = next((m for m in legal if _placements_key(m) == actual_key), None)
            if not legal:
                if row.get("move_kind") != "pass" or row.get("move_notation") != "PASS":
                    raise ValueError("no-play position does not record the observed forced pass")
                passed = pass_move()
                root, root_error, root_seconds = _exact_with_timeout(
                    game, None, lexicon_path, temp_dir, f"{index}_forced_pass_root"
                )
                exact_calls += 1
                if root_error:
                    exact_errors[root_error.split(":", 1)[0]] += 1
                root_value = int(root["value"]) if root is not None else None
                pass_label = {
                    "action_key": ["PASS", []],
                    "exact_value": root_value,
                    "regret": 0 if root_value is not None else None,
                    "fallback": True,
                }
                results.append({
                    "seed": int(row["seed"]),
                    "game_index": int(row["game_index"]),
                    "turn_index": int(row["turn_index"]),
                    "rack_tile_total": len(rack) + opponent_size,
                    "legal_count": 0,
                    "control_candidate_count": 1,
                    "matched_budget_ms": PER_CONTROL_ACTION_MS,
                    "top8_exact_best_coverage": None,
                    "full_list_exact_best_coverage": None,
                    "control_depth": 0,
                    "treatment_depth": 0,
                    "control_nodes": 0,
                    "treatment_nodes": 0,
                    "control_wall_ms": 0.0,
                    "treatment_wall_ms": 0.0,
                    "root_exact_value": root_value,
                    "root_exact_error": root_error,
                    "root_exact_seconds": root_seconds,
                    "selected": {"control": pass_label, "treatment": pass_label},
                    "selected_score_rank": {"control": None, "treatment": None},
                    "forced_pass_only": True,
                    "selected_exact_errors": {},
                })
                print(f"M-368 {index}/{len(eligible)} tiles={len(rack)+opponent_size} "
                      "legal=0 forced-pass", flush=True)
                continue
            if actual is None or actual.score != int(row["move_score"]):
                raise ValueError("observed action failed legal identity/score validation")
            ranked = sorted(legal, key=lambda m: (-m.score, tie_key(m)))
            control_map = {_action_key(m): m for m in ranked[:8]}
            control_map.setdefault(_action_key(actual), actual)
            control_moves = list(control_map.values())
            budget_ms = min(len(control_moves) * PER_CONTROL_ACTION_MS, MAX_SHARED_BUDGET_MS)

            control = _root_arm(game, control_moves, budget_ms)
            treatment = _root_arm(game, ranked, budget_ms, broad_screen=True)

            root, root_error, root_seconds = _exact_with_timeout(
                game, None, lexicon_path, temp_dir, f"{index}_root"
            )
            exact_calls += 1
            if root_error:
                exact_errors[root_error.split(":", 1)[0]] += 1
            exact_best = None
            if root is not None:
                exact_best = root.get("best_action")

            selected_exact: dict[tuple, dict | None] = {}
            selected_errors = {}
            for label, arm in (("control", control), ("treatment", treatment)):
                move = arm["selected"]
                if move is None:
                    selected_exact[_action_key(actual)] = None
                    continue
                key = _action_key(move)
                if key not in selected_exact:
                    forced, error, seconds = _exact_with_timeout(
                        game, move, lexicon_path, temp_dir, f"{index}_{label}_forced"
                    )
                    exact_calls += 1
                    selected_exact[key] = forced
                    if error:
                        exact_errors[error.split(":", 1)[0]] += 1
                        selected_errors[label] = {"error": error, "seconds": seconds}

            root_value = int(root["value"]) if root is not None else None
            labels = {}
            for label, arm in (("control", control), ("treatment", treatment)):
                move = arm["selected"]
                forced = selected_exact.get(_action_key(move)) if move else None
                value = int(forced["value"]) if forced is not None else None
                if root_value is not None and value is not None and value > root_value:
                    raise ValueError("forced action exceeds exact root value")
                labels[label] = {
                    "action_key": ([move.direction, [list(x) for x in _placements_key(move)]]
                                   if move else None),
                    "exact_value": value,
                    "regret": root_value - value if root_value is not None and value is not None else None,
                    "fallback": arm["fallback"],
                }

            root_best_key = None
            if exact_best:
                root_best_key = (str(exact_best[0]), tuple(tuple(p) for p in exact_best[1]))
            top8_keys = {_action_key(m) for m in ranked[:8]}
            full_keys = {_action_key(m) for m in ranked}
            score_rank = {_action_key(move): rank for rank, move in enumerate(ranked, start=1)}
            exact_best_top8 = root_best_key in top8_keys if root_best_key else None
            exact_best_full = root_best_key in full_keys if root_best_key else None
            results.append({
                "seed": int(row["seed"]),
                "game_index": int(row["game_index"]),
                "turn_index": int(row["turn_index"]),
                "rack_tile_total": len(rack) + opponent_size,
                "legal_count": len(legal),
                "control_candidate_count": len(control_moves),
                "matched_budget_ms": budget_ms,
                "top8_exact_best_coverage": exact_best_top8,
                "full_list_exact_best_coverage": exact_best_full,
                "control_depth": control["depth"],
                "treatment_depth": treatment["depth"],
                "control_nodes": control["nodes"],
                "treatment_nodes": treatment["nodes"],
                "control_wall_ms": control["wall_ms"],
                "treatment_wall_ms": treatment["wall_ms"],
                "root_exact_value": root_value,
                "root_exact_error": root_error,
                "root_exact_seconds": root_seconds,
                "selected": labels,
                "forced_pass_only": False,
                "selected_score_rank": {
                    label: score_rank.get(_action_key(arm["selected"])) if arm["selected"] else None
                    for label, arm in (("control", control), ("treatment", treatment))
                },
                "selected_exact_errors": selected_errors,
            })
            print(f"M-368 {index}/{len(eligible)} tiles={len(rack)+opponent_size} "
                  f"legal={len(legal)} budget={budget_ms}ms depth="
                  f"{control['depth']}/{treatment['depth']}", flush=True)

    paired = [r for r in results if r["selected"]["control"]["regret"] is not None
              and r["selected"]["treatment"]["regret"] is not None]
    differences = [r["selected"]["treatment"]["regret"] - r["selected"]["control"]["regret"]
                   for r in paired]
    by_game: dict[tuple[int, int], list[float]] = defaultdict(list)
    for row, difference in zip(paired, differences, strict=True):
        by_game[(row["seed"], row["game_index"])].append(float(difference))
    ci = _bootstrap_ci(by_game)
    treatment_walls = [r["treatment_wall_ms"] for r in results]
    budgets = [r["matched_budget_ms"] for r in results]
    p95_index = max(0, math.ceil(0.95 * len(treatment_walls)) - 1)
    treatment_p95 = sorted(treatment_walls)[p95_index]
    relative_overruns = sorted(wall / budget if budget else math.inf
                               for wall, budget in zip(treatment_walls, budgets, strict=True))
    p95_overrun_ratio = relative_overruns[p95_index]
    budget_p95 = sorted(budgets)[p95_index]
    treatment_regrets = [r["selected"]["treatment"]["regret"] for r in paired]
    control_regrets = [r["selected"]["control"]["regret"] for r in paired]
    strata = {}
    for tile_total in (7, 8):
        tile_rows = [r for r in results if r["rack_tile_total"] == tile_total]
        tile_paired = [r for r in tile_rows
                       if r["selected"]["control"]["regret"] is not None
                       and r["selected"]["treatment"]["regret"] is not None]
        tile_differences = [r["selected"]["treatment"]["regret"] -
                            r["selected"]["control"]["regret"] for r in tile_paired]
        strata[str(tile_total)] = {
            "positions": len(tile_rows),
            "paired_evaluable": len(tile_paired),
            "mean_control_regret": statistics.mean(
                r["selected"]["control"]["regret"] for r in tile_paired
            ) if tile_paired else None,
            "mean_treatment_regret": statistics.mean(
                r["selected"]["treatment"]["regret"] for r in tile_paired
            ) if tile_paired else None,
            "mean_treatment_minus_control_regret": (
                statistics.mean(tile_differences) if tile_differences else None
            ),
            "top8_exact_best_coverage": statistics.mean(
                [r["top8_exact_best_coverage"] for r in tile_rows
                 if r["top8_exact_best_coverage"] is not None]
            ) if any(r["top8_exact_best_coverage"] is not None for r in tile_rows) else None,
        }
    iteration_fraction = (sum(r["treatment_depth"] >= 1 for r in results) / len(results)
                          if results else 0.0)
    gate = {
        "at_least_8_paired": len(paired) >= MIN_PAIRED,
        "treatment_iteration_completion_at_least_90pct": iteration_fraction >= 0.90,
        "mean_regret_improvement_at_least_2": bool(differences) and statistics.mean(differences) <= -2.0,
        "cluster_ci_upper_below_zero": ci is not None and ci[1] < 0.0,
        "p95_wall_within_110pct_budget": p95_overrun_ratio <= 1.10,
    }
    report = {
        "schema_version": 1,
        "experiment_id": "M-368",
        "complete": True,
        "purpose": "fresh diagnostic of full-list depth-one screening followed by top-eight deepening at matched clock; no strength claim",
        "collection_checks": collection_checks,
        "input_sha256": {
            "trace": _sha(trace_path),
            "panel": _sha(panel_path),
            "integrity": _sha(integrity_path),
            "script": _sha(Path(__file__)),
        },
        "candidate_policy": "control: top-eight plus observed; treatment: score-ordered all-legal depth-one screen, then top eight by screen value",
        "max_depth": 4,
        "per_control_action_budget_ms": PER_CONTROL_ACTION_MS,
        "max_shared_budget_ms": MAX_SHARED_BUDGET_MS,
        "minimum_paired_positions": MIN_PAIRED,
        "bootstrap_seed": BOOTSTRAP_SEED,
        "eligible_positions": len(eligible),
        "eligible_by_tiles": dict(Counter(str(r["rack_tile_total"]) for r in results)),
        "results_by_tile_total": strata,
        "paired_evaluable_positions": len(paired),
        "mean_control_regret": statistics.mean(control_regrets) if control_regrets else None,
        "mean_treatment_regret": statistics.mean(treatment_regrets) if treatment_regrets else None,
        "mean_paired_treatment_minus_control_regret": statistics.mean(differences) if differences else None,
        "game_cluster_bootstrap_95_ci": ci,
        "treatment_iteration_completion_fraction": iteration_fraction,
        "treatment_depth_counts": dict(Counter(str(r["treatment_depth"]) for r in results)),
        "control_depth_counts": dict(Counter(str(r["control_depth"]) for r in results)),
        "mean_top8_exact_best_coverage": statistics.mean(
            [r["top8_exact_best_coverage"] for r in results
             if r["top8_exact_best_coverage"] is not None]
        ) if any(r["top8_exact_best_coverage"] is not None for r in results) else None,
        "mean_full_exact_best_coverage": statistics.mean(
            [r["full_list_exact_best_coverage"] for r in results
             if r["full_list_exact_best_coverage"] is not None]
        ) if any(r["full_list_exact_best_coverage"] is not None for r in results) else None,
        "treatment_p95_wall_ms": treatment_p95,
        "treatment_p95_wall_to_budget_ratio": p95_overrun_ratio,
        "p95_matched_budget_ms": budget_p95,
        "exact_calls": exact_calls,
        "exact_errors": dict(exact_errors),
        "continuation_gate": gate,
        "gate_pass": all(gate.values()),
        "wall_seconds": time.perf_counter() - started,
        "positions": results,
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trace", type=Path, required=True)
    parser.add_argument("--panel", type=Path, required=True)
    parser.add_argument("--integrity", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--wall-cap-seconds", type=float, default=7200)
    parser.add_argument("--lexicon", default=str(default_lexicon_path()))
    args = parser.parse_args()
    report = run(args.trace, args.panel, args.integrity, args.output,
                 args.lexicon, args.wall_cap_seconds)
    print(json.dumps({k: v for k, v in report.items() if k != "positions"}, indent=2))


if __name__ == "__main__":
    main()
