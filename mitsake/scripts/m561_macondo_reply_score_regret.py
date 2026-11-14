"""Analyze M561 telemetry: immediate score/equity regret of Macondo replies."""
from __future__ import annotations

import hashlib
import json
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))
from scrabble_engine.agents import equity
from scrabble_engine.board import Board
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_plays, notation
from scrabble_engine.evaluate import leave_value, remaining_letters, tie_key
from scrabble_engine.tiles import Tile

EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
TURNS = EXP / "bench-external" / "M-561_macondo_simming_20269738_20games_turns.jsonl"
COLLECTION = EXP / "M-561_collection_integrity.json"
PREREG = EXP / "M-561_macondo_reply_score_regret_preregistration.md"
FREEZE = EXP / "M-561_implementation_freeze.json"
ANALYSIS_FREEZE = EXP / "M-561_analysis_amendment2_freeze.json"
OUT = EXP / "M-561_macondo_reply_score_regret_results.json"
BOOTSTRAP_SEED = 561
BOOTSTRAP_REPS = 20_000


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def board_from_rows(rows: list[str]) -> Board:
    if len(rows) != 15 or any(len(row) != 15 for row in rows):
        raise AssertionError("telemetry board must be 15x15")
    board = Board()
    for r, line in enumerate(rows):
        for c, char in enumerate(line):
            if char == ".":
                continue
            if not char.isalpha() or not char.isascii():
                raise AssertionError(("bad board token", r, c, char))
            board.place(r, c, Tile(char.upper(), char.islower()))
    return board


def rack_from_tokens(value: str) -> tuple[Tile, ...]:
    out = []
    for char in value:
        if char == "?":
            out.append(Tile("?", True))
        elif char.isalpha() and char.isascii():
            out.append(Tile(char.upper(), char.islower()))
        else:
            raise AssertionError(("bad rack token", char, value))
    return tuple(out)


def cluster_bootstrap(rows_by_game: dict[int, list[dict]]) -> dict:
    ids = sorted(rows_by_game)
    if not ids:
        raise AssertionError("no response observations")
    rng = np.random.default_rng(BOOTSTRAP_SEED)
    means = np.empty(BOOTSTRAP_REPS)
    medians = np.empty(BOOTSTRAP_REPS)
    tails = np.empty(BOOTSTRAP_REPS)
    for i in range(BOOTSTRAP_REPS):
        picked = rng.choice(ids, size=len(ids), replace=True)
        sample = [row for game_id in picked for row in rows_by_game[int(game_id)]]
        regrets = np.fromiter((r["max_score_regret"] for r in sample), dtype=float)
        means[i] = regrets.mean()
        medians[i] = np.median(regrets)
        tails[i] = np.mean(regrets >= 15)
    def ci(values: np.ndarray) -> list[float]:
        return [float(x) for x in np.quantile(values, [0.025, 0.975])]
    return {
        "bootstrap_unit": "complete game cluster",
        "replicates": BOOTSTRAP_REPS,
        "seed": BOOTSTRAP_SEED,
        "mean_ci95": ci(means),
        "median_ci95": ci(medians),
        "fraction_regret_ge_15_ci95": ci(tails),
    }


