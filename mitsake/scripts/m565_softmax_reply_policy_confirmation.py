"""M565 prospective confirmation of fixed softmax reply-choice models."""
from __future__ import annotations

import hashlib
import json
import math
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))
from scrabble_engine.evaluate import equity
from scrabble_engine.board import Board
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_plays
from scrabble_engine.tiles import Tile

EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
TURNS = EXP / "bench-external" / "M-565_macondo_simming_20269798_20games_turns.jsonl"
OUT = EXP / "M-565_softmax_reply_policy_confirmation_results.json"
ANALYSIS_FREEZE = EXP / "M-565_analysis_freeze.json"
BOOTSTRAP_REPS = 20_000
BOOTSTRAP_SEED = 565


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def board_from_rows(rows: list[str]) -> Board:
    if len(rows) != 15 or any(len(row) != 15 for row in rows):
        raise AssertionError("telemetry board must be 15x15")
    board = Board()
    for r, line in enumerate(rows):
        for c, char in enumerate(line):
            if char != ".":
                board.place(r, c, Tile(char.upper(), char.islower()))
    return board


def rack_from_tokens(value: str) -> tuple[Tile, ...]:
    return tuple(Tile("?" if char == "?" else char.upper(), char == "?") for char in value)


def log_probability(utilities: np.ndarray, chosen: int, temperature: float) -> float:
    scaled = utilities / temperature
    maximum = float(np.max(scaled))
    return float(scaled[chosen] - maximum - math.log(float(np.exp(scaled - maximum).sum())))


