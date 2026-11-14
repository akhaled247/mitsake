"""Evaluate a frozen public-rack mixture reply policy on M-352 held-out games."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import random
import statistics
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scrabble_engine.evaluate import equity
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_plays
from scrabble_engine.rules import Placement, score_placements
from scripts.m310_candidate_audit import (
    _actual_key,
    _board,
    _placements_key,
    _public_unseen,
    _rack,
    _with_zero_streaks,
)
from scripts.m314_live_reply_likelihood import (
    _conditioning_mass,
    _raw_score,
    _sample_conditional_rack,
)

HELDOUT_SEEDS = {20266279, 20266280, 20266283, 20266286, 20266290}
LAMBDAS = tuple(round(i / 20, 2) for i in range(21))
TAU = 3.0
WORLDS = 16


def _sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def _seed(seed: int, turn: int) -> int:
    return int.from_bytes(hashlib.sha256(f"M353:{seed}:{turn}".encode("ascii")).digest()[:8], "little")


def _log_softmax_probability(values: list[float], index: int) -> float:
    maximum = max(values)
    denominator = sum(math.exp((value - maximum) / TAU) for value in values)
    return math.exp((values[index] - maximum) / TAU) / denominator


def _reply_row(row: dict, next_search: dict, lexicon, worlds: int, rng: random.Random) -> dict:
    key = _actual_key(row)
    if row.get("move_kind") != "play" or not key:
        raise ValueError("non-play action")
    board = _board(row["board_before"])
    placements = [Placement(r, c, letter, blank) for r, c, letter, blank in key]
    raw_score = _raw_score(row)
    if score_placements(board, placements, lexicon).score != raw_score:
        raise ValueError("notation score mismatch")
    player = int(row["player"])
    own_rack = _rack(next_search["acting_rack_before"])
    pool = _public_unseen(row["board_before"], own_rack)
    rack_size = int(row["rack_sizes_before"][player])
    expected = int(row["bag_count_before"]) + rack_size
    if sum(pool.values()) != expected:
        raise ValueError(f"public unseen count mismatch: {sum(pool.values())} != {expected}")
    required = Counter("?" if blank else letter for _, _, letter, blank in key)
    mass = _conditioning_mass(pool, required, rack_size)
    if mass <= 0:
        raise ValueError("observed play has zero public rack mass")

    p_eq_sum = 0.0
    p_score_sum = 0.0
    action_counts = []
    for _ in range(worlds):
        rack = _sample_conditional_rack(pool, required, rack_size, rng)
        plays = generate_plays(board, rack, lexicon)
        action_index = next((i for i, play in enumerate(plays) if _placements_key(play) == key), None)
        if action_index is None:
            raise ValueError("observed action illegal in conditioned rack")
        if plays[action_index].score != raw_score:
            raise ValueError("generated score differs from notation")
        eq_values = [equity(board, rack, play, lexicon_name=lexicon.name) for play in plays]
        score_values = [float(play.score) for play in plays]
        p_eq_sum += _log_softmax_probability(eq_values, action_index)
        p_score_sum += _log_softmax_probability(score_values, action_index)
        action_counts.append(len(plays))

    p_eq = p_eq_sum / worlds
    p_score = p_score_sum / worlds
    log_probabilities = {
        str(lam): math.log(mass) + math.log(max(lam * p_eq + (1.0 - lam) * p_score, 1e-300))
        for lam in LAMBDAS
    }
    return {
        "seed": int(row["seed"]),
        "game_index": int(row["game_index"]),
        "turn_index": int(row["turn_index"]),
        "heldout": int(row["seed"]) in HELDOUT_SEEDS,
        "move_notation": row["move_notation"],
        "played_tiles": dict(required),
        "rack_size": rack_size,
        "conditioning_mass": mass,
        "worlds": worlds,
        "mean_conditional_p_equity": p_eq,
        "mean_conditional_p_score": p_score,
        "mean_legal_action_count": statistics.mean(action_counts),
        "log_probability_by_lambda": log_probabilities,
    }


def _bootstrap_mean_ci(values: list[float], seed: int, samples: int = 10000) -> list[float] | None:
    if not values:
        return None
    rng = random.Random(seed)
    means = sorted(statistics.mean(rng.choice(values) for _ in values) for _ in range(samples))
    return [means[int(0.025 * samples)], means[min(samples - 1, int(0.975 * samples))]]


def run(trace_path: Path, output_path: Path, lexicon_path: str, worlds: int, wall_cap: float) -> dict:
    games: dict[tuple[int, int], list[dict]] = defaultdict(list)
    with trace_path.open("r", encoding="utf-8") as handle:
        for line in handle:
            if not line.strip():
                continue
            row = json.loads(line)
            if "acting_rack_before" in row and row.get("agent_id") != "search":
                raise ValueError("private rack field present on non-search turn")
            games[(int(row["seed"]), int(row["game_index"]))].append(row)

    expected_seeds = set(range(20266279, 20266299))
    observed_seeds = {seed for seed, _ in games}
    if observed_seeds != expected_seeds or len(games) != 20:
        raise ValueError(f"expected the frozen 20-game cohort; got {len(games)} games and seeds {sorted(observed_seeds)}")
    if not HELDOUT_SEEDS.issubset(observed_seeds):
        raise ValueError("held-out seed set missing")

    lexicon = get_cached_lexicon(lexicon_path)
    rows, exclusions, errors = [], [], []
    scheduled = 0
    started = time.perf_counter()
    cap_reached = False
    for game_key, game_rows in sorted(games.items()):
        ordered = _with_zero_streaks(sorted(game_rows, key=lambda item: int(item["turn_index"])))
        for index, row in enumerate(ordered):
            if row.get("agent_id") != "macondo-simming" or index == 0 or ordered[index - 1].get("agent_id") != "search":
                continue
            scheduled += 1
            if row.get("move_kind") != "play":
                exclusions.append({"seed": game_key[0], "turn_index": row["turn_index"], "reason": "non_play_action"})
                continue
            if index + 1 >= len(ordered) or ordered[index + 1].get("agent_id") != "search":
                exclusions.append({"seed": game_key[0], "turn_index": row["turn_index"], "reason": "no_following_search_rack"})
                continue
            if time.perf_counter() - started >= wall_cap:
                cap_reached = True
                break
            try:
                rows.append(_reply_row(
                    row, ordered[index + 1], lexicon, worlds,
                    random.Random(_seed(game_key[0], int(row["turn_index"]))),
                ))
            except Exception as exc:
                errors.append({"seed": game_key[0], "game_index": game_key[1], "turn_index": row["turn_index"], "error": f"{type(exc).__name__}: {exc}"})
        if cap_reached:
            break

    train_rows = [row for row in rows if not row["heldout"]]
    heldout_rows = [row for row in rows if row["heldout"]]
    train_totals = {
        str(lam): sum(row["log_probability_by_lambda"][str(lam)] for row in train_rows)
        for lam in LAMBDAS
    }
    selected = max(LAMBDAS, key=lambda lam: (train_totals[str(lam)], lam))
    by_game: dict[tuple[int, int], list[dict]] = defaultdict(list)
    for row in heldout_rows:
        by_game[(row["seed"], row["game_index"])].append(row)
    game_deltas = []
    for key, group in sorted(by_game.items()):
        delta = statistics.mean(
            row["log_probability_by_lambda"][str(selected)] - row["log_probability_by_lambda"]["1.0"]
            for row in group
        )
        game_deltas.append({"seed": key[0], "game_index": key[1], "replies": len(group), "delta_nats_per_reply": delta})
    values = [item["delta_nats_per_reply"] for item in game_deltas]
    complete = (
        not cap_reached
        and not errors
        and len(rows) > 0
        and len(train_rows) >= 75
        and len(heldout_rows) >= 25
        and {item["seed"] for item in game_deltas} == HELDOUT_SEEDS
    )
    report = {
        "schema_version": 1,
        "experiment_id": "M-353",
        "purpose": "preregistered held-out public-rack mixture likelihood screen; not strength evidence",
        "trace_path": str(trace_path),
        "trace_sha256": _sha(trace_path),
        "script_sha256": _sha(Path(__file__)),
        "heldout_seeds": sorted(HELDOUT_SEEDS),
        "training_seeds": sorted(expected_seeds - HELDOUT_SEEDS),
        "temperature": TAU,
        "worlds_per_reply": worlds,
        "lambda_grid": list(LAMBDAS),
        "scheduled_replies": scheduled,
        "evaluated_replies": len(rows),
        "training_replies": len(train_rows),
        "heldout_replies": len(heldout_rows),
        "represented_heldout_games": len(by_game),
        "complete": complete,
        "cap_reached": cap_reached,
        "wall_seconds": time.perf_counter() - started,
        "exclusions": exclusions,
        "errors": errors,
        "training_log_likelihood_by_lambda": train_totals,
        "selected_lambda": selected,
        "heldout_game_deltas_vs_equity_baseline": game_deltas,
        "heldout_mean_delta_nats_per_reply": statistics.mean(values) if values else None,
        "heldout_game_bootstrap_ci95": _bootstrap_mean_ci(values, 35301),
        "heldout_positive_games": sum(value > 0 for value in values),
        "heldout_nonnegative_games": sum(value >= 0 for value in values),
        "support_gate": bool(
            complete and selected < 1.0 and values and statistics.mean(values) > 0
            and sum(value >= 0 for value in values) == 5 and sum(value > 0 for value in values) >= 4
        ),
        "reply_rows": rows,
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--turn-jsonl", type=Path, required=True)
    parser.add_argument("--output-json", type=Path, required=True)
    parser.add_argument("--lexicon", default=str(default_lexicon_path()))
    parser.add_argument("--worlds", type=int, default=WORLDS)
    parser.add_argument("--wall-cap-seconds", type=float, default=7200.0)
    args = parser.parse_args()
    result = run(args.turn_jsonl, args.output_json, args.lexicon, args.worlds, args.wall_cap_seconds)
    print(json.dumps({key: value for key, value in result.items() if key != "reply_rows"}, indent=2))
    return 0 if result["complete"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
