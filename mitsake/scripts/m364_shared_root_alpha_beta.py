"""M-364 matched-compute development comparison on pooled M-360 states."""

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
from scrabble_engine.game import Game, PublicView
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import Move, generate_plays, tie_key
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
from scripts.m363_independent_endgame_salvage import _exact_with_timeout, _native_key, _run_arm

BOOTSTRAP_SEED = 3640001
PER_ACTION_MS = 250
EXPECTED_SOURCE_SHA256 = "4ac3f2da0e9f27a18ffd93bc1167c8fac90d005a80f6ea3ee96fa0aa8c86e265"
EXPECTED_TRACE_SHA256 = {
    "M352": "4b9aee48b27f631e9f9f839a754b5fdf3096ec47714d7a8a1233549d6962dc2f",
    "M357": "007e5158d41034020cbb8c9341b80e0e6f226c46219c5d532e206aaee989085a",
}


def _action_key(move: Move) -> tuple[str, tuple[tuple[int, int, str, bool], ...]]:
    return move.direction, _placements_key(move)


def _native_root_key(move: Move) -> tuple[bool, list[tuple[int, int, int, bool]]]:
    return _native_key(move)


def _bootstrap(values_by_game: dict[tuple[str, int], list[float]], reps: int = 10000):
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


def run(source_path: Path, trace_paths: dict[str, Path], output_path: Path,
        lexicon_path: str, wall_cap_seconds: float) -> dict:
    if _sha(source_path) != EXPECTED_SOURCE_SHA256:
        raise ValueError("M-360 source JSON differs from frozen development artifact")
    source = json.loads(source_path.read_text(encoding="utf-8"))
    if not source.get("complete") or len(source.get("position_rows", [])) != 12:
        raise ValueError("M-360 must be the complete 12-position development cohort")
    trace_rows = {}
    trace_hashes = {}
    for cohort, path in trace_paths.items():
        trace_hashes[cohort] = _sha(path)
        if trace_hashes[cohort] != EXPECTED_TRACE_SHA256[cohort]:
            raise ValueError(f"{cohort} trace differs from its frozen M-360 input")
        with path.open("r", encoding="utf-8") as handle:
            for line in handle:
                if not line.strip():
                    continue
                row = json.loads(line)
                if row.get("agent_id") == "search" and "acting_rack_before" in row:
                    key = (int(row["seed"]), int(row["game_index"]), int(row["turn_index"]))
                    trace_rows[(cohort, *key)] = row

    lexicon = get_cached_lexicon(lexicon_path)
    _ensure_trie(lexicon)
    results = []
    started = time.perf_counter()
    exact_calls = 0
    with tempfile.TemporaryDirectory(prefix="m364_exact_") as tmp:
        temp_dir = Path(tmp)
        for index, oracle in enumerate(source["position_rows"], start=1):
            if time.perf_counter() - started >= wall_cap_seconds:
                raise TimeoutError("M-364 two-hour analysis cap reached")
            cohort = str(oracle["cohort"])
            trace_key = (cohort, int(oracle["seed"]), int(oracle["game_index"]), int(oracle["turn_index"]))
            row = trace_rows.get(trace_key)
            if row is None:
                raise ValueError(f"missing frozen M-360 trace row: {trace_key}")
            rack = _rack(row["acting_rack_before"])
            opponent_size = int(row["rack_sizes_before"][1 - int(row["player"])])
            unseen = _public_unseen(row["board_before"], rack)
            if sum(unseen.values()) != opponent_size:
                raise ValueError(f"public unseen multiset mismatch: {trace_key}")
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
            game = game_from_public_view(view)
            legal = generate_plays(game.board, rack, lexicon)
            actual_key = _actual_key(row)
            actual = next((m for m in legal if _placements_key(m) == actual_key), None)
            if actual is None or actual.score != int(row["move_score"]):
                raise ValueError(f"observed action identity/score mismatch: {trace_key}")
            ranked = sorted(legal, key=lambda m: (-m.score, tie_key(m)))
            candidates_by_key = {_action_key(m): m for m in ranked[:8]}
            candidates_by_key.setdefault(_action_key(actual), actual)
            moves = list(candidates_by_key.values())
            move_by_native = {
                (_native_root_key(m)[0], tuple(_native_root_key(m)[1])): m for m in moves
            }
            native_keys = [_native_root_key(m) for m in moves]
            if len(move_by_native) != len(moves):
                raise ValueError(f"candidate native identity collision: {trace_key}")

            exact_best_placements = tuple(tuple(x) for x in oracle["exact_best_move_key"])
            top8_has_exact_best = any(_placements_key(m) == exact_best_placements for m in ranked[:8])
            control_started = time.perf_counter()
            control = _run_arm(game, moves, preserve=False)
            control_wall_ms = (time.perf_counter() - control_started) * 1000.0
            salvage_started = time.perf_counter()
            salvage = _run_arm(game, moves, preserve=True)
            salvage_wall_ms = (time.perf_counter() - salvage_started) * 1000.0

            rng_state = _normalize_rng_state(game.to_dict()["rng_state"])
            shared_budget_ms = len(moves) * PER_ACTION_MS
            shared_started = time.perf_counter()
            valid, selected_native, root_value, depth, nodes, elapsed_ms = (
                scrabble_native.evaluate_bounded_peg_endgame_root_candidates(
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
                    shared_budget_ms,
                    4,
                )
            )
            shared_wall_ms = (time.perf_counter() - shared_started) * 1000.0
            if not all(valid):
                raise ValueError(f"shared-root candidate legality mismatch: {trace_key}")
            if selected_native is None:
                shared_move = None
            else:
                selected_key = (bool(selected_native[0]), tuple(tuple(p) for p in selected_native[1]))
                shared_move = move_by_native.get(selected_key)
                if shared_move is None:
                    raise ValueError(f"shared-root selected an unknown action: {trace_key}")

            selected = {
                "observed": actual,
                "immediate_score": ranked[0] if ranked else None,
                "control": control["selected"],
                "salvage": salvage["selected"],
                "shared_root": shared_move,
            }
            unique_actions = {}
            for move in selected.values():
                if move is not None:
                    unique_actions.setdefault(_action_key(move), move)
            exact_values = {}
            exact_errors = []
            for action_index, (key, move) in enumerate(unique_actions.items(), start=1):
                forced, error, seconds = _exact_with_timeout(
                    game, move, lexicon_path, temp_dir, f"{index}_forced_{action_index}"
                )
                exact_calls += 1
                if error:
                    exact_errors.append({"action_key": list(key[1]), "error": error,
                                         "seconds": seconds})
                    continue
                if int(oracle["exact_best_score_difference"]) < int(forced["value"]):
                    raise ValueError("M-360 exact root is below a forced-action value")
                exact_values[key] = {"value": int(forced["value"]), "nodes": int(forced["nodes"])}

            labels = {}
            root_value_exact = int(oracle["exact_best_score_difference"])
            for label, move in selected.items():
                value = exact_values.get(_action_key(move)) if move is not None else None
                labels[label] = {
                    "action_key": ([move.direction, [list(x) for x in _placements_key(move)]]
                                   if move is not None else None),
                    "exact_value": value["value"] if value else None,
                    "regret": root_value_exact - value["value"] if value else None,
                }
            results.append({
                "cohort": cohort,
                "key": [int(oracle["seed"]), int(oracle["game_index"]), int(oracle["turn_index"])],
                "rack_tile_total": int(oracle["rack_tile_total"]),
                "root_exact_value": root_value_exact,
                "candidate_count": len(moves),
                "candidate_top8_exact_best_coverage": top8_has_exact_best,
                "control_completed": sum(x["value"] is not None for x in control["actions"].values()),
                "salvage_completed": sum(x["value"] is not None for x in salvage["actions"].values()),
                "shared_completed_depth": int(depth),
                "shared_root_value_at_depth": int(root_value) if root_value is not None else None,
                "shared_nodes": int(nodes),
                "shared_budget_ms": shared_budget_ms,
                "control_wall_ms": control_wall_ms,
                "salvage_wall_ms": salvage_wall_ms,
                "shared_root_wall_ms": shared_wall_ms,
                "selected": labels,
                "exact_errors": exact_errors,
            })
            print(f"M-364 {index}/12 tiles={oracle['rack_tile_total']} depth={depth} "
                  f"budget={shared_budget_ms}ms shared={shared_wall_ms:.1f}ms", flush=True)

    paired = [r for r in results if r["selected"]["shared_root"]["regret"] is not None
              and r["selected"]["salvage"]["regret"] is not None]
    differences = [r["selected"]["shared_root"]["regret"] - r["selected"]["salvage"]["regret"]
                   for r in paired]
    by_game: dict[tuple[str, int], list[float]] = defaultdict(list)
    for row, difference in zip(paired, differences, strict=True):
        by_game[(row["cohort"], int(row["key"][1]))].append(float(difference))
    report = {
        "schema_version": 1,
        "experiment_id": "M-364",
        "complete": len(results) == 12,
        "purpose": "matched-compute shared-root alpha-beta development diagnostic; no strength claim",
        "source_sha256": _sha(source_path),
        "trace_sha256": trace_hashes,
        "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "candidate_policy": "top eight immediate-score legal plays plus observed play; no exact-best injection",
        "per_action_control_budget_ms": PER_ACTION_MS,
        "paired_positions": len(paired),
        "mean_paired_shared_minus_salvage_regret": statistics.mean(differences) if differences else None,
        "game_cluster_bootstrap_95_ci": _bootstrap(by_game),
        "mean_shared_regret": statistics.mean(r["selected"]["shared_root"]["regret"] for r in results
                                               if r["selected"]["shared_root"]["regret"] is not None),
        "mean_salvage_regret": statistics.mean(r["selected"]["salvage"]["regret"] for r in results
                                                if r["selected"]["salvage"]["regret"] is not None),
        "mean_control_regret": statistics.mean(r["selected"]["control"]["regret"] for r in results
                                                if r["selected"]["control"]["regret"] is not None),
        "shared_root_completed_iteration_fraction": sum(r["shared_completed_depth"] >= 1 for r in results) / len(results),
        "shared_root_depth_counts": dict(Counter(str(r["shared_completed_depth"]) for r in results)),
        "shared_root_p95_wall_ms": sorted(r["shared_root_wall_ms"] for r in results)[
            max(0, math.ceil(0.95 * len(results)) - 1)
        ],
        "exact_calls": exact_calls,
        "wall_seconds": time.perf_counter() - started,
        "positions": results,
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=ROOT.parent / "ai-vault-scrabble/AI_Vault/experiments/M-360_pooled_empty_bag_exact_oracle_audit.json")
    parser.add_argument("--trace352", type=Path, default=ROOT.parent / "ai-vault-scrabble/AI_Vault/experiments/traces/M-352_live_collection_replacement_20266279.jsonl")
    parser.add_argument("--trace357", type=Path, default=ROOT.parent / "ai-vault-scrabble/AI_Vault/experiments/traces/M-357_fresh_exposure_replication_20266299.jsonl")
    parser.add_argument("--output", type=Path, default=ROOT.parent / "ai-vault-scrabble/AI_Vault/experiments/M-364_shared_root_alpha_beta.json")
    parser.add_argument("--lexicon", default=str(default_lexicon_path()))
    parser.add_argument("--wall-cap-seconds", type=float, default=7200)
    args = parser.parse_args()
    report = run(args.source, {"M352": args.trace352, "M357": args.trace357},
                 args.output, args.lexicon, args.wall_cap_seconds)
    print(json.dumps({k: v for k, v in report.items() if k != "positions"}, indent=2))


if __name__ == "__main__":
    main()
