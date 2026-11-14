"""Retrospective hidden-rack calibration diagnostic on frozen M527 traces."""

from __future__ import annotations

import json
import os
import random
import statistics
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
os.environ["SCRABBLE_ENGINE"] = "rust"

from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import Move
from scrabble_engine.opponent_belief import update_rack_posterior
from scrabble_engine.rules import Placement
from scrabble_engine.tiles import rack_token


EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
OUTPUT = EXP / "M-528_retry1_macondo_rack_posterior_calibration.json"
RESULTS = EXP / "M-528_retry1_macondo_rack_posterior_calibration_results.md"
ARMS = ("control", "treatment")
TILE_TYPES = tuple("ABCDEFGHIJKLMNOPQRSTUVWXYZ?")
WALL_LIMIT_SECONDS = 300.0
BOOTSTRAP_REPS = 10_000
BOOTSTRAP_SEED = 5_280_001


def board_rows(game: Game) -> list[str]:
    return [
        "".join(
            "." if tile is None else tile.letter.lower() if tile.is_blank else tile.letter
            for tile in row
        )
        for row in game.board.grid
    ]


def move_from_trace(row: dict, game: Game) -> Move:
    kind = row["move_kind"]
    if kind == "pass":
        return Move(kind="pass")
    if kind == "exchange":
        notation = row["move_notation"]
        if not notation.startswith("EXCH "):
            raise RuntimeError(f"unrecognized exchange notation: {notation!r}")
        letters = notation[5:].replace(" ", "")
        return Move(kind="exchange", exchange=tuple(letters))
    if kind != "play":
        raise RuntimeError(f"unknown move kind {kind!r}")
    placements = []
    for r, (before, after) in enumerate(zip(row["board_before"], row["board_after"])):
        if len(before) != 15 or len(after) != 15:
            raise RuntimeError("board row length mismatch")
        for c, (old, new) in enumerate(zip(before, after)):
            if old == "." and new != ".":
                placements.append(Placement(r, c, new.upper(), new.islower()))
            elif old != new:
                raise RuntimeError(f"unexpected board mutation at ({r},{c})")
    if not placements:
        raise RuntimeError("play has no board placements")
    return Move(kind="play", placements=tuple(placements))


def _rack_distribution(particles, rack_size: int) -> dict[str, float]:
    if not particles or rack_size <= 0:
        return {}
    result = Counter()
    total_weight = 0.0
    for rack, weight in particles:
        total_weight += float(weight)
        for token, count in Counter(rack).items():
            result[token] += float(weight) * count / rack_size
    if total_weight <= 0:
        return {}
    return {token: amount / total_weight for token, amount in result.items()}


def _brier(prediction: dict[str, float], actual: Counter[str]) -> float:
    rack_size = sum(actual.values())
    if rack_size <= 0:
        raise RuntimeError("empty opponent rack cannot be scored")
    return sum(
        (prediction.get(token, 0.0) - actual[token] / rack_size) ** 2
        for token in TILE_TYPES
    ) / len(TILE_TYPES)


def _uniform_distribution(view) -> dict[str, float]:
    total = sum(view.unseen.values())
    if total <= 0:
        raise RuntimeError("empty unseen pool")
    return {token: view.unseen.get(token, 0) / total for token in TILE_TYPES}


