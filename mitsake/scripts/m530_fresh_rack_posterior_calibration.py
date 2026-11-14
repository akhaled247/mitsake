"""Replay M530 traces and score preregistered hidden-rack predictions."""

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
PANEL = EXP / "M-530_panel.json"
TRACE = EXP / "M-530_panel.jsonl"
OUTPUT = EXP / "M-530_calibration.json"
RESULTS = EXP / "M-530_results.md"
BASE_SEED = 20_269_678
GAME_COUNT = 20
TILE_TYPES = tuple("ABCDEFGHIJKLMNOPQRSTUVWXYZ?")
TEMPERATURES = (3.0, 6.0)
WALL_LIMIT_SECONDS = 7200.0
BOOTSTRAP_REPS = 10_000
BOOTSTRAP_SEED = 5_300_001


def board_rows(game: Game) -> list[str]:
    return ["".join("." if tile is None else tile.letter.lower() if tile.is_blank else tile.letter
                    for tile in row) for row in game.board.grid]


def move_from_trace(row: dict) -> Move:
    kind = row["move_kind"]
    if kind == "pass":
        return Move(kind="pass")
    if kind == "exchange":
        notation = row["move_notation"]
        if not notation.startswith("EXCH "):
            raise RuntimeError(f"unrecognized exchange notation: {notation!r}")
        return Move(kind="exchange", exchange=tuple(notation[5:].replace(" ", "")))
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


def rack_distribution(particles, rack_size: int) -> dict[str, float]:
    result = Counter()
    total_weight = 0.0
    for rack, weight in particles:
        total_weight += float(weight)
        for token, count in Counter(rack).items():
            result[token] += float(weight) * count / rack_size
    if total_weight <= 0:
        return {}
    return {token: amount / total_weight for token, amount in result.items()}


def brier(prediction: dict[str, float], actual: Counter[str]) -> float:
    size = sum(actual.values())
    if size <= 0:
        raise RuntimeError("empty rack label")
    return sum((prediction.get(token, 0.0) - actual[token] / size) ** 2
               for token in TILE_TYPES) / len(TILE_TYPES)


def uniform_distribution(view) -> dict[str, float]:
    total = sum(view.unseen.values())
    if total <= 0:
        raise RuntimeError("empty unseen tile pool")
    return {token: view.unseen.get(token, 0) / total for token in TILE_TYPES}


