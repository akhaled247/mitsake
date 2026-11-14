"""M564 exploratory grouped-CV choice-model comparison on the frozen M563 cohort."""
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
TURNS = EXP / "bench-external" / "M-563_macondo_simming_20269778_20games_turns.jsonl"
OUT = EXP / "M-564_softmax_reply_policy_cv_results.json"
ANALYSIS_FREEZE = EXP / "M-564_analysis_freeze.json"
LAMBDAS = (0.0, 0.25, 0.5, 0.75, 1.0)
TEMPERATURES = (1.0, 2.0, 4.0, 8.0, 16.0, 32.0, 64.0, 128.0)
BOOTSTRAP_REPS = 20_000
BOOTSTRAP_SEED = 564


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


def fit_model(rows: list[dict], *, include_equity: bool) -> dict:
    candidates = []
    for lam in (LAMBDAS if include_equity else (0.0,)):
        for temperature in TEMPERATURES:
            total = 0.0
            for row in rows:
                utility = (1.0 - lam) * row["scores"] + lam * row["equities"]
                total += log_probability(utility, row["chosen"], temperature)
            candidates.append((total, lam, temperature))
    total, lam, temperature = max(candidates, key=lambda item: (item[0], -item[1], -item[2]))
    return {"train_log_likelihood": float(total), "lambda": float(lam), "temperature": float(temperature)}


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
        raise AssertionError(("expected exactly twenty complete M563 game indices", sorted(by_game)))
    if any(not rows[-1]["game_over"] for rows in by_game.values()):
        raise AssertionError("M563 cohort contains a nonterminal game")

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

    folds = []
    game_log_deltas: dict[int, list[float]] = defaultdict(list)
    for fold in range(5):
        train = [row for row in rows if row["game_index"] % 5 != fold]
        test = [row for row in rows if row["game_index"] % 5 == fold]
        score_model = fit_model(train, include_equity=False)
        mixed_model = fit_model(train, include_equity=True)
        for row in test:
            score_u = row["scores"]
            mixed_u = (1.0 - mixed_model["lambda"]) * row["scores"] + mixed_model["lambda"] * row["equities"]
            score_ll = log_probability(score_u, row["chosen"], score_model["temperature"])
            mixed_ll = log_probability(mixed_u, row["chosen"], mixed_model["temperature"])
            game_log_deltas[row["game_index"]].append(mixed_ll - score_ll)
        folds.append({"fold": fold, "held_out_games": sorted({r["game_index"] for r in test}),
                      "training_plays": len(train), "held_out_plays": len(test),
                      "score_only_model": score_model, "mixed_model": mixed_model})

    game_ids = sorted(game_log_deltas)
    game_means = np.asarray([np.mean(game_log_deltas[g]) for g in game_ids], dtype=float)
    rng = np.random.default_rng(BOOTSTRAP_SEED)
    boot = np.empty(BOOTSTRAP_REPS)
    for i in range(BOOTSTRAP_REPS):
        boot[i] = rng.choice(game_means, size=len(game_means), replace=True).mean()
    ci = [float(v) for v in np.quantile(boot, [0.025, 0.975])]
    mean_improvement = float(game_means.mean())
    output = {
        "experiment_id": "M-564",
        "status": "EXPLORATORY_GROUPED_CV_COMPLETE",
        "interpretation": "exploratory model selection only; no independent confirmation or strength claim",
        "dataset": "M563 only; 20 complete Macondo v0.13.9 SIMMING_BOT 12-second-context games",
        "turn_stream_sha256": digest(TURNS),
        "analysis_freeze_sha256": digest(ANALYSIS_FREEZE),
        "plays": len(rows),
        "exchanges_excluded": exchange_count,
        "terminal_playout_settlements_separated": settlement_count,
        "primary": {"mean_per_game_heldout_loglikelihood_gain_nats_per_play": mean_improvement,
                    "game_cluster_bootstrap_ci95": ci,
                    "support_lower_ci_gt_0_05": ci[0] > 0.05,
                    "falsification_upper_ci_le_0": ci[1] <= 0.0},
        "grouped_folds": folds,
        "per_game_heldout_mean_loglikelihood_gain": {str(g): float(np.mean(game_log_deltas[g])) for g in game_ids},
        "descriptive_mean_score_regret": float(np.mean([r["best_score"] - r["actual_score"] for r in rows])),
        "inputs_sha256": {"turns": digest(TURNS)},
        "elapsed_seconds": time.perf_counter() - started,
    }
    OUT.write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in output.items() if k not in {"grouped_folds", "per_game_heldout_mean_loglikelihood_gain"}}, indent=2))


if __name__ == "__main__":
    main()