def replay_arm(arm: str, started: float) -> list[dict]:
    traces = [json.loads(line) for line in (EXP / f"M-527_{arm}.jsonl").read_text(encoding="utf-8").splitlines() if line]
    by_game: dict[int, list[dict]] = defaultdict(list)
    for row in traces:
        by_game[int(row["game_index"])].append(row)
    if sorted(by_game) != list(range(10)):
        raise RuntimeError(f"{arm}: expected exactly game indices 0..9")
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    observations = []
    complete_games = 0
    for game_index in sorted(by_game):
        records = sorted(by_game[game_index], key=lambda item: item["turn_index"])
        if not records:
            raise RuntimeError(f"{arm}/{game_index}: empty trace")
        seed = int(records[0]["seed"])
        if any(int(row["seed"]) != seed for row in records):
            raise RuntimeError(f"{arm}/{game_index}: mixed seeds")
        game = Game.new(lexicon, seed=seed)
        search_seat = int(records[0]["search_seat"])
        previous_search_view = None
        previous_search_move = None
        for row in records:
            if time.monotonic() - started > WALL_LIMIT_SECONDS:
                raise TimeoutError("M528 diagnostic exceeded its 300s wall cap")
            if game.turn != int(row["player"]):
                raise RuntimeError(f"{arm}/{game_index}/{row['turn_index']}: player mismatch")
            if board_rows(game) != row["board_before"]:
                raise RuntimeError(f"{arm}/{game_index}/{row['turn_index']}: board-before mismatch")
            if game.scores != row["scores_before"]:
                raise RuntimeError(f"{arm}/{game_index}/{row['turn_index']}: score-before mismatch")
            if len(game.bag) != int(row["bag_count_before"]):
                raise RuntimeError(f"{arm}/{game_index}/{row['turn_index']}: bag-before mismatch")
            if [len(rack) for rack in game.racks] != row["rack_sizes_before"]:
                raise RuntimeError(f"{arm}/{game_index}/{row['turn_index']}: rack-size mismatch")

            view = game.public_view()
            if game.turn == search_seat:
                if row.get("acting_rack_before") is None:
                    raise RuntimeError("search-seat rack missing from trace")
                if rack_token(game.racks[search_seat]) != row["acting_rack_before"]:
                    raise RuntimeError(f"{arm}/{game_index}/{row['turn_index']}: search rack mismatch")
                if previous_search_view is not None and previous_search_move is not None:
                    posterior_started = time.perf_counter()
                    posterior = update_rack_posterior(
                        previous_search_view,
                        previous_search_move,
                        view,
                        rng=random.Random(seed * 1009 + int(row["turn_index"])),
                        particle_budget=64,
                        temperature=3.0,
                        normalized_softmax=True,
                        batch_normalized_softmax=True,
                        max_inference_seconds=0.500,
                        inference_batch_size=64,
                        deadline_aware_batch=True,
                    )
                    posterior_elapsed_ms = (time.perf_counter() - posterior_started) * 1000
                    actual = Counter("?" if tile.is_blank else tile.letter for tile in game.racks[1 - search_seat])
                    uniform = _uniform_distribution(view)
                    posterior_prediction = _rack_distribution(posterior.particles, view.opponent_rack_size)
                    if not posterior.updated or not posterior_prediction:
                        posterior_prediction = uniform
                    observations.append({
                        "arm": arm,
                        "seed": seed,
                        "game_index": game_index,
                        "turn_index": int(row["turn_index"]),
                        "bag_count": len(game.bag),
                        "opponent_tiles_played": sum(
                            1 for old, new in zip(row["board_before"], row["board_after"])
                            for a, b in zip(old, new) if a == "." and b != "."
                        ),
                        "posterior_updated": bool(posterior.updated),
                        "fallback_reason": posterior.fallback_reason,
                        "posterior_particle_count": int(posterior.particle_count),
                        "posterior_ess": float(posterior.effective_sample_size),
                        "posterior_elapsed_ms": posterior_elapsed_ms,
                        "uniform_brier": _brier(uniform, actual),
                        "posterior_brier": _brier(posterior_prediction, actual),
                    })

            move = move_from_trace(row, game)
            game.apply(move)
            if board_rows(game) != row["board_after"]:
                raise RuntimeError(f"{arm}/{game_index}/{row['turn_index']}: board-after mismatch")
            if game.scores != row["scores_after"]:
                raise RuntimeError(f"{arm}/{game_index}/{row['turn_index']}: score-after mismatch")
            if len(game.bag) != int(row["bag_count_after"]):
                raise RuntimeError(f"{arm}/{game_index}/{row['turn_index']}: bag-after mismatch")
            if [len(rack) for rack in game.racks] != row["rack_sizes_after"]:
                raise RuntimeError(f"{arm}/{game_index}/{row['turn_index']}: rack-size-after mismatch")
            if int(row["player"]) == search_seat:
                previous_search_view = view
                previous_search_move = move
        complete_games += 1
    if complete_games != 10:
        raise RuntimeError(f"{arm}: only replayed {complete_games}/10 games")
    return observations


def bootstrap_seed_means(observations: list[dict]) -> tuple[float, list[float]]:
    grouped: dict[int, list[float]] = defaultdict(list)
    for row in observations:
        grouped[int(row["seed"])].append(row["posterior_brier"] - row["uniform_brier"])
    seed_means = [statistics.mean(grouped[seed]) for seed in sorted(grouped)]
    rng = random.Random(BOOTSTRAP_SEED)
    means = []
    for _ in range(BOOTSTRAP_REPS):
        sample = [seed_means[rng.randrange(len(seed_means))] for _ in seed_means]
        means.append(statistics.mean(sample))
    means.sort()
    lo = means[round(0.025 * (len(means) - 1))]
    hi = means[round(0.975 * (len(means) - 1))]
    return statistics.mean(seed_means), [lo, hi]


