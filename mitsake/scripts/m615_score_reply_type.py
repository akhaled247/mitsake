"""Score frozen M615 sequential reply-type predictions on one split."""
from __future__ import annotations

import argparse
import collections
import hashlib
import json
import math
import statistics
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
import sys

sys.path.insert(0, str(ROOT / "mitsake"))

from scrabble_engine.board import Board
from scrabble_engine.evaluate import equity
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_plays
from scrabble_engine.tiles import Tile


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


def log_softmax(values: np.ndarray, temperature: float) -> np.ndarray:
    scaled = values / temperature
    maximum = float(np.max(scaled))
    return scaled - maximum - math.log(float(np.exp(scaled - maximum).sum()))


def placement_id(move) -> frozenset[tuple[int, int, str, bool]]:
    return frozenset((p.row, p.col, p.letter, p.is_blank) for p in move.placements)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=("development", "confirmation"))
    args = parser.parse_args()
    start, stop = (20270493, 20270512) if args.stage == "development" else (20270513, 20270532)
    prefix = f"M-615_reply_type_{args.stage}_{start}_{stop}"
    turns_path = EXP / "bench-external" / f"{prefix}_turns.jsonl"
    panel_path = EXP / "bench-external" / f"{prefix}.json"
    out_path = EXP / f"{prefix}_scoring.json"
    if not turns_path.is_file() or not panel_path.is_file() or out_path.exists():
        raise SystemExit("M615 stage inputs missing or scoring output already exists")
    started = time.perf_counter()
    panel = json.loads(panel_path.read_text(encoding="utf-8"))
    if panel.get("scheduled_games") != 20 or panel.get("truncated_games", 0) != 0:
        raise AssertionError("panel manifest is incomplete or has truncated games")
    turns = [json.loads(line) for line in turns_path.read_text(encoding="utf-8").splitlines() if line.strip()]
    by_game: dict[int, list[dict]] = collections.defaultdict(list)
    for row in turns:
        by_game[int(row["game_index"])].append(row)
    if sorted(by_game) != list(range(20)) or any(not rows[-1]["game_over"] for rows in by_game.values()):
        raise AssertionError("expected exactly twenty complete terminal game groups")

    lex = get_cached_lexicon(str(default_lexicon_path()))
    game_rows: dict[int, list[dict]] = collections.defaultdict(list)
    exclusions = collections.Counter()
    replayed = 0
    rack_leaks = 0
    for game_id in range(20):
        for row in by_game[game_id]:
            is_macondo = row["agent_id"] == "macondo-simming"
            if not is_macondo:
                rack_leaks += "acting_rack_before" in row
                continue
            if row.get("move_kind") == "exchange":
                exclusions["exchange"] += 1
                continue
            if row.get("move_kind") != "play":
                exclusions["non_play"] += 1
                continue
            if "acting_rack_before" not in row:
                raise AssertionError(("missing post-choice Macondo rack", row["seed"], row["turn_index"]))
            board = board_from_rows(row["board_before"])
            after = board_from_rows(row["board_after"])
            rack = rack_from_tokens(row["acting_rack_before"])
            player = int(row["player"])
            if len(rack) != int(row["rack_sizes_before"][player]):
                raise AssertionError(("rack size mismatch", row["seed"], row["turn_index"]))
            if board.tile_count() + sum(row["rack_sizes_before"]) + int(row["bag_count_before"]) != 100:
                raise AssertionError(("pre-move tile conservation", row["seed"], row["turn_index"]))
            if after.tile_count() + sum(row["rack_sizes_after"]) + int(row["bag_count_after"]) != 100:
                raise AssertionError(("post-move tile conservation", row["seed"], row["turn_index"]))
            added = frozenset(
                (r, c, after.grid[r][c].letter, after.grid[r][c].is_blank)
                for r in range(15) for c in range(15)
                if board.grid[r][c] is None and after.grid[r][c] is not None
            )
            legal = generate_plays(board, rack, lex)
            matches = [i for i, move in enumerate(legal) if placement_id(move) == added]
            if len(matches) != 1:
                raise AssertionError(("played move not uniquely legal", row["seed"], row["turn_index"], len(matches)))
            actual = legal[matches[0]]
            if int(row["move_score"]) != actual.score and not (
                row["game_over"] and row.get("end_reason") == "playout" and int(row["move_score"]) >= actual.score
            ):
                raise AssertionError(("move score mismatch", row["seed"], row["turn_index"]))
            equities = np.asarray([equity(board, rack, move, lexicon_name=lex.name) for move in legal], dtype=float)
            scores = np.asarray([move.score for move in legal], dtype=float)
            idx = matches[0]
            logq = np.stack((log_softmax(scores, 8.0), log_softmax(equities, 4.0), log_softmax(equities, 8.0)))
            game_rows[game_id].append({
                "seed": int(row["seed"]),
                "turn_index": int(row["turn_index"]),
                "chosen": idx,
                "logq_chosen": logq[:, idx].tolist(),
            })
            replayed += 1
    if rack_leaks:
        raise AssertionError(f"{rack_leaks} search-seat rows contain a forbidden rack")

    per_game = {}
    posterior_entropy = []
    for game_id, plays in sorted(game_rows.items()):
        logw = np.full(3, -math.log(3.0), dtype=float)
        gains = []
        for play in plays:
            logq = np.asarray(play["logq_chosen"], dtype=float)
            maximum = float(np.max(logw + logq))
            mixture_logp = maximum + math.log(float(np.exp(logw + logq - maximum).sum()))
            gains.append(mixture_logp - float(logq[1]))
            updated = logw + logq
            updated -= float(np.max(updated))
            normalizer = math.log(float(np.exp(updated).sum()))
            logw = updated - normalizer
            weights = np.exp(logw)
            posterior_entropy.append(float(-np.sum(weights * logw)))
        per_game[str(game_id)] = {
            "seed": plays[0]["seed"],
            "eligible_plays": len(plays),
            "mean_log_score_gain_nats_per_play": float(np.mean(gains)) if gains else None,
        }
    eligible_games = [v["mean_log_score_gain_nats_per_play"] for v in per_game.values() if v["eligible_plays"]]
    eligible_plays = sum(v["eligible_plays"] for v in per_game.values())
    rng = np.random.default_rng(615)
    game_means = np.asarray(eligible_games, dtype=float)
    boot = np.empty(20_000, dtype=float)
    for i in range(len(boot)):
        boot[i] = float(rng.choice(game_means, size=len(game_means), replace=True).mean())
    ci = [float(x) for x in np.quantile(boot, [0.025, 0.975])]
    mean_gain = float(game_means.mean())
    minimum = len(game_means) >= 15 and eligible_plays >= 200
    if args.stage == "development":
        advance = minimum and mean_gain >= 0.02
        status = "PASS_ADVANCE_TO_CONFIRMATION" if advance else "FAIL_DO_NOT_COLLECT_CONFIRMATION"
    else:
        support = minimum and ci[0] > 0.02
        falsified = minimum and ci[1] <= 0.0
        status = "CONFIRMED_PREDICTIVE_GAIN" if support else "EVIDENCE_AGAINST_ADAPTIVE_MIXTURE" if falsified else "INCONCLUSIVE_OR_INFEASIBLE"
    output = {
        "experiment_id": "M-615",
        "stage": args.stage,
        "status": status,
        "interpretation": "offline action prediction only; no strength inference",
        "turn_stream_sha256": digest(turns_path),
        "panel_sha256": digest(panel_path),
        "games": len(game_means),
        "eligible_plays": eligible_plays,
        "replayed_legal_plays": replayed,
        "excluded_actions": dict(exclusions),
        "rack_leaks_on_search_rows": rack_leaks,
        "mean_game_cluster_log_score_gain_nats_per_play": mean_gain,
        "game_cluster_bootstrap_ci95": ci,
        "development_point_gate": mean_gain >= 0.02 if args.stage == "development" else None,
        "confirmation_lower_bound_gate": ci[0] > 0.02 if args.stage == "confirmation" else None,
        "mean_posterior_entropy_nats": float(np.mean(posterior_entropy)) if posterior_entropy else None,
        "per_game": per_game,
        "elapsed_seconds": time.perf_counter() - started,
    }
    out_path.write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