def main() -> None:
    started = time.perf_counter()
    collection = json.loads(COLLECTION.read_text(encoding="utf-8"))
    turns = [json.loads(line) for line in TURNS.read_text(encoding="utf-8").splitlines() if line.strip()]
    analysis_freeze = json.loads(ANALYSIS_FREEZE.read_text(encoding="utf-8"))
    for frozen in analysis_freeze["files"]:
        path = ROOT / frozen["path"]
        if digest(path) != frozen["sha256"] or path.stat().st_size != frozen["bytes"]:
            raise AssertionError(("analysis amendment freeze mismatch", frozen["path"]))
    lex = get_cached_lexicon(str(default_lexicon_path()))
    complete_games = set(int(i) for i in collection["complete_prefix_indices"])
    expected_complete_seeds = set(range(20269738, 20269738 + len(complete_games)))
    actual_complete_seeds = {int(g["seed"]) for g in collection["games"] if g["complete"]}
    if (collection["status"] != "PARTIAL_COLLECTION_MINIMUM_COHORT_MET"
            or len(complete_games) < 15 or collection["complete_reply_count"] < 200
            or actual_complete_seeds != expected_complete_seeds):
        raise AssertionError(("minimum completed-prefix cohort", collection))
    complete_manifest_rows = {int(g["game_index"]): g for g in collection["games"] if g["complete"]}

    rows_by_game: dict[int, list[dict]] = defaultdict(list)
    turns = [r for r in turns if int(r["game_index"]) in complete_games]
    macondo_rows = [r for r in turns if r.get("agent_id") == "macondo-simming"]
    search_rows = [r for r in turns if r.get("agent_id") == "search"]
    observed_reply_counts = {i: sum(r["agent_id"] == "macondo-simming" for r in turns if int(r["game_index"]) == i) for i in complete_games}
    if any(observed_reply_counts[i] != complete_manifest_rows[i]["macondo_reply_rows"] for i in complete_games):
        raise AssertionError("turn JSONL and collection manifest reply counts disagree")
    if not macondo_rows or any("acting_rack_before" in r for r in search_rows):
        raise AssertionError("rack telemetry was absent or leaked onto Mitsake turns")
    if any("acting_rack_before" not in r for r in macondo_rows):
        raise AssertionError("missing Macondo rack on an opponent turn")

    exact_matches = 0
    exact_eligible = 0
    terminal_settlement_rows = 0
    phase_rows: dict[str, list[dict]] = defaultdict(list)
    for row in macondo_rows:
        game_id = int(row["game_index"])
        if game_id not in complete_games:
            raise AssertionError(("unknown game index", game_id))
        board = board_from_rows(row["board_before"])
        rack = rack_from_tokens(row["acting_rack_before"])
        player = int(row["player"])
        if len(rack) != int(row["rack_sizes_before"][player]):
            raise AssertionError(("rack size mismatch", row["seed"], row["turn_index"]))
        if board.tile_count() + sum(row["rack_sizes_before"]) + int(row["bag_count_before"]) != 100:
            raise AssertionError(("tile conservation", row["seed"], row["turn_index"]))

        legal = generate_plays(board, rack, lex)
        actual_notation = row["move_notation"]
        board_after = board_from_rows(row["board_after"])
        observed_delta = {
            (r, c, board_after.grid[r][c].letter, board_after.grid[r][c].is_blank)
            for r in range(15)
            for c in range(15)
            if board.grid[r][c] is None and board_after.grid[r][c] is not None
        }
        if any(
            board_after.grid[r][c] != board.grid[r][c]
            for r in range(15)
            for c in range(15)
            if board.grid[r][c] is not None
        ):
            raise AssertionError(("board transition overwrote an existing tile", row["seed"], row["turn_index"]))
        if row["move_kind"] == "play":
            matches = [
                move for move in legal
                if {(p.row, p.col, p.letter, p.is_blank) for p in move.placements} == observed_delta
            ]
            if len(matches) != 1:
                raise AssertionError(("board delta does not identify one legal Macondo play", row["seed"], row["turn_index"], actual_notation, len(matches)))
            exact_eligible += 1
            actual = matches[0]
            expected_draw = int(row["rack_sizes_after"][player]) - (
                int(row["rack_sizes_before"][player]) - len(observed_delta)
            )
            if (expected_draw < 0 or expected_draw > int(row["bag_count_before"])
                    or int(row["bag_count_before"]) - int(row["bag_count_after"]) != expected_draw):
                raise AssertionError(("play draw transition mismatch", row["seed"], row["turn_index"], expected_draw))
            if int(row["move_score"]) != actual.score:
                if not row["game_over"] or row["end_reason"] != "playout" or int(row["move_score"]) < actual.score:
                    raise AssertionError(("unexplained Macondo score delta", row["seed"], row["turn_index"], actual.score, row["move_score"], row["end_reason"]))
                terminal_settlement_rows += 1
        else:
            if int(row["move_score"]) != 0:
                raise AssertionError(("non-play scored", row["seed"], row["turn_index"]))
            if observed_delta:
                raise AssertionError(("non-play changed the board", row["seed"], row["turn_index"], actual_notation))
            actual = None
            if row["move_kind"] == "exchange":
                exchanged = actual_notation.split(" ", 1)[1] if " " in actual_notation else ""
                rack_tokens = Counter(tile.token().upper() for tile in rack)
                exchange_tokens = Counter(ch.upper() for ch in exchanged)
                if (not exchanged or exchange_tokens - rack_tokens
                        or len(exchanged) > int(row["rack_sizes_before"][player])
                        or int(row["bag_count_before"]) < 7
                        or int(row["bag_count_before"]) != int(row["bag_count_after"])):
                    raise AssertionError(("invalid exchange telemetry", row["seed"], row["turn_index"], actual_notation))
            elif row["move_kind"] != "pass":
                raise AssertionError(("unknown Macondo action kind", row["seed"], row["turn_index"], row["move_kind"]))
        if board_after.tile_count() + sum(row["rack_sizes_after"]) + int(row["bag_count_after"]) != 100:
            raise AssertionError(("post-move tile conservation", row["seed"], row["turn_index"]))

        best_score = max([0, *(m.score for m in legal)])
        actual_score = actual.score if actual is not None else 0
        regret = best_score - actual_score
        if regret < 0:
            raise AssertionError(("negative max-score regret", row["seed"], row["turn_index"], regret))
        max_equity = max((equity(board, rack, m, lexicon_name=lex.name) for m in legal), default=0.0)
        actual_equity = equity(board, rack, actual, lexicon_name=lex.name) if actual is not None else 0.0
        proxy_move = max(
            legal,
            key=lambda move: (
                move.score,
                leave_value(remaining_letters(rack, move.placements), lexicon_name=lex.name),
                tie_key(move),
            ),
            default=None,
        )
        reconstructed_notation = notation(board, actual) if actual is not None else actual_notation
        exact_match = (
            notation(board, proxy_move) == reconstructed_notation
            if proxy_move is not None and actual is not None
            else None
        )
        if exact_match:
            exact_matches += 1
        if len(legal) == 0:
            equity_rank_percentile = None
        else:
            equity_values = [equity(board, rack, m, lexicon_name=lex.name) for m in legal]
            equity_rank_percentile = sum(v <= actual_equity for v in equity_values) / len(equity_values) if actual is not None else 0.0

        bag = int(row["bag_count_before"])
        phase = "opening" if bag > 40 else "middle" if bag >= 8 else "late"
        item = {
            "seed": int(row["seed"]),
            "game_index": game_id,
            "turn_index": int(row["turn_index"]),
            "bag_count": bag,
            "phase": phase,
            "legal_plays": len(legal),
            "actual_move": actual_notation,
            "reconstructed_actual_move": reconstructed_notation,
            "actual_score": actual_score,
            "event_score_includes_terminal_settlement": int(row["move_score"]) != actual_score,
            "best_legal_score": best_score,
            "max_score_regret": regret,
            "exact_max_score_move_match": exact_match,
            "actual_static_equity": actual_equity,
            "best_static_equity": max_equity,
            "actual_static_equity_rank_percentile": equity_rank_percentile,
        }
        rows_by_game[game_id].append(item)
        phase_rows[phase].append(item)

    n = sum(map(len, rows_by_game.values()))
    if len(complete_games) < 15 or n < 200:
        status = "FAIL_FEASIBILITY_MINIMUM_COHORT"
    else:
        status = "PASS_REPLY_SCORE_REGRET_AUDIT"
    flat = [row for group in rows_by_game.values() for row in group]
    regrets = np.asarray([r["max_score_regret"] for r in flat], dtype=float)
    tail_fraction = float(np.mean(regrets >= 15))
    adequate = tail_fraction < 0.25 and float(np.median(regrets)) <= 3
    material = tail_fraction > 0.25 and float(np.median(regrets)) >= 5
    output = {
        "experiment_id": "M-561",
        "status": status,
        "collection_status": collection["status"],
        "interpretation": "immediate-score proxy diagnostic only; no strategic value or strength claim",
        "preregistration_sha256": digest(PREREG),
        "inputs_sha256": {
            "turns": digest(TURNS),
            "collection_manifest": digest(COLLECTION),
            "freeze": digest(FREEZE),
            "analysis_amendment_freeze": digest(ANALYSIS_FREEZE),
        },
        "games_scheduled": 20,
        "games_complete": len(complete_games),
        "partial_games_excluded": collection["partial_games"],
        "macondo_reply_rows": n,
        "exact_move_match_rate_secondary": exact_matches / exact_eligible if exact_eligible else None,
        "primary": {
            "mean_max_score_regret": float(regrets.mean()) if n else None,
            "median_max_score_regret": float(np.median(regrets)) if n else None,
            "fraction_regret_ge_15": tail_fraction if n else None,
            "game_cluster_bootstrap": cluster_bootstrap(rows_by_game) if n else None,
            "proxy_point_threat_adequate_rule": bool(adequate),
            "material_point_mismatch_rule": bool(material),
        },
        "phase_descriptives": {
            phase: {
                "n": len(values),
                "mean_max_score_regret": float(np.mean([v["max_score_regret"] for v in values])),
                "median_max_score_regret": float(np.median([v["max_score_regret"] for v in values])),
                "fraction_regret_ge_15": float(np.mean([v["max_score_regret"] >= 15 for v in values])),
            }
            for phase, values in phase_rows.items()
        },
        "tile_and_legality_checks": {
            "all_rows_have_true_macondo_rack": n == len(macondo_rows),
            "search_turns_with_rack_field": sum("acting_rack_before" in r for r in search_rows),
            "rack_size_and_100_tile_conservation_checked": True,
            "all_placed_macondo_moves_replayed": exact_eligible,
            "all_replies_transition_and_tile_conservation_checked": len(macondo_rows),
            "terminal_playout_settlement_rows_separated": terminal_settlement_rows,
            "all_max_score_regrets_nonnegative": True,
        },
        "elapsed_seconds": time.perf_counter() - started,
        "observations": flat,
    }
    OUT.write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in output.items() if k != "observations"}, indent=2))


if __name__ == "__main__":
    main()
