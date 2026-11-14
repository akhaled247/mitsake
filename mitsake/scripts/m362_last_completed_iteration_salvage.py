"""Test retaining the last completed PEG1 iteration on frozen M-360 states."""

from __future__ import annotations

import argparse
import hashlib
import json
import statistics
import sys
import time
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
from scripts.m360_pooled_empty_bag_exact_oracle_audit import EXPECTED_TRACE_HASHES, _sha

M360_EXPECTED_JSON_SHA256 = "4ac3f2da0e9f27a18ffd93bc1167c8fac90d005a80f6ea3ee96fa0aa8c86e265"
PER_ACTION_BUDGET_MS = 250
MAX_CANDIDATES = 8


def _action_key(move: Move) -> tuple[str, tuple[tuple[int, int, str, bool], ...]]:
    return move.direction, _placements_key(move)


def _native_key(move: Move) -> tuple[bool, list[tuple[int, int, int, bool]]]:
    placements = sorted(
        (p.row, p.col, ord(p.letter) - ord("A"), p.is_blank)
        for p in move.placements
    )
    return move.direction == "H", placements


def _forced_exact(game: Game, move: Move, root_player: int) -> tuple[int, int, float]:
    started = time.perf_counter()
    child = Game.from_dict(game.to_dict(), game.lexicon)
    child.apply(move)
    if child.over:
        return child.scores[root_player] - child.scores[1 - root_player], 0, time.perf_counter() - started
    solved = native_solve_exact(child, root_player=child.turn, max_rack_tiles=8)
    return -solved.score_diff, solved.nodes, time.perf_counter() - started


def _load_inputs(m360_path: Path, m352_path: Path, trace352: Path, m357_path: Path, trace357: Path):
    if _sha(m360_path) != M360_EXPECTED_JSON_SHA256:
        raise ValueError("M-360 oracle artifact hash differs from preregistration")
    oracle = json.loads(m360_path.read_text(encoding="utf-8"))
    sources = {"M352": (m352_path, trace352), "M357": (m357_path, trace357)}
    search_rows: dict[tuple[str, int, int, int], dict] = {}
    for cohort, (result_path, trace_path) in sources.items():
        if _sha(trace_path) != EXPECTED_TRACE_HASHES[cohort]:
            raise ValueError(f"{cohort} trace hash differs from frozen M-360 input")
        source = json.loads(result_path.read_text(encoding="utf-8"))
        if not source.get("complete") or source.get("trace_sha256") != _sha(trace_path):
            raise ValueError(f"{cohort} source artifact is incomplete or mismatched")
        with trace_path.open("r", encoding="utf-8") as stream:
            for line in stream:
                if not line.strip():
                    continue
                row = json.loads(line)
                if row.get("agent_id") == "search" and "acting_rack_before" in row:
                    key = (cohort, int(row["seed"]), int(row["game_index"]), int(row["turn_index"]))
                    search_rows[key] = row
    if len(oracle.get("position_rows", [])) != 12 or not oracle.get("complete"):
        raise ValueError("M-360 must contain the frozen 12 complete oracle positions")
    return oracle, search_rows