def replay(started: float) -> tuple[list[dict], dict]:
    panel = json.loads(PANEL.read_text(encoding="utf-8"))
    expected_seeds = list(range(BASE_SEED, BASE_SEED + GAME_COUNT))
    games = panel.get("games_detail", [])
    if len(games) != GAME_COUNT or sorted(int(row["seed"]) for row in games) != expected_seeds:
        raise RuntimeError("panel does not contain the exact registered 20-game seed set")
    if panel.get("opponent_version") != "v0.13.9+NWL23.kwg+cgp-bot+cgo-1p2+M530":
        raise RuntimeError("opponent version does not match M530 preregistration")
    diagnostics = panel.get("search_diagnostics", {})
    if int(diagnostics.get("decision_deadline_overrun_count", -1)) != 0:
        raise RuntimeError("Mitsake decision deadline overrun detected")
    if int(panel.get("truncated_games", -1)) != 0 or any(row.get("truncated") for row in games):
        raise RuntimeError("truncated game detected")
    traces = [json.loads(line) for line in TRACE.read_text(encoding="utf-8").splitlines() if line]
    by_game: dict[int, list[dict]] = defaultdict(list)
    for row in traces:
        by_game[int(row["game_index"])].append(row)
    if sorted(by_game) != list(range(GAME_COUNT)):
        raise RuntimeError("turn trace does not contain exactly game indices 0..19")

    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    observations = []
    replayed = 0
    for game_index in range(GAME_COUNT):
        records = sorted(by_game[game_index], key=lambda row: int(row["turn_index"]))
        seed = BASE_SEED + game_index
        if not records or any(int(row["seed"]) != seed for row in records):
            raise RuntimeError(f"game {game_index}: seed/trace mismatch")
        if [int(row["turn_index"]) for row in records] != list(range(len(records))):
            raise RuntimeError(f"game {game_index}: turn indices are not contiguous")
        game = Game.new(lexicon, seed=seed)
        search_seat = int(records[0]["search_seat"])
        previous_search_view = None
        previous_search_move = None
        for row in records:
            if time.monotonic() - started > WALL_LIMIT_SECONDS:
                raise TimeoutError("M530 replay exceeded the preregistered 7200s cap")
            if game.turn != int(row["player"]):
                raise RuntimeError(f"{seed}/{row['turn_index']}: player mismatch")
            if board_rows(game) != row["board_before"] or game.scores != row["scores_before"]:
                raise RuntimeError(f"{seed}/{row['turn_index']}: board/score before mismatch")
            if len(game.bag) != int(row["bag_count_before"]):
                raise RuntimeError(f"{seed}/{row['turn_index']}: bag-before mismatch")
            if [len(rack) for rack in game.racks] != row["rack_sizes_before"]:
                raise RuntimeError(f"{seed}/{row['turn_index']}: rack-size before mismatch")
            view = game.public_view()
            if game.turn == search_seat:
                if row.get("acting_rack_before") is None or rack_token(game.racks[search_seat]) != row["acting_rack_before"]:
                    raise RuntimeError(f"{seed}/{row['turn_index']}: Mitsake rack mismatch")
                if previous_search_view is not None and previous_search_move is not None:
                    # Predictions use only public views, prior Mitsake action, and sampled candidate racks.
                    uniform = uniform_distribution(view)
                    predicted = {}
                    updated = {}
                    fallback = {}
                    latency = {}
                    for temperature in TEMPERATURES:
                        t0 = time.perf_counter()
                        posterior = update_rack_posterior(
                            previous_search_view, previous_search_move, view,
                            rng=random.Random(seed * 1009 + int(row["turn_index"])),
                            particle_budget=64, temperature=temperature,
                            normalized_softmax=True, batch_normalized_softmax=True,
                            max_inference_seconds=0.500, inference_batch_size=64,
                            deadline_aware_batch=True,
                        )
                        latency[str(temperature)] = (time.perf_counter() - t0) * 1000.0
                        distribution = rack_distribution(posterior.particles, view.opponent_rack_size)
                        if not posterior.updated or not distribution:
                            distribution = uniform
                        predicted[str(temperature)] = distribution
                        updated[str(temperature)] = bool(posterior.updated)
                        fallback[str(temperature)] = posterior.fallback_reason
                    # Read the reconstructed hidden rack only after both predictions are fixed.
                    actual = Counter("?" if tile.is_blank else tile.letter for tile in game.racks[1 - search_seat])
                    observations.append({
                        "seed": seed, "game_index": game_index,
                        "turn_index": int(row["turn_index"]), "bag_count": len(game.bag),
                        "posterior_updated": updated, "fallback_reason": fallback,
                        "posterior_elapsed_ms": latency,
                        "uniform_brier": brier(uniform, actual),
                        "posterior_brier_by_temperature": {
                            key: brier(prediction, actual) for key, prediction in predicted.items()
                        },
                    })
            move = move_from_trace(row)
            game.apply(move)
            if (board_rows(game) != row["board_after"] or game.scores != row["scores_after"]
                    or len(game.bag) != int(row["bag_count_after"])
                    or [len(rack) for rack in game.racks] != row["rack_sizes_after"]):
                raise RuntimeError(f"{seed}/{row['turn_index']}: after-state replay mismatch")
            if int(row["player"]) == search_seat:
                previous_search_view, previous_search_move = view, move
        if not game.over:
            raise RuntimeError(f"{seed}: trace did not reach terminal game state")
        replayed += 1
    macondo = [float(row["decision_elapsed_ms"]) for row in traces if row["agent_id"] == "macondo-simming"]
    if not macondo or statistics.median(macondo) < 2500.0:
        raise RuntimeError("Macondo median decision time below registered 2500ms exposure gate")
    return observations, {"replayed_games": replayed, "macondo_median_decision_ms": statistics.median(macondo),
                         "mitsake_overruns": 0, "truncated_games": 0}


def bootstrap_game_difference(game_differences: list[float]) -> tuple[float, list[float]]:
    rng = random.Random(BOOTSTRAP_SEED)
    draws = []
    for _ in range(BOOTSTRAP_REPS):
        draws.append(statistics.mean(game_differences[rng.randrange(len(game_differences))]
                                     for _ in game_differences))
    draws.sort()
    return statistics.mean(game_differences), [draws[round(.025 * (len(draws)-1))],
                           draws[round(.975 * (len(draws)-1))]]


