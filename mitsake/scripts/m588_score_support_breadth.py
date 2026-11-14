"""M588 fresh prospective action-support replication."""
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
TURNS = EXP / "M-588_panel.jsonl"
OUT = EXP / "M-588_equity_score_union_reply_support_results.json"
ANALYSIS_FREEZE = EXP / "M-588_analysis_freeze.json"
BOOTSTRAP_REPS = 20_000
BOOTSTRAP_SEED = 588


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
    if digest(TURNS) != analysis_freeze["turn_stream_sha256"]:
        raise AssertionError("M588 turn-stream hash mismatch")
    seeds = {int(rows[0]["seed"]) for rows in by_game.values() if rows}
    if seeds != set(range(20270138, 20270178)):
        raise AssertionError(("unexpected M588 seed set", sorted(seeds)))
    if sorted(by_game) != list(range(40)):
        raise AssertionError(("expected exactly forty complete M588 game indices", sorted(by_game)))
    if any(not rows[-1]["game_over"] for rows in by_game.values()):
        raise AssertionError("M588 cohort contains a nonterminal game")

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

    if len(rows) < 400:
        raise AssertionError(("M588 requires at least 400 valid Macondo plays", len(rows)))

    game_rows: dict[int, list[dict]] = defaultdict(list)
    set_sizes: list[int] = []
    for row in rows:
        eq_order = np.argsort(-row["equities"])
        score_order = np.argsort(-row["scores"])
        eq_set = set(int(i) for i in eq_order[:4])
        score4_set = set(int(i) for i in score_order[:4])
        score8_set = set(int(i) for i in score_order[:8])
        base_set = eq_set | score4_set
        wide_set = eq_set | score8_set
        if len(wide_set) > 12:
            raise AssertionError(("support exceeds the 12-candidate ceiling", len(wide_set)))
        set_sizes.append(len(wide_set))
        chosen = int(row["chosen"])
        utility = row["equities"] / 4.0
        maximum = float(np.max(utility))
        weights = np.exp(utility - maximum)
        total = float(weights.sum())
        base_idx = np.asarray(sorted(base_set), dtype=int)
        wide_idx = np.asarray(sorted(wide_set), dtype=int)
        base_mass = float(weights[base_idx].sum() / total)
        wide_mass = float(weights[wide_idx].sum() / total)
        full_equity = float(np.dot(weights, row["equities"]) / total)
        base_equity = float(np.dot(weights[base_idx], row["equities"][base_idx]) / weights[base_idx].sum())
        wide_equity = float(np.dot(weights[wide_idx], row["equities"][wide_idx]) / weights[wide_idx].sum())
        base_score = float(np.dot(weights[base_idx], row["scores"][base_idx]) / weights[base_idx].sum())
        wide_score = float(np.dot(weights[wide_idx], row["scores"][wide_idx]) / weights[wide_idx].sum())
        game_rows[row["game_index"]].append({
            "wide_covered": chosen in wide_set, "base_covered": chosen in base_set,
            "wide_mass": wide_mass, "base_mass": base_mass,
            "full_expected_equity": full_equity, "wide_expected_equity": wide_equity,
            "base_expected_equity": base_equity, "wide_expected_score": wide_score,
            "base_expected_score": base_score,
        })
    if sorted(game_rows) != list(range(40)):
        raise AssertionError(("each of 40 games must contribute valid plays", sorted(game_rows)))
    game_deltas = []
    game_mass_deltas = []
    for game_id, observations in sorted(game_rows.items()):
        game_deltas.append(float(np.mean([x["wide_covered"] - x["base_covered"] for x in observations])))
        game_mass_deltas.append(float(np.mean([x["wide_mass"] - x["base_mass"] for x in observations])))
    rng = np.random.default_rng(BOOTSTRAP_SEED)
    boot = np.empty(BOOTSTRAP_REPS)
    values = np.asarray(game_deltas, dtype=float)
    for i in range(len(boot)):
        boot[i] = rng.choice(values, size=len(values), replace=True).mean()
    ci = [float(v) for v in np.quantile(boot, [0.025, 0.975])]
    all_rows = [x for group in game_rows.values() for x in group]
    output = {
        "experiment_id": "M-588", "status": "PASS_FULL_COHORT",
        "interpretation": "fresh support-breadth diagnostic only; no strength claim",
        "dataset": "M588 fresh cohort; Macondo v0.13.9 SIMMING_BOT 24s cap; Mitsake 400ms reserve and cooperative movegen deadline",
        "turn_stream_sha256": digest(TURNS), "plays": len(rows),
        "exchanges_excluded": exchange_count, "terminal_playout_settlements_separated": settlement_count,
        "games": len(game_rows), "primary": {
            "mean_game_coverage_E4S8_minus_E4S4": float(np.mean(values)),
            "game_cluster_bootstrap_ci95": ci,
            "support_lower_ci_gt_0_02": ci[0] > 0.02,
            "falsification_upper_ci_le_0": ci[1] <= 0.0,
        },
        "descriptives": {
            "E4S4_action_coverage": float(np.mean([x["base_covered"] for x in all_rows])),
            "E4S8_action_coverage": float(np.mean([x["wide_covered"] for x in all_rows])),
            "mean_E4S4_softmax_mass": float(np.mean([x["base_mass"] for x in all_rows])),
            "mean_E4S8_softmax_mass": float(np.mean([x["wide_mass"] for x in all_rows])),
            "mean_softmax_mass_gain": float(np.mean(game_mass_deltas)),
            "mean_full_expected_equity": float(np.mean([x["full_expected_equity"] for x in all_rows])),
            "mean_E4S4_expected_equity": float(np.mean([x["base_expected_equity"] for x in all_rows])),
            "mean_E4S8_expected_equity": float(np.mean([x["wide_expected_equity"] for x in all_rows])),
            "mean_E4S4_expected_score": float(np.mean([x["base_expected_score"] for x in all_rows])),
            "mean_E4S8_expected_score": float(np.mean([x["wide_expected_score"] for x in all_rows])),
            "mean_wide_support_size": float(np.mean(set_sizes)), "max_wide_support_size": max(set_sizes),
        },
        "support": {"equity_top4": 4, "score_top4_base": 4, "score_top8_wide": 8, "wide_union_max": 12, "deduplicated": True},
        "bootstrap_replicates": BOOTSTRAP_REPS, "bootstrap_seed": BOOTSTRAP_SEED,
        "elapsed_seconds": time.perf_counter() - started,
    }
    OUT.write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(output, indent=2))

if __name__ == "__main__":
    main()