def main() -> None:
    started = time.perf_counter()
    analysis_freeze = json.loads(ANALYSIS_FREEZE.read_text(encoding="utf-8"))
    for frozen in analysis_freeze["files"]:
        path = ROOT / frozen["path"]
        data = path.read_bytes()
        if hashlib.sha256(data).hexdigest() != frozen["sha256"] or len(data) != frozen["bytes"]:
            raise AssertionError(("analysis freeze mismatch", frozen["path"]))
    turns = [json.loads(line) for line in TURNS.read_text(encoding="utf-8").splitlines() if line.strip()]
    by_game: dict[int, list[dict]] = defaultdict(list)
    for row in turns:
        by_game[int(row["game_index"])].append(row)
    if sorted(by_game) != list(range(20)):
        raise AssertionError(("expected exactly twenty complete M565 game indices", sorted(by_game)))
    if any(not rows[-1]["game_over"] for rows in by_game.values()):
        raise AssertionError("M565 cohort contains a nonterminal game")

    lex = get_cached_lexicon(str(default_lexicon_path()))
    rows: list[dict] = []
    exchange_count = 0
    settlement_count = 0
    for game_id in range(20):
        for row in by_game[game_id]:
            if row["agent_id"] != "macondo-simming":
                if "acting_rack_before" in row:
                    raise AssertionError(("rack leak", row["seed"], row["turn_index"]))
                continue
            if "acting_rack_before" not in row:
                raise AssertionError(("missing Macondo rack", row["seed"], row["turn_index"]))
            if row["move_kind"] == "exchange":
                exchange_count += 1
                board = board_from_rows(row["board_before"])
                after = board_from_rows(row["board_after"])
                rack = rack_from_tokens(row["acting_rack_before"])
                player = int(row["player"])
                exchanged = row["move_notation"].split(" ", 1)[1] if " " in row["move_notation"] else ""
                if (len(rack) != int(row["rack_sizes_before"][player])
                        or board.tile_count() + sum(row["rack_sizes_before"]) + int(row["bag_count_before"]) != 100
                        or after.tile_count() + sum(row["rack_sizes_after"]) + int(row["bag_count_after"]) != 100
                        or not exchanged
                        or Counter(ch.upper() for ch in exchanged) - Counter(t.token().upper() for t in rack)
                        or int(row["bag_count_before"]) < 7
                        or int(row["bag_count_before"]) != int(row["bag_count_after"])
                        or board.tile_count() != after.tile_count()
                        or int(row["move_score"]) != 0):
                    raise AssertionError(("invalid exchange transition", row["seed"], row["turn_index"]))
                continue
            if row["move_kind"] != "play":
                continue
            board = board_from_rows(row["board_before"])
            after = board_from_rows(row["board_after"])
            rack = rack_from_tokens(row["acting_rack_before"])
            player = int(row["player"])
            if (len(rack) != int(row["rack_sizes_before"][player])
                    or board.tile_count() + sum(row["rack_sizes_before"]) + int(row["bag_count_before"]) != 100
                    or after.tile_count() + sum(row["rack_sizes_after"]) + int(row["bag_count_after"]) != 100):
                raise AssertionError(("rack/tile conservation", row["seed"], row["turn_index"]))
            delta = {
                (r, c, after.grid[r][c].letter, after.grid[r][c].is_blank)
                for r in range(15) for c in range(15)
                if board.grid[r][c] is None and after.grid[r][c] is not None
            }
            legal = generate_plays(board, rack, lex)
            matches = [m for m in legal if {(p.row, p.col, p.letter, p.is_blank) for p in m.placements} == delta]
            if len(matches) != 1:
                raise AssertionError(("applied play did not replay uniquely", row["seed"], row["turn_index"], len(matches)))
            actual = matches[0]
            if int(row["move_score"]) != actual.score:
                if not row["game_over"] or row["end_reason"] != "playout" or int(row["move_score"]) < actual.score:
                    raise AssertionError(("unexplained score delta", row["seed"], row["turn_index"]))
                settlement_count += 1
            expected_draw = int(row["rack_sizes_after"][player]) - (int(row["rack_sizes_before"][player]) - len(delta))
            if expected_draw < 0 or int(row["bag_count_before"]) - int(row["bag_count_after"]) != expected_draw:
                raise AssertionError(("bag draw mismatch", row["seed"], row["turn_index"]))
            scores = np.asarray([m.score for m in legal], dtype=float)
            equities = np.asarray([equity(board, rack, m, lexicon_name=lex.name) for m in legal], dtype=float)
            actual_key = {(p.row, p.col, p.letter, p.is_blank) for p in actual.placements}
            chosen = next(i for i, move in enumerate(legal)
                          if {(p.row, p.col, p.letter, p.is_blank) for p in move.placements} == actual_key)
            rows.append({"game_index": game_id, "seed": int(row["seed"]), "turn_index": int(row["turn_index"]),
                         "scores": scores, "equities": equities, "chosen": chosen, "actual_score": actual.score,
                         "best_score": max(m.score for m in legal)})

    game_log_deltas: dict[int, list[float]] = defaultdict(list)
    treatment_ll = []
    control_ll = []
    regrets = []
    for row in rows:
        treatment_ll.append(log_probability(row["equities"], row["chosen"], 4.0))
        control_ll.append(log_probability(row["scores"], row["chosen"], 8.0))
        game_log_deltas[row["game_index"]].append(treatment_ll[-1] - control_ll[-1])
        regrets.append(row["best_score"] - row["actual_score"])
    game_ids = sorted(game_log_deltas)
    game_means = np.asarray([np.mean(game_log_deltas[g]) for g in game_ids], dtype=float)
    rng = np.random.default_rng(565)
    boot = np.empty(20_000)
    for i in range(len(boot)):
        boot[i] = rng.choice(game_means, size=len(game_means), replace=True).mean()
    ci = [float(v) for v in np.quantile(boot, [0.025, 0.975])]
    mean_improvement = float(game_means.mean())
    output = {
        "experiment_id": "M-565",
        "status": "PASS_MINIMUM_COHORT",
        "interpretation": "prospective action-likelihood confirmation only; no strength claim",
        "dataset": "M565 fresh cohort; Macondo v0.13.9 SIMMING_BOT 12-second context",
        "turn_stream_sha256": digest(TURNS),
        "plays": len(rows),
        "exchanges_excluded": exchange_count,
        "terminal_playout_settlements_separated": settlement_count,
        "fixed_models": {"treatment": "softmax(static_equity / 4)", "control": "softmax(score / 8)"},
        "primary": {
            "mean_per_game_heldout_loglikelihood_gain_nats_per_play": mean_improvement,
            "game_cluster_bootstrap_ci95": ci,
            "support_lower_ci_gt_0_05": ci[0] > 0.05,
            "falsification_upper_ci_le_0": ci[1] <= 0.0,
        },
        "descriptives": {
            "mean_treatment_log_probability": float(np.mean(treatment_ll)),
            "mean_control_log_probability": float(np.mean(control_ll)),
            "mean_immediate_score_regret": float(np.mean(regrets)),
            "median_immediate_score_regret": float(np.median(regrets)),
            "games_with_positive_mean_gain": sum(float(np.mean(game_log_deltas[g])) > 0 for g in game_ids),
        },
        "per_game_mean_loglikelihood_gain": {str(g): float(np.mean(game_log_deltas[g])) for g in game_ids},
        "inputs_sha256": {"turns": digest(TURNS)},
        "elapsed_seconds": time.perf_counter() - started,
    }
    OUT.write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(output, indent=2))

if __name__ == "__main__":
    main()