def main() -> int:
    if OUTPUT.exists() or RESULTS.exists():
        raise FileExistsError("refusing to overwrite M530 analysis artifacts")
    started = time.monotonic()
    observations, integrity = replay(started)
    per_game: dict[int, dict[str, list[float]]] = defaultdict(lambda: defaultdict(list))
    for row in observations:
        game = int(row["game_index"])
        per_game[game]["uniform"].append(row["uniform_brier"])
        for temp in TEMPERATURES:
            per_game[game][str(temp)].append(row["posterior_brier_by_temperature"][str(temp)])
    if len(observations) < 80 or len(per_game) != GAME_COUNT:
        raise RuntimeError(f"eligible state gate failed: {len(observations)} states/{len(per_game)} games")
    game_means = {index: {key: statistics.mean(values) for key, values in per_game[index].items()}
                  for index in range(GAME_COUNT)}
    delta_uniform = [game_means[i]["6.0"] - game_means[i]["uniform"] for i in range(GAME_COUNT)]
    delta_tau3 = [game_means[i]["6.0"] - game_means[i]["3.0"] for i in range(GAME_COUNT)]
    mean_delta, ci = bootstrap_game_difference(delta_uniform)
    uniform_mean = statistics.mean(game_means[i]["uniform"] for i in range(GAME_COUNT))
    tau6_mean = statistics.mean(game_means[i]["6.0"] for i in range(GAME_COUNT))
    tau3_mean = statistics.mean(game_means[i]["3.0"] for i in range(GAME_COUNT))
    relative_reduction = (uniform_mean - tau6_mean) / uniform_mean
    games_favored = sum(value < 0 for value in delta_uniform)
    passed = relative_reduction >= 0.01 and ci[1] < 0 and games_favored >= 12
    latency = sorted(value for row in observations for value in row["posterior_elapsed_ms"].values())
    update_rate = {str(temp): statistics.mean(row["posterior_updated"][str(temp)] for row in observations)
                   for temp in TEMPERATURES}
    fallback_counts = {str(temp): dict(Counter(row["fallback_reason"][str(temp)] for row in observations
                                       if row["fallback_reason"][str(temp)])) for temp in TEMPERATURES}
    result = {
        "experiment_id": "M-530", "status": "CALIBRATION_GATE_PASSED" if passed else "CALIBRATION_GATE_FAILED",
        "interpretation": "prospective rack calibration only; no move-strength inference",
        "seeds": list(range(BASE_SEED, BASE_SEED + GAME_COUNT)), "integrity": integrity,
        "eligible_states": len(observations), "game_equal_mean_brier": {
            "uniform": uniform_mean, "temperature_3": tau3_mean, "temperature_6": tau6_mean,
        }, "temperature6_minus_uniform": {"mean": mean_delta, "game_cluster_bootstrap_95": ci},
        "temperature6_minus_temperature3_mean": statistics.mean(delta_tau3),
        "relative_brier_reduction_temperature6_vs_uniform": relative_reduction,
        "games_favoring_temperature6_vs_uniform": games_favored,
        "registered_gate": {"passed": passed, "minimum_relative_reduction": 0.01,
                            "bootstrap_upper_below_zero": ci[1] < 0, "minimum_games_favoring": 12},
        "posterior_update_rate": update_rate, "fallback_counts": fallback_counts,
        "posterior_latency_median_ms": statistics.median(latency),
        "posterior_latency_p90_ms": latency[round(.9 * (len(latency)-1))],
        "bootstrap_replicates": BOOTSTRAP_REPS, "bootstrap_seed": BOOTSTRAP_SEED,
        "elapsed_seconds": time.monotonic() - started, "rows": observations,
    }
    OUTPUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    RESULTS.write_text(
        "# M530 prospective rack-posterior calibration results\n\n"
        f"**Status:** `{result['status']}`. Calibration diagnostic only; no move-strength inference.\n\n"
        f"- Replay: {integrity['replayed_games']}/20 exact games; {len(observations)} eligible states; "
        f"Macondo median decision {integrity['macondo_median_decision_ms']:.1f}ms.\n"
        f"- Game-equal Brier: uniform {uniform_mean:.6f}; τ=3 {tau3_mean:.6f}; τ=6 {tau6_mean:.6f}.\n"
        f"- τ=6 minus uniform: {mean_delta:+.6f}, game-cluster bootstrap 95% CI "
        f"[{ci[0]:+.6f}, {ci[1]:+.6f}]; relative reduction {100*relative_reduction:+.2f}%; "
        f"games favoring τ=6: {games_favored}/20.\n"
        f"- τ=6 minus τ=3 mean Brier: {statistics.mean(delta_tau3):+.6f}; updates {update_rate}; "
        f"posterior latency median/p90 {statistics.median(latency):.1f}/{latency[round(.9*(len(latency)-1))]:.1f}ms.\n\n"
        "The preregistered gate requires at least 1% Brier reduction vs uniform, bootstrap upper endpoint below zero, "
        "and at least 12/20 games favoring τ=6. No temperature or engine default is adopted. Raw predictions are in "
        "`M-530_calibration.json`.\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in result.items() if key != "rows"}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
