"""Independent exact-oracle comparison for M-363 empty-bag endgames."""

from __future__ import annotations

import argparse
import hashlib
import json
import random
import statistics
import subprocess
import sys
import tempfile
import time
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scrabble_engine.endgame import game_from_public_view
from scrabble_engine.game import Game, PublicView
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import Move, generate_plays, tie_key
from scrabble_engine.native_bridge import (
    _ensure_trie,
    _normalize_rng_state,
    native_solve_exact,
    pack_board_cells,
)
from scripts.m310_candidate_audit import _actual_key, _board, _placements_key, _public_unseen, _rack
from scripts.m309_live_loss_audit import k_is_valid_search_rack
from scripts.m360_pooled_empty_bag_exact_oracle_audit import _sha

EXPECTED_TRACE_SHA256 = "79f3639eb78eacb648f5c137f966b8a49e4c5db4d131a13941e6eb1a22d2fb1f"
EXPECTED_PANEL_SHA256 = "4d0be46cd68f2acd3d6357f3be0ff9815f520c8e80c24a6d9626ea8472a49b95"
EXPECTED_INTEGRITY_SHA256 = "6a71101c8702e3c20f3115f3549f135393e18b07810deae238235733733e2557"
MIN_TILES, MAX_TILES = 7, 8
PER_ACTION_BUDGET_MS = 250
EXACT_SOLVE_TIMEOUT_SECONDS = 60
BOOTSTRAP_SEED = 3630001


def _action_key(move: Move) -> tuple[str, tuple[tuple[int, int, str, bool], ...]]:
    return move.direction, _placements_key(move)


def _native_key(move: Move) -> tuple[bool, list[tuple[int, int, int, bool]]]:
    return move.direction == "H", sorted(
        (p.row, p.col, ord(p.letter) - ord("A"), p.is_blank) for p in move.placements
    )


def _state_key(row: dict) -> tuple[int, int, int]:
    return int(row["seed"]), int(row["game_index"]), int(row["turn_index"])


def _worker_exact(request: dict) -> dict:
    import scrabble_native  # noqa: F401

    lexicon = get_cached_lexicon(request["lexicon"])
    _ensure_trie(lexicon)
    game = Game.from_dict(request["game"], lexicon)
    descriptor = request.get("action")
    if descriptor is None:
        result = native_solve_exact(game, root_player=game.turn, max_rack_tiles=8)
        return {
            "value": int(result.score_diff),
            "nodes": int(result.nodes),
            "best_action": _action_key(result.move) if result.move else None,
        }
    direction = descriptor["direction"]
    placements = tuple(tuple(p) for p in descriptor["placements"])
    move = next(
        (
            candidate
            for candidate in generate_plays(game.board, game.racks[game.turn], lexicon)
            if candidate.direction == direction and _placements_key(candidate) == placements
        ),
        None,
    )
    if move is None:
        raise ValueError("forced-action descriptor is not a legal play")
    root_player = game.turn
    child = Game.from_dict(game.to_dict(), lexicon)
    child.apply(move)
    if child.over:
        value = child.scores[root_player] - child.scores[1 - root_player]
        return {"value": int(value), "nodes": 0, "best_action": None}
    result = native_solve_exact(child, root_player=child.turn, max_rack_tiles=8)
    return {
        "value": int(-result.score_diff),
        "nodes": int(result.nodes),
        "best_action": None,
    }


def _exact_with_timeout(game: Game, action: Move | None, lexicon_path: str,
                        temp_dir: Path, nonce: str) -> tuple[dict | None, str | None, float]:
    request_path = temp_dir / f"{nonce}_request.json"
    result_path = temp_dir / f"{nonce}_result.json"
    request = {"game": game.to_dict(), "lexicon": lexicon_path}
    if action is not None:
        request["action"] = {
            "direction": action.direction,
            "placements": [list(x) for x in _placements_key(action)],
        }
    request_path.write_text(json.dumps(request), encoding="utf-8")
    started = time.perf_counter()
    try:
        completed = subprocess.run(
            [sys.executable, str(Path(__file__).resolve()), "--exact-worker", str(request_path), str(result_path)],
            cwd=ROOT,
            capture_output=True,
            text=True,
            timeout=EXACT_SOLVE_TIMEOUT_SECONDS,
            check=False,
        )
    except subprocess.TimeoutExpired:
        return None, "exact_timeout_60s", time.perf_counter() - started
    elapsed = time.perf_counter() - started
    if completed.returncode != 0:
        return None, f"exact_worker_exit_{completed.returncode}: {completed.stderr[-1000:]}", elapsed
    return json.loads(result_path.read_text(encoding="utf-8")), None, elapsed


