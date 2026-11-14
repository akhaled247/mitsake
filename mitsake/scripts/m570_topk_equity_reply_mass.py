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
TURNS = EXP / "bench-external" / "M-569_macondo_simming_20269898_40games_turns.jsonl"
OUT = EXP / "M-570_topk_equity_reply_mass_results.json"
ANALYSIS_FREEZE = EXP / "M-570_analysis_freeze.json"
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
    if sorted(by_game) != list(range(40)):
        raise AssertionError(("expected exactly twenty complete M565 game indices", sorted(by_game)))
    if any(not rows[-1]["game_over"] for rows in by_game.values()):
        raise AssertionError("M565 cohort contains a nonterminal game")

    lex = get_cached_lexicon(str(default_lexicon_path()))
    rows: list[dict] = []
    exchange_count = 0
    settlement_count = 0
    for game_id in range(40):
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

    ks = (4, 8, 16, 32)
    game_rows: dict[int, list[dict]] = defaultdict(list)
    covered_counts = {k: 0 for k in ks}
    for row in rows:
        utilities = row["equities"] / 4.0
        maximum = float(np.max(utilities))
        weights = np.exp(utilities - maximum)
        full_logz = maximum + float(np.log(weights.sum()))
        order = np.argsort(-utilities)
        actual_position = int(np.where(order == row["chosen"])[0][0])
        per_k = {}
        for k in ks:
            selected = order[:min(k, len(order))]
            mass = float(weights[selected].sum() / weights.sum())
            covered = actual_position < k
            if covered:
                covered_counts[k] += 1
                conditional_logp = float(utilities[row["chosen"]] - (maximum + np.log(weights[selected].sum())))
            else:
                conditional_logp = None
            per_k[str(k)] = {"mass": mass, "covered": covered, "conditional_logp_if_covered": conditional_logp}
        game_rows[row["game_index"]].append({"turn_index": row["turn_index"], "per_k": per_k})

    summaries = {}
    for k in ks:
        game_mass = []
        game_coverage = []
        covered_ll = []
        for game_id, observations in game_rows.items():
            game_mass.append(float(np.mean([o["per_k"][str(k)]["mass"] for o in observations])))
            game_coverage.append(float(np.mean([o["per_k"][str(k)]["covered"] for o in observations])))
            selected_ll = [o["per_k"][str(k)]["conditional_logp_if_covered"] for o in observations
                           if o["per_k"][str(k)]["conditional_logp_if_covered"] is not None]
            if selected_ll:
                covered_ll.append(float(np.mean(selected_ll)))
        summaries[str(k)] = {
            "mean_game_equal_softmax_mass": float(np.mean(game_mass)),
            "mean_game_action_coverage": float(np.mean(game_coverage)),
            "covered_actions": covered_counts[k],
            "uncovered_actions": len(rows) - covered_counts[k],
            "mean_conditional_logp_on_covered_actions": float(np.mean(covered_ll)) if covered_ll else None,
        }
    output = {
        "experiment_id": "M-570",
        "status": "EXPLORATORY_DIAGNOSTIC_COMPLETE",
        "interpretation": "top-K support compression diagnostic only; no strength claim",
        "dataset": "M569 development traces; Macondo v0.13.9 SIMMING_BOT 12-second context",
        "turn_stream_sha256": digest(TURNS),
        "plays": len(rows),
        "exchanges_excluded": exchange_count,
        "terminal_playout_settlements_separated": settlement_count,
        "reference_model": "all-legal static-equity softmax, temperature 4",
        "top_k_summaries": summaries,
        "game_count": len(game_rows),
        "elapsed_seconds": time.perf_counter() - started,
    }
    OUT.write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(output, indent=2))

if __name__ == "__main__":
    main()
