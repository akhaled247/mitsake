"""Fit a public-only latent-rack reply-choice likelihood with grouped validation."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import random
import re
import statistics
import sys
import time
from collections import Counter, defaultdict
from math import comb
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scrabble_engine.evaluate import equity
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_plays
from scrabble_engine.rules import Placement, score_placements
from scrabble_engine.tiles import Tile
from scripts.m310_candidate_audit import _actual_key, _board, _placements_key, _public_unseen, _rack, _with_zero_streaks

TEMPERATURES = (0.5, 1, 2, 3, 4, 6, 8, 12, 16, 24, 32, 48, 64, 96, 128)


def _played_counts(key) -> Counter:
    return Counter("?" if blank else letter for _, _, letter, blank in key)


def _raw_score(row: dict) -> int:
    match = re.search(r"\s(-?\d+)$", str(row["move_notation"]))
    if match is None:
        raise ValueError("move notation lacks a trailing score")
    return int(match.group(1))


def _conditioning_mass(pool: Counter, required: Counter, rack_size: int) -> float:
    total = sum(pool.values())
    if rack_size < sum(required.values()) or rack_size > total:
        return 0.0
    dp = [0] * (rack_size + 1)
    dp[0] = 1
    for token, available in pool.items():
        minimum = int(required.get(token, 0))
        if minimum > available:
            return 0.0
        updated = [0] * (rack_size + 1)
        for used, ways in enumerate(dp):
            if not ways:
                continue
            for take in range(minimum, min(available, rack_size - used) + 1):
                updated[used + take] += ways * comb(available, take)
        dp = updated
    return dp[rack_size] / comb(total, rack_size)


def _sample_conditional_rack(pool: Counter, required: Counter, rack_size: int, rng: random.Random) -> tuple[Tile, ...]:
    remainder = pool.copy()
    for token, amount in required.items():
        remainder[token] -= amount
        if remainder[token] < 0:
            raise ValueError("played tiles exceed public unseen counts")
        if remainder[token] == 0:
            del remainder[token]
    missing = rack_size - sum(required.values())
    expanded = [token for token, count in sorted(remainder.items()) for _ in range(count)]
    tokens = list(required.elements()) + rng.sample(expanded, missing)
    return tuple(Tile("?", True) if token == "?" else Tile(token) for token in tokens)


def _reply_seed(seed: int, turn: int) -> int:
    raw = f"M314:{seed}:{turn}".encode("ascii")
    return int.from_bytes(hashlib.sha256(raw).digest()[:8], "little")


def _reply_likelihoods(row: dict, next_search: dict, lexicon, worlds: int, rng: random.Random) -> dict:
    key = _actual_key(row)
    if row["move_kind"] != "play" or not key:
        raise ValueError("non-play action")
    board = _board(row["board_before"])
    placements = [Placement(r, c, letter, blank) for r, c, letter, blank in key]
    raw_score = _raw_score(row)
    if score_placements(board, placements, lexicon).score != raw_score:
        raise ValueError("raw move score differs from live notation")
    player = int(row["player"])
    own_rack = _rack(next_search["acting_rack_before"])
    pool = _public_unseen(row["board_before"], own_rack)
    rack_size = int(row["rack_sizes_before"][player])
    expected = int(row["bag_count_before"]) + rack_size
    if sum(pool.values()) != expected:
        raise ValueError(f"unseen count {sum(pool.values())} != bag+rack {expected}")
    required = _played_counts(key)
    mass = _conditioning_mass(pool, required, rack_size)
    if mass <= 0.0:
        raise ValueError("observed played-tile set has zero public rack probability")

    conditional_probability_sums = {tau: 0.0 for tau in TEMPERATURES}
    uniform_probability_sum = 0.0
    legal_move_counts = []
    world_count = 0
    for _ in range(worlds):
        rack = _sample_conditional_rack(pool, required, rack_size, rng)
        plays = generate_plays(board, rack, lexicon)
        actual_index = next((i for i, move in enumerate(plays) if _placements_key(move) == key), None)
        if actual_index is None:
            raise ValueError("observed action is illegal in a rack conditioned on its played tiles")
        if plays[actual_index].score != raw_score:
            raise ValueError("generated observed-move score differs from notation")
        values = [equity(board, rack, move, lexicon_name=lexicon.name) for move in plays]
        actual_value = values[actual_index]
        max_value = max(values)
        for tau in TEMPERATURES:
            denominator = sum(math.exp((value - max_value) / tau) for value in values)
            conditional_probability_sums[tau] += math.exp((actual_value - max_value) / tau) / denominator
        uniform_probability_sum += 1.0 / len(plays)
        legal_move_counts.append(len(plays))
        world_count += 1

    conditional_means = {str(tau): value / world_count for tau, value in conditional_probability_sums.items()}
    log_probabilities = {
        str(tau): math.log(mass) + math.log(max(value, 1e-300))
        for tau, value in conditional_means.items()
    }
    uniform_mean = uniform_probability_sum / world_count
    return {
        "seed": int(row["seed"]),
        "game_index": int(row["game_index"]),
        "turn_index": int(row["turn_index"]),
        "bag_count": int(row["bag_count_before"]),
        "played_tiles": dict(required),
        "rack_size": rack_size,
        "conditioning_mass": mass,
        "worlds": world_count,
        "mean_conditional_choice_probability": conditional_means,
        "log_probability_by_temperature": log_probabilities,
        "uniform_log_probability": math.log(mass) + math.log(max(uniform_mean, 1e-300)),
        "legal_move_count_mean": statistics.mean(legal_move_counts),
    }


def _bootstrap_mean_ci(values: list[float], seed: int, samples: int = 10000) -> list[float] | None:
    if not values:
        return None
    rng = random.Random(seed)
    means = sorted(statistics.mean(rng.choice(values) for _ in values) for _ in range(samples))
    return [means[int(0.025 * samples)], means[min(samples - 1, int(0.975 * samples))]]


def audit(trace_path: Path, output_path: Path, lexicon_path: str, worlds: int, wall_cap_seconds: float) -> dict:
    games: dict[tuple[int, int], list[dict]] = defaultdict(list)
    with trace_path.open("r", encoding="utf-8") as handle:
        for line in handle:
            row = json.loads(line)
            games[(int(row["seed"]), int(row["game_index"]))].append(row)
    lexicon = get_cached_lexicon(lexicon_path)
    rows = []
    exclusions = []
    started = time.perf_counter()
    scheduled = 0
    cap_reached = False
    for game_key, game_rows in games.items():
        game_rows = _with_zero_streaks(sorted(game_rows, key=lambda item: int(item["turn_index"])))
        for index, row in enumerate(game_rows):
            if row.get("agent_id") != "macondo-simming" or index == 0 or game_rows[index - 1].get("agent_id") != "search":
                continue
            scheduled += 1
            if row.get("move_kind") != "play":
                exclusions.append({"seed": game_key[0], "turn_index": int(row["turn_index"]), "reason": "non_play_action"})
                continue
            if index + 1 >= len(game_rows) or game_rows[index + 1].get("agent_id") != "search":
                exclusions.append({"seed": game_key[0], "turn_index": int(row["turn_index"]), "reason": "no_following_search_rack"})
                continue
            if time.perf_counter() - started >= wall_cap_seconds:
                cap_reached = True
                break
            try:
                rows.append(_reply_likelihoods(
                    row,
                    game_rows[index + 1],
                    lexicon,
                    worlds,
                    random.Random(_reply_seed(game_key[0], int(row["turn_index"]))),
                ))
            except Exception as exc:
                exclusions.append({"seed": game_key[0], "turn_index": int(row["turn_index"]), "reason": f"{type(exc).__name__}: {exc}"})
        if cap_reached:
            break

    by_game: dict[tuple[int, int], list[dict]] = defaultdict(list)
    for row in rows:
        by_game[(row["seed"], row["game_index"])].append(row)
    folds = []
    differences_tau6, differences_uniform = [], []
    complete = len(rows) == 218 and not cap_reached and len(by_game) == 20
    if complete:
        for heldout_key, test_rows in by_game.items():
            train_rows = [row for key, group in by_game.items() if key != heldout_key for row in group]
            train_totals = {
                str(tau): sum(row["log_probability_by_temperature"][str(tau)] for row in train_rows)
                for tau in TEMPERATURES
            }
            best_tau = max(TEMPERATURES, key=lambda tau: (train_totals[str(tau)], -TEMPERATURES.index(tau)))
            fitted = statistics.mean(row["log_probability_by_temperature"][str(best_tau)] for row in test_rows)
            fixed6 = statistics.mean(row["log_probability_by_temperature"]["6"] for row in test_rows)
            uniform = statistics.mean(row["uniform_log_probability"] for row in test_rows)
            differences_tau6.append(fitted - fixed6)
            differences_uniform.append(fitted - uniform)
            folds.append({
                "heldout_seed": heldout_key[0],
                "heldout_game_index": heldout_key[1],
                "reply_count": len(test_rows),
                "selected_temperature": best_tau,
                "heldout_log_likelihood_per_reply": fitted,
                "fixed_tau6_log_likelihood_per_reply": fixed6,
                "uniform_log_likelihood_per_reply": uniform,
                "delta_vs_tau6": fitted - fixed6,
                "delta_vs_uniform": fitted - uniform,
            })
    report = {
        "schema_version": 1,
        "experiment_id": "M-314",
        "purpose": "Exploratory reply-choice calibration; not a strength estimate",
        "trace_path": str(trace_path),
        "worlds_per_reply": worlds,
        "temperature_grid": list(TEMPERATURES),
        "scheduled_replies": scheduled,
        "evaluated_replies": len(rows),
        "represented_games": len(by_game),
        "complete": complete,
        "cap_reached": cap_reached,
        "wall_seconds": time.perf_counter() - started,
        "exclusions": exclusions,
        "leave_one_game_out_folds": folds,
        "mean_delta_vs_tau6": statistics.mean(differences_tau6) if differences_tau6 else None,
        "delta_vs_tau6_game_bootstrap_ci95": _bootstrap_mean_ci(differences_tau6, 31401),
        "mean_delta_vs_uniform": statistics.mean(differences_uniform) if differences_uniform else None,
        "delta_vs_uniform_game_bootstrap_ci95": _bootstrap_mean_ci(differences_uniform, 31402),
        "positive_folds_vs_tau6": sum(value > 0 for value in differences_tau6),
        "positive_folds_vs_uniform": sum(value > 0 for value in differences_uniform),
        "reply_likelihoods": rows,
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--turn-jsonl", type=Path, required=True)
    parser.add_argument("--output-json", type=Path, required=True)
    parser.add_argument("--lexicon", default=str(default_lexicon_path()))
    parser.add_argument("--worlds", type=int, default=64)
    parser.add_argument("--wall-cap-seconds", type=float, default=7200.0)
    args = parser.parse_args()
    result = audit(args.turn_jsonl, args.output_json, args.lexicon, args.worlds, args.wall_cap_seconds)
    print(json.dumps({key: value for key, value in result.items() if key != "reply_likelihoods"}, indent=2))
    return 0 if result["complete"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
