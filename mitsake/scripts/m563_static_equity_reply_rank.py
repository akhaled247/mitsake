"""M563: compare true-rack score and static-equity ranks for Macondo replies."""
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
from scrabble_engine.board import Board
from scrabble_engine.evaluate import equity
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_plays
from scrabble_engine.tiles import Tile

EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
TURNS = EXP / "bench-external" / "M-563_macondo_simming_20269778_20games_turns.jsonl"
OUT = EXP / "M-563_static_equity_reply_rank_results.json"
BOOTSTRAP_REPS = 20_000
BOOTSTRAP_SEED = 563


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def board_from_rows(rows: list[str]) -> Board:
    if len(rows) != 15 or any(len(row) != 15 for row in rows):
        raise AssertionError("telemetry board must be 15x15")
    board = Board()
    for r, line in enumerate(rows):
        for c, char in enumerate(line):
            if char != ".":
                if not char.isalpha() or not char.isascii():
                    raise AssertionError(("bad board token", r, c, char))
                board.place(r, c, Tile(char.upper(), char.islower()))
    return board


def rack_from_tokens(value: str) -> tuple[Tile, ...]:
    return tuple(Tile("?" if char == "?" else char.upper(), char == "?") for char in value)


def cluster_ci(game_deltas: dict[int, list[float]]) -> dict:
    game_means = np.asarray([np.mean(game_deltas[g]) for g in sorted(game_deltas)], dtype=float)
    if not len(game_means):
        raise AssertionError("no complete game clusters")
    rng = np.random.default_rng(BOOTSTRAP_SEED)
    draws = np.empty(BOOTSTRAP_REPS)
    for i in range(BOOTSTRAP_REPS):
        draws[i] = rng.choice(game_means, size=len(game_means), replace=True).mean()
    return {
        "unit": "complete game; equal weight per game",
        "replicates": BOOTSTRAP_REPS,
        "seed": BOOTSTRAP_SEED,
        "mean_rank_delta_ci95": [float(v) for v in np.quantile(draws, [0.025, 0.975])],
    }


