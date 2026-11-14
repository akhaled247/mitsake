"""Bounded exact-oracle audit of selected moves in empty-bag M-357 states."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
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
from scrabble_engine.moves import Move, generate_plays, notation
from scrabble_engine.native_bridge import native_solve_exact
from scrabble_engine.rules import Placement
from scrabble_engine.tiles import Tile
from scripts.m310_candidate_audit import _actual_key, _board, _placements_key, _public_unseen, _rack

EXPECTED_TRACE_HASHES = {
    "M352": "4b9aee48b27f631e9f9f839a754b5fdf3096ec47714d7a8a1233549d6962dc2f",
    "M357": "007e5158d41034020cbb8c9341b80e0e6f226c46219c5d532e206aaee989085a",
}
EXPECTED_ELIGIBLE = 12


def _sha(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def _rank(values: list[float]) -> list[float]:
    order = sorted(range(len(values)), key=values.__getitem__)
    ranks = [0.0] * len(values)
    i = 0
    while i < len(order):
        j = i + 1
        while j < len(order) and values[order[j]] == values[order[i]]:
            j += 1
        rank = (i + 1 + j) / 2.0
        for k in range(i, j):
            ranks[order[k]] = rank
        i = j
    return ranks


def _spearman(x: list[float], y: list[float]) -> float | None:
    if len(x) != len(y) or len(x) < 3:
        return None
    rx, ry = _rank(x), _rank(y)
    mx, my = statistics.mean(rx), statistics.mean(ry)
    dx, dy = [v - mx for v in rx], [v - my for v in ry]
    denominator = math.sqrt(sum(v * v for v in dx) * sum(v * v for v in dy))
    return sum(a * b for a, b in zip(dx, dy)) / denominator if denominator else None


def _selected_value(game: Game, move: Move, root_player: int) -> tuple[int, int, float]:
    started = time.perf_counter()
    child = Game.from_dict(game.to_dict(), game.lexicon)
    child.apply(move)
    if child.over:
        value = child.scores[root_player] - child.scores[1 - root_player]
        return value, 0, time.perf_counter() - started
    # The child is the opponent's turn. native_solve_exact's root action loop
    # maximizes for its root_player, so solve from the side to move and negate
    # its zero-sum score difference back to the original mover's perspective.
    opponent = child.turn
    solved = native_solve_exact(child, root_player=opponent, max_rack_tiles=8)
    return -solved.score_diff, solved.nodes, time.perf_counter() - started


def run(
    m352_path: Path,
    trace352_path: Path,
    m357_path: Path,
    trace357_path: Path,
    output_path: Path,
    lexicon_path: str,
    wall_cap: float,
) -> dict:
    started = time.perf_counter()
    eligible = []
    trace_hashes = {}
    sources = (("M352", m352_path, trace352_path), ("M357", m357_path, trace357_path))
    for cohort, result_path, trace_path in sources:
        trace_sha = _sha(trace_path)
        if trace_sha != EXPECTED_TRACE_HASHES[cohort]:
            raise ValueError(f"{cohort} trace hash differs from frozen input")
        source = json.loads(result_path.read_text(encoding="utf-8"))
        if not source.get("complete") or source.get("trace_sha256") != trace_sha:
            raise ValueError(f"{cohort} exposure artifact is incomplete or mismatched")
        search_rows: dict[tuple[int, int, int], dict] = {}
        with trace_path.open("r", encoding="utf-8") as handle:
            for line in handle:
                if not line.strip():
                    continue
                row = json.loads(line)
                if row.get("agent_id") == "search" and "acting_rack_before" in row:
                    key = (int(row["seed"]), int(row["game_index"]), int(row["turn_index"]))
                    search_rows[key] = row

        for item in source["position_rows"]:
            if int(item["bag_count"]) != 0:
                continue
            key = (int(item["seed"]), int(item["game_index"]), int(item["turn_index"]))
            row = search_rows.get(key)
            if row is None:
                raise ValueError(f"missing search trace row for {cohort} position {key}")
            rack = _rack(row["acting_rack_before"])
            opponent_size = int(row["rack_sizes_before"][1 - int(row["player"])])
            tile_total = len(rack) + opponent_size
            if tile_total <= 8:
                eligible.append((cohort, item, row, rack, opponent_size, tile_total))
    if len(eligible) != EXPECTED_ELIGIBLE:
        raise ValueError(f"expected {EXPECTED_ELIGIBLE} empty-bag states with <=8 rack tiles, found {len(eligible)}")

    lexicon = get_cached_lexicon(lexicon_path)
    results = []
    for cohort, item, row, rack, opponent_size, tile_total in eligible:
        if time.perf_counter() - started >= wall_cap:
            raise TimeoutError("20-minute audit cap reached before all eligible states completed")
        board = _board(row["board_before"])
        unseen = _public_unseen(row["board_before"], rack)
        if sum(unseen.values()) != opponent_size:
            raise ValueError(f"empty-bag unseen multiset mismatch in {cohort}")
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
        all_plays = generate_plays(board, rack, lexicon)
        chosen_key = _actual_key(row)
        chosen = next((move for move in all_plays if _placements_key(move) == chosen_key), None)
        if chosen is None or notation(board, chosen) != row["move_notation"] or chosen.score != int(row["move_score"]):
            raise ValueError(f"selected {cohort} move failed legal identity/score validation")
        root_player = int(row["player"])

        best_started = time.perf_counter()
        best = native_solve_exact(game, root_player=root_player, max_rack_tiles=8)
        best_seconds = time.perf_counter() - best_started
        selected_value, selected_nodes, selected_seconds = _selected_value(game, chosen, root_player)
        value_delta = best.score_diff - selected_value
        best_key = _placements_key(best.move) if best.move is not None else None
        results.append({
            "cohort": cohort,
            "seed": int(row["seed"]),
            "game_index": int(row["game_index"]),
            "turn_index": int(row["turn_index"]),
            "rack_tile_total": tile_total,
            "root_legal_action_count": len(all_plays),
            "current_move_key": [list(part) for part in _placements_key(chosen)],
            "exact_best_move_key": [list(part) for part in best_key] if best_key is not None else None,
            "exact_move_identity_agreement": _placements_key(chosen) == best_key,
            "exact_best_score_difference": best.score_diff,
            "forced_current_move_score_difference": selected_value,
            "exact_root_minus_forced_value": value_delta,
            "forced_value_exceeds_root": value_delta < 0,
            "threshold6_value_disagreement": tile_total <= 6 and value_delta != 0,
            "selected_mean_opponent_best_score_exposure": item["chosen_mean_opponent_best_score"],
            "selected_exposure_rank": item["chosen_exposure_rank_low_is_better"],
            "best_solver_nodes": best.nodes,
            "forced_solver_nodes": selected_nodes,
            "best_solver_seconds": best_seconds,
            "forced_solver_seconds": selected_seconds,
        })
        print(
            f"state {len(results)}/{len(eligible)} tiles={tile_total} root-minus-forced={value_delta} "
            f"nodes={best.nodes}+{selected_nodes}",
            flush=True,
        )

    report = {
        "schema_version": 1,
        "experiment_id": "M-360",
        "purpose": "pooled bounded empty-bag exact oracle diagnostic; not strength evidence",
        "m352_sha256": _sha(m352_path),
        "m357_sha256": _sha(m357_path),
        "trace_sha256_by_cohort": {
            "M352": _sha(trace352_path),
            "M357": _sha(trace357_path),
        },
        "script_sha256": _sha(Path(__file__)),
        "eligible_empty_bag_positions": len(eligible),
        "evaluated_positions": len(results),
        "eligible_positions_by_cohort": {
            cohort: sum(row["cohort"] == cohort for row in results) for cohort in ("M352", "M357")
        },
        "rack_tile_total_max": 8,
        "complete": len(results) == EXPECTED_ELIGIBLE,
        "exact_solver_monotonicity_violations": sum(row["forced_value_exceeds_root"] for row in results),
        "current_threshold6_value_disagreements": sum(
            row["threshold6_value_disagreement"] for row in results
        ),
        "current_threshold6_positions": sum(row["rack_tile_total"] <= 6 for row in results),
        "exact_move_identity_agreements": sum(row["exact_move_identity_agreement"] for row in results),
        "mean_root_minus_forced_value": statistics.mean(row["exact_root_minus_forced_value"] for row in results),
        "exposure_value_delta_spearman": _spearman(
            [row["selected_mean_opponent_best_score_exposure"] for row in results],
            [row["exact_root_minus_forced_value"] for row in results],
        ),
        "wall_seconds": time.perf_counter() - started,
        "position_rows": results,
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--m352-json", type=Path, required=True)
    parser.add_argument("--trace352", type=Path, required=True)
    parser.add_argument("--m357-json", type=Path, required=True)
    parser.add_argument("--trace357", type=Path, required=True)
    parser.add_argument("--output-json", type=Path, required=True)
    parser.add_argument("--lexicon", default=str(default_lexicon_path()))
    parser.add_argument("--wall-cap-seconds", type=float, default=1200.0)
    args = parser.parse_args()
    report = run(
        args.m352_json,
        args.trace352,
        args.m357_json,
        args.trace357,
        args.output_json,
        args.lexicon,
        args.wall_cap_seconds,
    )
    print(json.dumps({key: value for key, value in report.items() if key != "position_rows"}, indent=2))
    return 0 if report["complete"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