def run(m360_path: Path, m352_path: Path, trace352: Path, m357_path: Path, trace357: Path,
        output_path: Path, lexicon_path: str, wall_cap_seconds: float,
        preserve_last_completed: bool = True) -> dict:
    started = time.perf_counter()
    oracle, search_rows = _load_inputs(m360_path, m352_path, trace352, m357_path, trace357)
    lexicon = get_cached_lexicon(lexicon_path)
    _ensure_trie(lexicon)
    import scrabble_native

    result_rows = []
    for index, oracle_row in enumerate(oracle["position_rows"], start=1):
        if time.perf_counter() - started >= wall_cap_seconds:
            raise TimeoutError("M-361 60-minute process wall cap reached")
        cohort = oracle_row["cohort"]
        trace_key = (cohort, int(oracle_row["seed"]), int(oracle_row["game_index"]), int(oracle_row["turn_index"]))
        row = search_rows.get(trace_key)
        if row is None:
            raise ValueError(f"missing trace state {trace_key}")
        rack = _rack(row["acting_rack_before"])
        opponent_size = int(row["rack_sizes_before"][1 - int(row["player"])])
        board = _board(row["board_before"])
        unseen = _public_unseen(row["board_before"], rack)
        if sum(unseen.values()) != opponent_size or int(row["bag_count_before"]) != 0:
            raise ValueError(f"empty-bag rack integrity failed for {trace_key}")
        view = PublicView(
            board=board,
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
        legal = generate_plays(board, rack, lexicon)
        current_placements = _actual_key(row)
        current = next((m for m in legal if _placements_key(m) == current_placements), None)
        if current is None or current.score != int(row["move_score"]):
            raise ValueError(f"recorded move failed legal identity/score check for {trace_key}")

        exact = native_solve_exact(game, root_player=game.turn, max_rack_tiles=8)
        if exact.score_diff != int(oracle_row["exact_best_score_difference"]):
            raise ValueError(f"recomputed exact root value differs from M-360 for {trace_key}")
        if exact.move is None:
            raise ValueError(f"unexpected pass as exact-best action for {trace_key}")
        if _placements_key(exact.move) != tuple(tuple(x) for x in oracle_row["exact_best_move_key"]):
            raise ValueError(f"recomputed exact-best placement differs from M-360 for {trace_key}")

        ordered = sorted(legal, key=lambda m: (-m.score, tie_key(m)))
        candidates: dict[tuple, Move] = {}
        for move in ordered[:MAX_CANDIDATES] + [current, exact.move]:
            candidates.setdefault(_action_key(move), move)
        candidate_moves = list(candidates.values())
        exact_best_key = _action_key(exact.move)
        current_key = _action_key(current)
        if exact_best_key not in candidates or current_key not in candidates:
            raise AssertionError("required candidate missing after deduplication")

        native_candidates = [_native_key(move) for move in candidate_moves]
        rng_state = _normalize_rng_state(game.to_dict()["rng_state"])
        native_rows = scrabble_native.evaluate_bounded_peg_endgame_actions(
            game.endgame_mode,
            game.turn,
            (game.scores[0], game.scores[1]),
            game.consecutive_zeros,
            game.over,
            [t.token() for t in game.racks[0]],
            [t.token() for t in game.racks[1]],
            [t.token() for t in game.bag],
            pack_board_cells(game.board),
            rng_state,
            native_candidates,
            PER_ACTION_BUDGET_MS,
            preserve_last_completed,
        )
        peg_values: dict[tuple, tuple[int, int, int]] = {}
        native_diagnostics: dict[tuple, tuple[int | None, int, int, float]] = {}
        legal_candidates = []
        for move, native_row in zip(candidate_moves, native_rows, strict=True):
            legal, horizontal, placements, value, depth, nodes, elapsed_ms = native_row
            legal_candidates.append(bool(legal))
            if not legal:
                continue
            if bool(horizontal) != (move.direction == "H"):
                raise ValueError(f"native direction mismatch for {trace_key}")
            native_diagnostics[_action_key(move)] = (
                int(value) if value is not None else None,
                int(depth),
                int(nodes),
                float(elapsed_ms),
            )
            if value is not None and depth >= 1:
                peg_values[_action_key(move)] = (int(value), int(nodes), int(depth))
        if not all(legal_candidates):
            raise ValueError(f"native legal-action parity failed for {trace_key}")
        if len(peg_values) != sum(1 for _, _, _, value, depth, _, _ in native_rows if value is not None and depth >= 1):
            raise ValueError("duplicate or malformed PEG1 candidate value")

        baseline_best = ordered[0]
        completed_moves = [m for m in candidate_moves if _action_key(m) in peg_values]
        treatment_best = None
        if len(completed_moves) >= 2:
            treatment_best = min(
                completed_moves,
                key=lambda m: (-peg_values[_action_key(m)][0], -m.score, tie_key(m)),
            )

        exact_values: dict[tuple, tuple[int, int, float]] = {
            current_key: (int(oracle_row["forced_current_move_score_difference"]),
                          int(oracle_row["forced_solver_nodes"]), float(oracle_row["forced_solver_seconds"])),
            exact_best_key: (exact.score_diff, int(exact.nodes), 0.0),
        }
        selection_regret = {}
        for label, selected in (("immediate_score", baseline_best), ("peg1", treatment_best)):
            if selected is None:
                selection_regret[label] = None
                continue
            key = _action_key(selected)
            if key not in exact_values:
                value, nodes, elapsed = _forced_exact(game, selected, game.turn)
                exact_values[key] = (value, nodes, elapsed)
            selection_regret[label] = exact.score_diff - exact_values[key][0]

        positive_regret = int(oracle_row["exact_root_minus_forced_value"]) > 0
        peg_orders_pair = None
        if treatment_best is not None and current_key in peg_values and exact_best_key in peg_values:
            peg_orders_pair = peg_values[exact_best_key][0] > peg_values[current_key][0]
        score_orders_pair = exact.move.score > current.score
        result_rows.append({
            "cohort": cohort, "seed": int(oracle_row["seed"]),
            "game_index": int(oracle_row["game_index"]), "turn_index": int(oracle_row["turn_index"]),
            "rack_tile_total": int(oracle_row["rack_tile_total"]),
            "candidate_count": len(candidate_moves), "exact_best_in_shortlist": exact_best_key in candidates,
            "native_legal_candidate_count": sum(legal_candidates),
            "positive_regret": positive_regret, "current_move_key": list(current_key[1]),
            "exact_best_move_key": list(exact_best_key[1]), "peg_exact_best_over_current": peg_orders_pair,
            "score_exact_best_over_current": score_orders_pair,
            "peg1_selected_key": list(_action_key(treatment_best)[1]) if treatment_best else None,
            "immediate_score_selected_key": list(_action_key(baseline_best)[1]),
            "selected_exact_regret": selection_regret,
            "peg1_completed_actions": len(peg_values), "peg1_completed_fraction": len(peg_values) / len(candidate_moves),
            "peg1_nodes": sum(x[1] for x in peg_values.values()),
            "peg1_max_completed_depth": max((x[2] for x in peg_values.values()), default=0),
            "peg1_action_elapsed_ms": [d[3] for d in native_diagnostics.values()],
            "actions": [
                {"key": list(_action_key(m)[1]), "direction": m.direction, "score": m.score,
                 "native_legal": legal_candidates[i],
                 "peg1_value": native_diagnostics.get(_action_key(m), (None, 0, 0, 0.0))[0],
                 "peg1_nodes": native_diagnostics.get(_action_key(m), (None, 0, 0, 0.0))[2],
                 "peg1_depth": native_diagnostics.get(_action_key(m), (None, 0, 0, 0.0))[1],
                 "peg1_elapsed_ms": native_diagnostics.get(_action_key(m), (None, 0, 0, 0.0))[3]}
                for i, m in enumerate(candidate_moves)
            ],
        })
        print(f"M-361 {index}/12 tiles={oracle_row['rack_tile_total']} candidates={len(candidate_moves)} "
              f"PEG1={len(peg_values)}/{len(candidate_moves)}", flush=True)

    positive_rows = [r for r in result_rows if r["positive_regret"]]
    evaluable = [r for r in result_rows if r["peg1_selected_key"] is not None]
    pair_rows = [r for r in positive_rows if r["peg_exact_best_over_current"] is not None]
    peg_regrets = [r["selected_exact_regret"]["peg1"] for r in evaluable]
    score_regrets = [r["selected_exact_regret"]["immediate_score"] for r in evaluable]
    report = {
        "schema_version": 1, "experiment_id": "M-362", "complete": len(result_rows) == 12,
        "purpose": "completed-iteration salvage diagnostic on reused development positions; not strength evidence",
        "preserve_last_completed": preserve_last_completed,
        "m360_sha256": _sha(m360_path), "m352_sha256": _sha(m352_path), "m357_sha256": _sha(m357_path),
        "trace_sha256": {"M352": _sha(trace352), "M357": _sha(trace357)},
        "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "per_action_budget_ms": PER_ACTION_BUDGET_MS, "candidate_limit": MAX_CANDIDATES,
        "position_count": len(result_rows), "positive_regret_positions": len(positive_rows),
        "evaluable_positions": len(evaluable), "exact_best_shortlist_coverage": sum(r["exact_best_in_shortlist"] for r in result_rows),
        "peg1_pair_order_rate_positive_regret": (sum(bool(r["peg_exact_best_over_current"]) for r in pair_rows) / len(pair_rows)) if pair_rows else None,
        "score_pair_order_rate_positive_regret": (sum(bool(r["score_exact_best_over_current"]) for r in pair_rows) / len(pair_rows)) if pair_rows else None,
        "mean_peg1_selected_exact_regret": statistics.mean(peg_regrets) if peg_regrets else None,
        "mean_score_selected_exact_regret": statistics.mean(score_regrets) if score_regrets else None,
        "mean_completed_action_fraction": statistics.mean(r["peg1_completed_fraction"] for r in result_rows),
        "wall_seconds": time.perf_counter() - started, "positions": result_rows,
    }
    output_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return report


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--m360-json", type=Path, required=True)
    parser.add_argument("--m352-json", type=Path, required=True)
    parser.add_argument("--trace352", type=Path, required=True)
    parser.add_argument("--m357-json", type=Path, required=True)
    parser.add_argument("--trace357", type=Path, required=True)
    parser.add_argument("--output-json", type=Path, required=True)
    parser.add_argument("--wall-cap-seconds", type=float, default=3600)
    parser.add_argument("--lexicon", default=str(default_lexicon_path()))
    args = parser.parse_args()
    report = run(args.m360_json, args.m352_json, args.trace352, args.m357_json, args.trace357,
                 args.output_json, args.lexicon, args.wall_cap_seconds, True)
    print(json.dumps({k: v for k, v in report.items() if k != "positions"}, indent=2))


if __name__ == "__main__":
    main()