def _bootstrap_ci(values_by_game: dict[int, list[float]], *, reps: int = 10000) -> list[float] | None:
    groups = sorted(values_by_game)
    if len(groups) < 2:
        return None
    rng = random.Random(BOOTSTRAP_SEED)
    means = []
    for _ in range(reps):
        sampled = [rng.choice(groups) for _ in groups]
        sample = [value for game in sampled for value in values_by_game[game]]
        means.append(statistics.mean(sample))
    means.sort()
    return [means[int(0.025 * reps)], means[min(reps - 1, int(0.975 * reps))]]


def _candidate_moves(game: Game, row: dict, lexicon) -> tuple[list[Move], Move, list[Move]]:
    legal = generate_plays(game.board, game.racks[game.turn], lexicon)
    actual_key = _actual_key(row)
    actual = next((move for move in legal if _placements_key(move) == actual_key), None)
    if actual is None or actual.score != int(row["move_score"]):
        raise ValueError("observed move failed legal placement/score validation")
    ranked = sorted(legal, key=lambda move: (-move.score, tie_key(move)))
    top8 = ranked[:8]
    candidates: dict[tuple, Move] = {_action_key(move): move for move in top8}
    candidates.setdefault(_action_key(actual), actual)
    return list(candidates.values()), actual, ranked


def _run_arm(game: Game, moves: list[Move], *, preserve: bool) -> dict:
    import scrabble_native

    rng_state = _normalize_rng_state(game.to_dict()["rng_state"])
    rows = scrabble_native.evaluate_bounded_peg_endgame_actions(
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
        [_native_key(move) for move in moves],
        PER_ACTION_BUDGET_MS,
        preserve,
    )
    actions = {}
    for move, raw in zip(moves, rows, strict=True):
        legal, horizontal, placements, value, depth, nodes, elapsed_ms = raw
        if not legal:
            raise ValueError("native legal-action identity mismatch")
        if bool(horizontal) != (move.direction == "H"):
            raise ValueError("native orientation mismatch")
        actions[_action_key(move)] = {
            "value": int(value) if value is not None else None,
            "depth": int(depth),
            "nodes": int(nodes),
            "elapsed_ms": float(elapsed_ms),
        }
    usable = [move for move in moves if actions[_action_key(move)]["value"] is not None]
    if len(usable) < 2:
        selected = None
    else:
        selected = min(
            usable,
            key=lambda move: (
                -actions[_action_key(move)]["value"], -move.score, tie_key(move)
            ),
        )
    return {"actions": actions, "selected": selected}


