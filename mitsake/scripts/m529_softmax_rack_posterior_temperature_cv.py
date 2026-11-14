"""Cross-validated softmax temperature diagnostic on frozen M527 rack labels."""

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
OUTPUT = EXP / "M-529_softmax_rack_posterior_temperature_cv.json"
RESULTS = EXP / "M-529_softmax_rack_posterior_temperature_cv_results.md"
ARMS = ("control", "treatment")
TILE_TYPES = tuple("ABCDEFGHIJKLMNOPQRSTUVWXYZ?")
TEMPERATURES = (1.0, 3.0, 6.0)
WALL_LIMIT_SECONDS = 300.0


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
                    posterior_brier = {}
                    posterior_updated = {}
                    fallback_reason = {}
                    posterior_elapsed_ms = {}
                    actual = Counter("?" if tile.is_blank else tile.letter for tile in game.racks[1 - search_seat])
                    uniform = _uniform_distribution(view)
                    for temperature in TEMPERATURES:
                        posterior_started = time.perf_counter()
                        posterior = update_rack_posterior(
                            previous_search_view,
                            previous_search_move,
                            view,
                            rng=random.Random(seed * 1009 + int(row["turn_index"])),
                            particle_budget=64,
                            temperature=temperature,
                            normalized_softmax=True,
                            batch_normalized_softmax=True,
                            max_inference_seconds=0.500,
                            inference_batch_size=64,
                            deadline_aware_batch=True,
                        )
                        posterior_elapsed_ms[str(temperature)] = (time.perf_counter() - posterior_started) * 1000
                        prediction = _rack_distribution(posterior.particles, view.opponent_rack_size)
                        if not posterior.updated or not prediction:
                            prediction = uniform
                        posterior_brier[str(temperature)] = _brier(prediction, actual)
                        posterior_updated[str(temperature)] = bool(posterior.updated)
                        fallback_reason[str(temperature)] = posterior.fallback_reason
                    actual = Counter("?" if tile.is_blank else tile.letter for tile in game.racks[1 - search_seat])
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
                        "posterior_updated": posterior_updated,
                        "fallback_reason": fallback_reason,
                        "posterior_elapsed_ms": posterior_elapsed_ms,
                        "uniform_brier": _brier(uniform, actual),
                        "posterior_brier_by_temperature": posterior_brier,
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