def main() -> None:
    started = time.perf_counter()
    turns = [json.loads(line) for line in TURNS.read_text(encoding="utf-8").splitlines() if line.strip()]
    if not turns:
        raise AssertionError("empty M563 turn stream")
    by_game: dict[int, list[dict]] = defaultdict(list)
    for row in turns:
        by_game[int(row["game_index"])].append(row)
    expected_indexes = list(range(max(by_game) + 1))
    if sorted(by_game) != expected_indexes:
        raise AssertionError(("noncontiguous game indices", sorted(by_game)))
    complete_games = {
        index for index, rows in by_game.items()
        if rows and rows[-1]["game_over"] and rows[-1]["end_reason"] in {"playout", "six_zeros"}
    }
    complete_prefix = []
    for index in expected_indexes:
        if index not in complete_games:
            break
        complete_prefix.append(index)
    complete_games = set(complete_prefix)
    complete_seeds = [int(by_game[i][0]["seed"]) for i in complete_prefix]
    if complete_seeds != list(range(20269778, 20269778 + len(complete_seeds))):
        raise AssertionError(("complete game seeds are not the registered prefix", complete_seeds))
    if any(by_game[i][0]["turn_index"] != 0 for i in complete_prefix):
        raise AssertionError("complete game is missing its opening turn")

    lex = get_cached_lexicon(str(default_lexicon_path()))
    replies = [r for i in complete_prefix for r in by_game[i] if r["agent_id"] == "macondo-simming"]
    search_rows = [r for i in complete_prefix for r in by_game[i] if r["agent_id"] == "search"]
    if not replies or any("acting_rack_before" in row for row in search_rows):
        raise AssertionError("Macondo racks missing or leaked to Mitsake telemetry")
    if any("acting_rack_before" not in row for row in replies):
        raise AssertionError("missing actual Macondo rack")
    cohort_plays = sum(row["move_kind"] == "play" for row in replies)
    if len(complete_games) < 15 or cohort_plays < 200:
        output = {
            "experiment_id": "M-563",
            "status": "FAIL_FEASIBILITY_MINIMUM_COHORT",
            "metrics_computed": False,
            "collection": {"games_scheduled": 20, "games_complete": len(complete_games),
                           "complete_prefix_indices": complete_prefix, "complete_seeds": complete_seeds,
                           "partial_game_indices": [i for i in expected_indexes if i not in complete_games]},
            "macondo_reply_rows": len(replies),
            "legal_play_minimum_observed": cohort_plays,
            "minimums": {"complete_games": 15, "legal_plays": 200},
            "inputs_sha256": {"turns": digest(TURNS)},
        }
        OUT.write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(output, indent=2))
        return

    game_deltas: dict[int, list[float]] = defaultdict(list)
    scores, equities, deltas, regrets = [], [], [], []
    terminal_settlements = 0
    plays = exchanges = 0
    for row in replies:
        board = board_from_rows(row["board_before"])
        after = board_from_rows(row["board_after"])
        rack = rack_from_tokens(row["acting_rack_before"])
        player = int(row["player"])
        if len(rack) != int(row["rack_sizes_before"][player]):
            raise AssertionError(("rack-size mismatch", row["seed"], row["turn_index"]))
        if board.tile_count() + sum(row["rack_sizes_before"]) + int(row["bag_count_before"]) != 100:
            raise AssertionError(("pre-move tile conservation", row["seed"], row["turn_index"]))
        if after.tile_count() + sum(row["rack_sizes_after"]) + int(row["bag_count_after"]) != 100:
            raise AssertionError(("post-move tile conservation", row["seed"], row["turn_index"]))
        if any(after.grid[r][c] != board.grid[r][c] for r in range(15) for c in range(15) if board.grid[r][c] is not None):
            raise AssertionError(("existing board tile changed", row["seed"], row["turn_index"]))
        delta = {
            (r, c, after.grid[r][c].letter, after.grid[r][c].is_blank)
            for r in range(15) for c in range(15)
            if board.grid[r][c] is None and after.grid[r][c] is not None
        }
        legal = generate_plays(board, rack, lex)
        if row["move_kind"] == "play":
            plays += 1
            matches = [m for m in legal if {(p.row, p.col, p.letter, p.is_blank) for p in m.placements} == delta]
            if len(matches) != 1:
                raise AssertionError(("nonunique/illegal applied play", row["seed"], row["turn_index"], len(matches)))
            actual = matches[0]
            expected_draw = int(row["rack_sizes_after"][player]) - (int(row["rack_sizes_before"][player]) - len(delta))
            if expected_draw < 0 or int(row["bag_count_before"]) - int(row["bag_count_after"]) != expected_draw:
                raise AssertionError(("draw transition mismatch", row["seed"], row["turn_index"], expected_draw))
            if int(row["move_score"]) != actual.score:
                if not row["game_over"] or row["end_reason"] != "playout" or int(row["move_score"]) < actual.score:
                    raise AssertionError(("unexplained score delta", row["seed"], row["turn_index"], actual.score, row["move_score"]))
                terminal_settlements += 1
            score_values = np.fromiter((m.score for m in legal), dtype=float)
            equity_values = np.fromiter((equity(board, rack, m, lexicon_name=lex.name) for m in legal), dtype=float)
            score_rank = float(np.mean(score_values <= actual.score))
            equity_rank = float(np.mean(equity_values <= equity(board, rack, actual, lexicon_name=lex.name)))
            difference = equity_rank - score_rank
            regrets.append(max(move.score for move in legal) - actual.score)
            game_deltas[int(row["game_index"])].append(difference)
            scores.append(score_rank)
            equities.append(equity_rank)
            deltas.append(difference)
        elif row["move_kind"] == "exchange":
            exchanges += 1
            text = row["move_notation"].split(" ", 1)[1] if " " in row["move_notation"] else ""
            if (not text or Counter(ch.upper() for ch in text) - Counter(t.token().upper() for t in rack)
                    or int(row["bag_count_before"]) < 7 or row["bag_count_before"] != row["bag_count_after"]
                    or board.tile_count() != after.tile_count() or int(row["move_score"]) != 0):
                raise AssertionError(("invalid exchange", row["seed"], row["turn_index"], row["move_notation"]))
        elif row["move_kind"] == "pass":
            if delta or int(row["move_score"]) != 0:
                raise AssertionError(("invalid pass transition", row["seed"], row["turn_index"]))
        else:
            raise AssertionError(("unknown action kind", row["seed"], row["turn_index"], row["move_kind"]))

    n = len(deltas)
    status = "PASS_MINIMUM_COHORT" if len(complete_games) >= 15 and n >= 200 else "FAIL_FEASIBILITY_MINIMUM_COHORT"
    ci = cluster_ci(game_deltas) if game_deltas else None
    mean_delta = float(np.mean([np.mean(v) for v in game_deltas.values()])) if game_deltas else None
    lower = ci["mean_rank_delta_ci95"][0] if ci else None
    upper = ci["mean_rank_delta_ci95"][1] if ci else None
    output = {
        "experiment_id": "M-563",
        "status": status,
        "interpretation": "fresh-cohort opponent action-rank calibration only; no strength claim",
        "collection": {"games_scheduled": 20, "games_complete": len(complete_games), "complete_prefix_indices": complete_prefix,
                       "complete_seeds": complete_seeds, "partial_game_indices": [i for i in expected_indexes if i not in complete_games]},
        "macondo_reply_rows": len(replies),
        "plays": plays,
        "exchanges": exchanges,
        "primary": {
            "metric": "actual static-equity percentile rank minus immediate-score percentile rank",
            "play_observations": n,
            "mean_game_weighted_rank_difference": mean_delta,
            "game_cluster_bootstrap": ci,
            "support_rule_lower_ci_gt_0_05": bool(lower is not None and lower > 0.05),
            "falsification_rule_upper_ci_le_0": bool(upper is not None and upper <= 0.0),
        },
        "descriptives": {
            "mean_score_rank": float(np.mean(scores)) if scores else None,
            "median_score_rank": float(np.median(scores)) if scores else None,
            "mean_static_equity_rank": float(np.mean(equities)) if equities else None,
            "median_static_equity_rank": float(np.median(equities)) if equities else None,
            "mean_immediate_score_regret": float(np.mean(regrets)) if regrets else None,
            "median_immediate_score_regret": float(np.median(regrets)) if regrets else None,
        },
        "integrity": {
            "unique_legal_play_reconstructions": plays,
            "terminal_playout_settlements_separated": terminal_settlements,
            "rack_leak_rows": sum("acting_rack_before" in r for r in search_rows),
            "tile_conservation_checked_replies": len(replies),
        },
        "inputs_sha256": {"turns": digest(TURNS)},
        "elapsed_seconds": time.perf_counter() - started,
        "observations": [{"game_index": int(r["game_index"]), "seed": int(r["seed"]), "turn_index": int(r["turn_index"]),
                          "score_rank": float(s), "static_equity_rank": float(e), "rank_difference": float(d)}
                         for r, s, e, d in zip([r for r in replies if r["move_kind"] == "play"], scores, equities, deltas)],
    }
    OUT.write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in output.items() if k != "observations"}, indent=2))


if __name__ == "__main__":
    main()