def run(trace_path: Path, panel_path: Path, integrity_path: Path, output_path: Path,
        lexicon_path: str, wall_cap_seconds: float) -> dict:
    if _sha(trace_path) != EXPECTED_TRACE_SHA256:
        raise ValueError("M-363 trace hash differs from the frozen observation artifact")
    if _sha(panel_path) != EXPECTED_PANEL_SHA256:
        raise ValueError("M-363 panel hash differs from the frozen observation artifact")
    if _sha(integrity_path) != EXPECTED_INTEGRITY_SHA256:
        raise ValueError("M-363 integrity audit hash differs from the frozen passing audit")
    integrity = json.loads(integrity_path.read_text(encoding="utf-8"))
    if not integrity.get("integrity_pass"):
        raise ValueError("M-363 privacy/trace integrity audit did not pass")
    panel = json.loads(panel_path.read_text(encoding="utf-8"))
    if panel.get("games") != 40 or panel.get("truncated_games") != 0:
        raise ValueError("M-363 panel is not the complete 40-game collection")

    rows = [json.loads(line) for line in trace_path.read_text(encoding="utf-8").splitlines() if line.strip()]
    search_rows = [row for row in rows if row.get("agent_id") == "search"]
    eligible = []
    for row in search_rows:
        if int(row["bag_count_before"]) != 0:
            continue
        rack = _rack(row["acting_rack_before"])
        opponent_size = int(row["rack_sizes_before"][1 - int(row["player"])])
        tile_total = len(rack) + opponent_size
        if tile_total not in (MIN_TILES, MAX_TILES):
            continue
        unseen = _public_unseen(row["board_before"], rack)
        if sum(unseen.values()) != opponent_size:
            raise ValueError("empty-bag public unseen multiset mismatch")
        eligible.append(row)
    eligible.sort(key=lambda row: (int(row["seed"]), int(row["game_index"]), int(row["turn_index"])))
    if len(eligible) < 8:
        raise ValueError(f"only {len(eligible)} eligible positions; preregistered minimum is 8")

    lexicon = get_cached_lexicon(lexicon_path)
    _ensure_trie(lexicon)
    results = []
    exact_calls = 0
    started = time.perf_counter()
    with tempfile.TemporaryDirectory(prefix="m363_exact_") as tmp:
        temp_dir = Path(tmp)
        for index, row in enumerate(eligible, start=1):
            if time.perf_counter() - started >= wall_cap_seconds:
                raise TimeoutError("M-363 two-hour offline analysis cap reached")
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
            game = game_from_public_view(view)
            moves, actual, ranked = _candidate_moves(game, row, lexicon)
            exact_root, error, elapsed = _exact_with_timeout(
                game, None, lexicon_path, temp_dir, f"{index}_root"
            )
            exact_calls += 1
            if error:
                results.append({"key": list(_state_key(row)), "tiles": len(rack) + opponent_size,
                                "exact_error": error, "exact_root_seconds": elapsed})
                print(f"M-363 {index}/{len(eligible)} exact root failed: {error}", flush=True)
                continue
            exact_best_key_raw = exact_root["best_action"]
            exact_best_key = (
                (exact_best_key_raw[0], tuple(tuple(x) for x in exact_best_key_raw[1]))
                if exact_best_key_raw else None
            )
            top8_keys = {_action_key(move) for move in ranked[:8]}
            control = _run_arm(game, moves, preserve=False)
            treatment = _run_arm(game, moves, preserve=True)
            selected_by_label = {
                "observed": actual,
                "immediate_score": ranked[0] if ranked else None,
                "control": control["selected"],
                "treatment": treatment["selected"],
            }
            exact_by_key: dict[tuple, dict] = {}
            actions_to_solve: dict[tuple, Move] = {}
            for move in selected_by_label.values():
                if move is not None and _action_key(move) not in exact_by_key:
                    actions_to_solve[_action_key(move)] = move
            failed_exact = []
            for action_index, (key, move) in enumerate(actions_to_solve.items(), start=1):
                forced, error, forced_seconds = _exact_with_timeout(
                    game, move, lexicon_path, temp_dir, f"{index}_forced_{action_index}"
                )
                exact_calls += 1
                if error:
                    failed_exact.append({"action_key": list(key[1]), "error": error,
                                         "seconds": forced_seconds})
                else:
                    if int(exact_root["value"]) < int(forced["value"]):
                        raise ValueError("exact root value is below a legal forced-action value")
                    exact_by_key[key] = forced

            labels = {}
            for label, move in selected_by_label.items():
                if move is None:
                    labels[label] = None
                    continue
                value = exact_by_key.get(_action_key(move))
                labels[label] = {
                    "action_key": [move.direction, [list(x) for x in _placements_key(move)]],
                    "exact_value": value["value"] if value else None,
                    "exact_nodes": value["nodes"] if value else None,
                    "regret": (int(exact_root["value"]) - int(value["value"])) if value else None,
                }
            control_completed = sum(v["value"] is not None for v in control["actions"].values())
            treatment_completed = sum(v["value"] is not None for v in treatment["actions"].values())
            results.append({
                "key": list(_state_key(row)),
                "tiles": len(rack) + opponent_size,
                "game_index": int(row["game_index"]),
                "exact_root_value": int(exact_root["value"]),
                "exact_root_nodes": int(exact_root["nodes"]),
                "exact_root_seconds": elapsed,
                "exact_best_action_key": [exact_best_key[0], [list(x) for x in exact_best_key[1]]] if exact_best_key else None,
                "exact_best_natural_top8": exact_best_key in top8_keys,
                "candidate_count": len(moves),
                "observed_in_top8": _action_key(actual) in top8_keys,
                "control_completed_actions": control_completed,
                "treatment_completed_actions": treatment_completed,
                "control_completed_fraction": control_completed / len(moves),
                "treatment_completed_fraction": treatment_completed / len(moves),
                "control_depth_counts": dict(Counter(str(x["depth"]) for x in control["actions"].values())),
                "treatment_depth_counts": dict(Counter(str(x["depth"]) for x in treatment["actions"].values())),
                "control": labels["control"],
                "treatment": labels["treatment"],
                "immediate_score": labels["immediate_score"],
                "observed": labels["observed"],
                "failed_forced_exact_solves": failed_exact,
                "actions": [
                    {"action_key": [move.direction, [list(x) for x in _placements_key(move)]],
                     "score": move.score,
                     "control": control["actions"][_action_key(move)],
                     "treatment": treatment["actions"][_action_key(move)]}
                    for move in moves
                ],
            })
            print(f"M-363 position {index}/{len(eligible)} tiles={len(rack)+opponent_size} "
                  f"usable={treatment_completed}/{len(moves)}", flush=True)

    paired = [r for r in results if r.get("control") and r.get("treatment")
              and r["control"]["regret"] is not None and r["treatment"]["regret"] is not None]
    differences = [r["treatment"]["regret"] - r["control"]["regret"] for r in paired]
    by_game: dict[int, list[float]] = defaultdict(list)
    for row, difference in zip(paired, differences, strict=True):
        by_game[int(row["game_index"])].append(float(difference))
    ci = _bootstrap_ci(by_game)
    selected_treatment_regrets = [r["treatment"]["regret"] for r in results if r.get("treatment") and r["treatment"]["regret"] is not None]
    selected_control_regrets = [r["control"]["regret"] for r in results if r.get("control") and r["control"]["regret"] is not None]
    selected_static_regrets = [r["immediate_score"]["regret"] for r in results if r.get("immediate_score") and r["immediate_score"]["regret"] is not None]
    report = {
        "schema_version": 1,
        "experiment_id": "M-363",
        "complete": len(results) == len(eligible),
        "purpose": "independent endgame iteration-salvage diagnostic; not full-game strength evidence",
        "trace_sha256": _sha(trace_path),
        "panel_sha256": _sha(panel_path),
        "integrity_sha256": _sha(integrity_path),
        "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "eligible_positions": len(eligible),
        "eligible_by_tiles": dict(Counter(str(len(_rack(r["acting_rack_before"])) + int(r["rack_sizes_before"][1-int(r["player"])])) for r in eligible)),
        "eligible_games": len({int(row["game_index"]) for row in eligible}),
        "positions_with_exact_root": sum("exact_root_value" in r for r in results),
        "evaluable_paired_positions": len(paired),
        "treatment_mean_regret": statistics.mean(selected_treatment_regrets) if selected_treatment_regrets else None,
        "control_mean_regret": statistics.mean(selected_control_regrets) if selected_control_regrets else None,
        "immediate_score_mean_regret": statistics.mean(selected_static_regrets) if selected_static_regrets else None,
        "mean_paired_treatment_minus_control_regret": statistics.mean(differences) if differences else None,
        "paired_game_cluster_bootstrap_95_ci": ci,
        "mean_treatment_completed_fraction": statistics.mean(r["treatment_completed_fraction"] for r in results if "treatment_completed_fraction" in r) if results else None,
        "treatment_action_completion_fraction": (
            sum(r["treatment_completed_actions"] for r in results if "treatment_completed_actions" in r)
            / sum(r["candidate_count"] for r in results if "candidate_count" in r)
            if any("candidate_count" in r for r in results) else None
        ),
        "exact_calls": exact_calls,
        "wall_seconds": time.perf_counter() - started,
        "positions": results,
    }
    output_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return report


def _worker_main(request_path: Path, result_path: Path) -> None:
    request = json.loads(request_path.read_text(encoding="utf-8"))
    result = _worker_exact(request)
    result_path.write_text(json.dumps(result), encoding="utf-8")


def main() -> None:
    if len(sys.argv) == 4 and sys.argv[1] == "--exact-worker":
        _worker_main(Path(sys.argv[2]), Path(sys.argv[3]))
        return
    parser = argparse.ArgumentParser()
    parser.add_argument("--trace", type=Path, required=True)
    parser.add_argument("--panel", type=Path, required=True)
    parser.add_argument("--integrity", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--wall-cap-seconds", type=float, default=7200)
    parser.add_argument("--lexicon", default=str(default_lexicon_path()))
    args = parser.parse_args()
    report = run(args.trace, args.panel, args.integrity, args.output, args.lexicon, args.wall_cap_seconds)
    print(json.dumps({k: v for k, v in report.items() if k != "positions"}, indent=2))


if __name__ == "__main__":
    main()