def main() -> int:
    if OUTPUT.exists() or RESULTS.exists():
        raise FileExistsError("refusing to overwrite M529 results")
    started = time.monotonic()
    observations = []
    for arm in ARMS:
        observations.extend(replay_arm(arm, started))
    game_traces = {(row["arm"], row["seed"]) for row in observations}
    if len(game_traces) != 20:
        raise RuntimeError(f"expected all 20 game traces; observed {len(game_traces)}")
    per_seed_arm: dict[tuple[int, str], dict[str, list[float]]] = defaultdict(lambda: defaultdict(list))
    for row in observations:
        key = (int(row["seed"]), row["arm"])
        per_seed_arm[key]["uniform"].append(row["uniform_brier"])
        for temperature in TEMPERATURES:
            per_seed_arm[key][str(temperature)].append(
                row["posterior_brier_by_temperature"][str(temperature)]
            )
    seeds = sorted({int(row["seed"]) for row in observations})
    if len(seeds) != 10:
        raise RuntimeError(f"expected ten paired seed groups, got {len(seeds)}")
    seed_scores = {}
    for seed in seeds:
        seed_scores[seed] = {}
        for label in ["uniform", *(str(value) for value in TEMPERATURES)]:
            arm_means = [
                statistics.mean(per_seed_arm[(seed, arm)][label])
                for arm in ARMS if per_seed_arm[(seed, arm)][label]
            ]
            if len(arm_means) != 2:
                raise RuntimeError(f"seed {seed}: missing an arm for {label}")
            seed_scores[seed][label] = statistics.mean(arm_means)

    folds = []
    for fold_index in range(5):
        heldout = [seed for index, seed in enumerate(seeds) if index % 5 == fold_index]
        training = [seed for index, seed in enumerate(seeds) if index % 5 != fold_index]
        training_means = {
            str(temperature): statistics.mean(seed_scores[seed][str(temperature)] for seed in training)
            for temperature in TEMPERATURES
        }
        selected = min(TEMPERATURES, key=lambda value: (training_means[str(value)], value != 3.0, value))
        selected_label = str(selected)
        folds.append({
            "fold": fold_index,
            "training_seeds": training,
            "heldout_seeds": heldout,
            "selected_temperature": selected,
            "training_mean_brier_by_temperature": training_means,
            "heldout_selected_brier": statistics.mean(seed_scores[seed][selected_label] for seed in heldout),
            "heldout_fixed3_brier": statistics.mean(seed_scores[seed]["3.0"] for seed in heldout),
        })
    selected_heldout = statistics.mean(fold["heldout_selected_brier"] for fold in folds)
    fixed3_heldout = statistics.mean(fold["heldout_fixed3_brier"] for fold in folds)
    uniform_heldout = statistics.mean(seed_scores[seed]["uniform"] for seed in seeds)
    reduction = (fixed3_heldout - selected_heldout) / fixed3_heldout if fixed3_heldout else 0.0
    improved_folds = sum(fold["heldout_selected_brier"] < fold["heldout_fixed3_brier"] for fold in folds)
    eligible = len(observations)
    signal = eligible >= 80 and len(game_traces) == 20 and improved_folds >= 4 and reduction >= 0.02
    update_rates = {
        str(temperature): statistics.mean(row["posterior_updated"][str(temperature)] for row in observations)
        for temperature in TEMPERATURES
    }
    fallback_counts = {
        str(temperature): dict(Counter(
            row["fallback_reason"][str(temperature)]
            for row in observations if row["fallback_reason"][str(temperature)]
        ))
        for temperature in TEMPERATURES
    }
    latencies = [
        elapsed for row in observations for elapsed in row["posterior_elapsed_ms"].values()
    ]
    latencies.sort()
    result = {
        "experiment_id": "M-529",
        "status": "DEVELOPMENT_SIGNAL" if signal else "NO_DEVELOPMENT_SIGNAL",
        "replay_verified_games": 20,
        "eligible_states": eligible,
        "game_traces": len(game_traces),
        "temperatures": list(TEMPERATURES),
        "uniform_heldout_brier": uniform_heldout,
        "fixed3_heldout_brier": fixed3_heldout,
        "crossvalidated_selected_heldout_brier": selected_heldout,
        "relative_reduction_vs_fixed3": reduction,
        "folds_improved_vs_fixed3": improved_folds,
        "fold_count": len(folds),
        "selected_temperature_counts": dict(Counter(str(fold["selected_temperature"]) for fold in folds)),
        "folds": folds,
        "registered_signal_gate_pass": signal,
        "posterior_update_rate_by_temperature": update_rates,
        "posterior_fallback_counts_by_temperature": fallback_counts,
        "posterior_elapsed_ms_median": statistics.median(latencies),
        "posterior_elapsed_ms_p90": latencies[round(0.9 * (len(latencies) - 1))],
        "elapsed_seconds": time.monotonic() - started,
        "rows": observations,
    }
    OUTPUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    RESULTS.write_text(
        "# M529 cross-validated rack-posterior temperature results\n\n"
        f"**Status:** `{result['status']}`. Retrospective calibration diagnostic; no move-strength inference.\n\n"
        f"- Replayed games: 20/20; eligible states: {eligible}; 10 seed groups in five fixed folds.\n"
        f"- Fixed temperature 3.0 held-out Brier: {fixed3_heldout:.6f}.\n"
        f"- Cross-validated selected temperature held-out Brier: {selected_heldout:.6f}; relative reduction "
        f"{100 * reduction:+.2f}%.\n"
        f"- Folds improved vs fixed 3.0: {improved_folds}/5; selected temperatures: "
        f"{result['selected_temperature_counts']}.\n"
        f"- Uniform held-out Brier: {uniform_heldout:.6f}; posterior update rates: {update_rates}.\n"
        f"- Posterior latency median/p90: {result['posterior_elapsed_ms_median']:.1f}/"
        f"{result['posterior_elapsed_ms_p90']:.1f}ms; wall {result['elapsed_seconds']:.1f}s.\n\n"
        "M527 games were already opened for clock results; any positive signal only supports prospective fresh-game calibration. "
        "No temperature is adopted. Raw per-turn predictions are in `M-529_softmax_rack_posterior_temperature_cv.json`.\n",
        encoding="utf-8",
    )
    print(json.dumps({key: value for key, value in result.items() if key != "rows"}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