def main() -> int:
    if OUTPUT.exists() or RESULTS.exists():
        raise FileExistsError("refusing to overwrite M528 results")
    started = time.monotonic()
    observations = []
    for arm in ARMS:
        observations.extend(replay_arm(arm, started))
    game_traces = {(row["arm"], row["seed"]) for row in observations}
    if len(game_traces) < 16:
        raise RuntimeError(f"eligible observations cover only {len(game_traces)} game traces")
    mean_delta, ci = bootstrap_seed_means(observations)
    uniform_mean = statistics.mean(row["uniform_brier"] for row in observations)
    posterior_mean = statistics.mean(row["posterior_brier"] for row in observations)
    reduction = (uniform_mean - posterior_mean) / uniform_mean if uniform_mean else 0.0
    seed_effects: dict[int, list[float]] = defaultdict(list)
    for row in observations:
        seed_effects[row["seed"]].append(row["uniform_brier"] - row["posterior_brier"])
    positive_seeds = sum(statistics.mean(values) > 0 for values in seed_effects.values())
    eligible = len(observations)
    signal = eligible >= 80 and len(game_traces) >= 16 and positive_seeds >= 7 and reduction >= 0.05
    by_phase = {}
    for name, predicate in (
        ("bag_30_plus", lambda n: n >= 30),
        ("bag_1_to_29", lambda n: 1 <= n <= 29),
        ("bag_zero", lambda n: n == 0),
    ):
        subset = [row for row in observations if predicate(row["bag_count"])]
        if subset:
            by_phase[name] = {
                "states": len(subset),
                "uniform_brier": statistics.mean(row["uniform_brier"] for row in subset),
                "posterior_brier": statistics.mean(row["posterior_brier"] for row in subset),
                "posterior_updated_fraction": statistics.mean(row["posterior_updated"] for row in subset),
            }
    result = {
        "experiment_id": "M-528",
        "status": "DEVELOPMENT_SIGNAL" if signal else "NO_DEVELOPMENT_SIGNAL",
        "replay_verified_games": 20,
        "eligible_states": eligible,
        "game_traces": len(game_traces),
        "uniform_mean_brier": uniform_mean,
        "posterior_mean_brier": posterior_mean,
        "relative_brier_reduction": reduction,
        "posterior_minus_uniform_brier": mean_delta,
        "paired_seed_bootstrap_95": ci,
        "seeds_with_lower_posterior_brier": positive_seeds,
        "seed_count": len(seed_effects),
        "registered_signal_gate_pass": signal,
        "posterior_update_rate": statistics.mean(row["posterior_updated"] for row in observations),
        "posterior_fallback_counts": dict(Counter(row["fallback_reason"] for row in observations if row["fallback_reason"])),
        "posterior_elapsed_ms_median": statistics.median(row["posterior_elapsed_ms"] for row in observations),
        "posterior_elapsed_ms_p90": sorted(row["posterior_elapsed_ms"] for row in observations)[round(0.9 * (eligible - 1))],
        "phase_descriptive": by_phase,
        "elapsed_seconds": time.monotonic() - started,
        "rows": observations,
    }
    OUTPUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    RESULTS.write_text(
        "# M528 Macondo rack-posterior calibration results\n\n"
        f"**Status:** `{result['status']}`. Retrospective development diagnostic; no move-strength inference.\n\n"
        f"- Replayed games: 20/20; eligible states: {eligible} across {len(game_traces)} game traces.\n"
        f"- Uniform / posterior mean Brier: {uniform_mean:.6f} / {posterior_mean:.6f}.\n"
        f"- Relative Brier reduction: {100 * reduction:+.2f}%; posterior-minus-uniform seed bootstrap 95% CI "
        f"[{ci[0]:+.6f}, {ci[1]:+.6f}].\n"
        f"- Seeds where posterior Brier was lower: {positive_seeds}/{len(seed_effects)}.\n"
        f"- Posterior updates completed: {result['posterior_update_rate']:.1%}; fallback counts: "
        f"{result['posterior_fallback_counts']}.\n"
        f"- Posterior latency median/p90: {result['posterior_elapsed_ms_median']:.1f}/"
        f"{result['posterior_elapsed_ms_p90']:.1f}ms; wall {result['elapsed_seconds']:.1f}s.\n\n"
        "M527 games were already opened for the clock study; any positive result only supports a prospective, fresh-game calibration replication. "
        "Actual racks were used only as offline labels after prediction. Raw per-turn predictions are in `M-528_macondo_rack_posterior_calibration.json`.\n",
        encoding="utf-8",
    )
    print(json.dumps({key: value for key, value in result.items() if key != "rows"}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
