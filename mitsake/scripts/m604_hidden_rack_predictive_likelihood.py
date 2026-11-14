"""M604 two-phase hidden-rack predictive likelihood pilot.

Run `--predict` to freeze rack ensembles without reading target actions. Hash the
result into M-604_prediction_freeze.json, then run `--score` to reveal labels.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import random
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
ENGINE = ROOT / "mitsake"
sys.path.insert(0, str(ENGINE))
sys.path.insert(0, str(ENGINE / "scripts"))

import m569_posterior_blend_vs_uniform as m569
from scrabble_engine.board import Board
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.native_bridge import native_softmax_action_probabilities_streaming
from scrabble_engine.opponent_belief import update_rack_posterior
from scrabble_engine.tiles import Tile

EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
TURNS = EXP / "bench-external/M-569_macondo_simming_20269898_40games_turns.jsonl"
SOURCE_FREEZE = EXP / "M-569_implementation_freeze.json"
ANALYSIS_SOURCE_FREEZE = EXP / "M-569_analysis_freeze.json"
PREDICTIONS = EXP / "M-604_prediction_rows.jsonl"
PREDICTION_FREEZE = EXP / "M-604_prediction_freeze.json"
SCORING_FREEZE = EXP / "M-604_scoring_freeze.json"
RESULTS = EXP / "M-604_hidden_rack_predictive_likelihood_results.json"
PARTICLES = 64
TEMPERATURE = 4.0


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def board_from_rows(rows: list[str]) -> Board:
    board = Board()
    for r, line in enumerate(rows):
        for c, char in enumerate(line):
            if char != ".":
                board.place(r, c, Tile(char.upper(), char.islower()))
    return board


def counter_tokens(counter: Counter[str]) -> list[str]:
    return [token for token in sorted(counter) for _ in range(counter[token])]


def tokens_to_rack(tokens: list[str]) -> tuple[Tile, ...]:
    return tuple(Tile("?", True) if token == "?" else Tile(token.upper(), token.islower()) for token in tokens)


def draw_likelihood(unseen: Counter[str], rack: tuple[str, ...], drawn: Counter[str]) -> float:
    bag = unseen.copy()
    bag.subtract(Counter(rack))
    if any(count < 0 for count in bag.values()):
        return 0.0
    if any(drawn[token] > bag[token] for token in drawn):
        return 0.0
    bag_size = sum(bag.values())
    draw_size = sum(drawn.values())
    if draw_size > bag_size:
        return 0.0
    numerator = math.prod(math.comb(bag[token], count) for token, count in drawn.items())
    return numerator / math.comb(bag_size, draw_size) if draw_size else 1.0


def normalized_posterior_particles(posterior, unseen: Counter[str], drawn: Counter[str]) -> list[tuple[list[str], float]]:
    weighted = []
    for rack, weight in posterior.particles:
        rack_tokens = list(rack)
        likelihood = draw_likelihood(unseen, tuple(rack_tokens), drawn)
        value = float(weight) * likelihood
        if value > 0.0:
            weighted.append((rack_tokens, value))
    total = sum(weight for _, weight in weighted)
    if total <= 0.0:
        return []
    return [(rack, weight / total) for rack, weight in weighted]


def make_uniform_racks(unseen: Counter[str], rack_size: int, seed: int) -> list[list[str]]:
    pool = counter_tokens(unseen)
    if len(pool) < rack_size:
        return []
    rng = random.Random(seed)
    return [sorted(rng.sample(pool, rack_size)) for _ in range(PARTICLES)]


def make_predictions() -> None:
    frozen_source = json.loads(SOURCE_FREEZE.read_text(encoding="utf-8"))
    frozen_analysis = json.loads(ANALYSIS_SOURCE_FREEZE.read_text(encoding="utf-8"))
    required_source_paths = {
        "mitsake/scripts/m569_posterior_blend_vs_uniform.py",
        "mitsake/scrabble_engine/game.py",
        "mitsake/scrabble_engine/moves.py",
        "mitsake/scrabble_engine/rules.py",
        "mitsake/scrabble_engine/board.py",
        "mitsake/scrabble_engine/tiles.py",
        "mitsake/scrabble_engine/lexicon.py",
        "mitsake/scrabble_engine/evaluate.py",
        "mitsake/scrabble_engine/opponent_belief.py",
        "mitsake/lexicons/nwl23.txt",
    }
    source_by_path = {item["path"]: item for item in frozen_source["files"]}
    if not required_source_paths.issubset(source_by_path):
        raise AssertionError(("M569 manifest lacks required source", sorted(required_source_paths - set(source_by_path))))
    for relative_path in sorted(required_source_paths):
        item = source_by_path[relative_path]
        path = ROOT / item["path"]
        if digest(path) != item["sha256"] or path.stat().st_size != item["bytes"]:
            raise AssertionError(("source freeze mismatch", item["path"]))
    analysis_by_path = {item["path"]: item for item in frozen_analysis["files"]}
    turn_path = "ai-vault-scrabble/AI_Vault/experiments/bench-external/M-569_macondo_simming_20269898_40games_turns.jsonl"
    turn_item = analysis_by_path.get(turn_path)
    if turn_item is None or digest(TURNS) != turn_item["sha256"] or TURNS.stat().st_size != turn_item["bytes"]:
        raise AssertionError(("M569 turn-stream analysis freeze mismatch", turn_path))
    records = [json.loads(line) for line in TURNS.read_text(encoding="utf-8").splitlines() if line]
    by_game: dict[int, list[dict]] = defaultdict(list)
    for row in records:
        by_game[int(row["game_index"])].append(row)
    if sorted(by_game) != list(range(40)):
        raise AssertionError(("expected M569 games 0..39", sorted(by_game)))
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    replay = m569.replay_integrity(by_game, lexicon)
    output_rows = []
    for game_index in range(40):
        rows = by_game[game_index]
        game = m569.Game.new(lexicon, seed=20269898 + game_index)
        search_seat = int(rows[0]["search_seat"])
        search_plays = 0
        previous_view = previous_move = previous_search_row = previous_row = None
        selected = False
        for turn_index, row in enumerate(rows):
            view = game.public_view()
            eligible = (
                not selected
                and game.turn == search_seat
                and search_plays >= 5
                and len(game.bag) >= 25
                and previous_row is not None
                and int(previous_row["player"]) != search_seat
                and previous_row["move_kind"] == "play"
                and previous_search_row is not None
                and previous_move is not None
                and previous_move.kind == "play"
                and 1 <= len(previous_move.placements) <= 6
                and turn_index + 1 < len(rows)
            )
            move = m569.move_from_row(row)
            if eligible:
                if previous_view is None:
                    raise AssertionError("eligible prediction lacks prior own view")
                post_seed = (20269898 + game_index) * 1009 + int(row["turn_index"])
                posterior = update_rack_posterior(
                    previous_view,
                    previous_move,
                    view,
                    rng=random.Random(post_seed),
                    particle_budget=PARTICLES,
                    temperature=TEMPERATURE,
                    normalized_softmax=True,
                    batch_normalized_softmax=True,
                    max_inference_seconds=0.500,
                    inference_batch_size=PARTICLES,
                    deadline_aware_batch=True,
                )
                before_bag = Counter(tile.token() for tile in game.bag)
                prior_unseen = Counter(view.unseen)
                game.apply(move)
                after_bag = Counter(tile.token() for tile in game.bag)
                drawn = before_bag - after_bag
                target_view = game.public_view(search_seat)
                target_row = rows[turn_index + 1]
                if (int(target_row["player"]) == search_seat
                        or target_row["board_before"] != m569.board_rows(game)):
                    raise AssertionError(("next-action state mismatch", game_index, target_row["turn_index"]))
                post_particles = normalized_posterior_particles(posterior, prior_unseen, drawn)
                if not post_particles:
                    # Operational fallback is the registered uniform mixture.
                    post_particles = [(rack, 1.0 / PARTICLES) for rack in make_uniform_racks(
                        target_view.unseen, target_view.opponent_rack_size, post_seed + 1
                    )]
                else:
                    post_particles = [(rack, weight) for rack, weight in post_particles]
                uniform_racks = make_uniform_racks(
                    target_view.unseen, target_view.opponent_rack_size, post_seed + 2
                )
                output_rows.append({
                    "game_index": game_index,
                    "seed": 20269898 + game_index,
                    "source_search_turn": int(row["turn_index"]),
                    "target_turn": int(target_row["turn_index"]),
                    "search_seat": search_seat,
                    "board_rows": m569.board_rows(game),
                    "posterior_racks": [{"rack": rack, "weight": weight} for rack, weight in post_particles],
                    "uniform_racks": uniform_racks,
                    "posterior_updated": bool(posterior.updated),
                    "posterior_fallback": posterior.fallback_reason,
                    "posterior_ess": float(posterior.effective_sample_size),
                    "posterior_elapsed_ms": float(posterior.sampling_seconds * 1000.0),
                    "predictor_read_target_action": False,
                })
                selected = True
            else:
                game.apply(move)
            if int(row["player"]) == search_seat:
                if move.kind == "play":
                    search_plays += 1
                previous_view, previous_move, previous_search_row = view, move, row
            previous_row = row
        if not selected:
            continue
    if len(output_rows) < 30:
        raise RuntimeError(f"only {len(output_rows)} prediction states; preregistered minimum is 30")
    serialized = "".join(json.dumps(row, sort_keys=True) + "\n" for row in output_rows)
    PREDICTIONS.write_text(serialized, encoding="utf-8")
    freeze = {
        "experiment_id": "M-604",
        "status": "PREDICTIONS_FROZEN_BEFORE_TARGET_LABEL_SCORING",
        "source_turn_sha256": digest(TURNS),
        "source_manifest_sha256": digest(SOURCE_FREEZE),
        "prediction_rows_sha256": digest(PREDICTIONS),
        "prediction_rows": len(output_rows),
        "replay_integrity": replay,
        "prediction_code_sha256": digest(Path(__file__)),
        "target_action_used_by_predictor": False,
        "fixed_temperature": TEMPERATURE,
        "particles": PARTICLES,
    }
    PREDICTION_FREEZE.write_text(json.dumps(freeze, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"frozen_rows": len(output_rows), "prediction_sha256": freeze["prediction_rows_sha256"], "replay_games": replay["game_count"]}))


def action_probabilities(board: Board, racks: list[list[str]], target, lexicon) -> list[float]:
    rack_tiles = [tokens_to_rack(rack) for rack in racks]
    rows = native_softmax_action_probabilities_streaming(
        board, rack_tiles, target, lexicon, TEMPERATURE, compact_dedup=False
    )
    return [float(probability) for probability, _legal_count in rows]


def score_frozen_predictions() -> None:
    scoring_freeze = json.loads(SCORING_FREEZE.read_text(encoding="utf-8"))
    for item in scoring_freeze["files"]:
        path = ROOT / item["path"]
        if digest(path) != item["sha256"] or path.stat().st_size != item["bytes"]:
            raise AssertionError(("pre-scoring freeze mismatch", item["path"]))
    freeze = json.loads(PREDICTION_FREEZE.read_text(encoding="utf-8"))
    if digest(TURNS) != freeze["source_turn_sha256"] or digest(PREDICTIONS) != freeze["prediction_rows_sha256"]:
        raise AssertionError("prediction or source hash changed before scoring")
    prediction_rows = [json.loads(line) for line in PREDICTIONS.read_text(encoding="utf-8").splitlines() if line]
    turns = [json.loads(line) for line in TURNS.read_text(encoding="utf-8").splitlines() if line]
    by_game: dict[int, list[dict]] = defaultdict(list)
    for row in turns:
        by_game[int(row["game_index"])].append(row)
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    scored = []
    for prediction in prediction_rows:
        target = next(row for row in by_game[prediction["game_index"]]
                      if int(row["turn_index"]) == prediction["target_turn"])
        if int(target["player"]) == prediction["search_seat"] or target["move_kind"] != "play":
            continue
        board = board_from_rows(prediction["board_rows"])
        actual = m569.move_from_row(target)
        posterior_weights = [float(item["weight"]) for item in prediction["posterior_racks"]]
        posterior_probs = action_probabilities(
            board, [item["rack"] for item in prediction["posterior_racks"]], actual, lexicon
        )
        uniform_probs = action_probabilities(board, prediction["uniform_racks"], actual, lexicon)
        p_post = sum(w * p for w, p in zip(posterior_weights, posterior_probs, strict=True))
        p_uniform = statistics.fmean(uniform_probs) if uniform_probs else 0.0
        scored.append({
            "game_index": prediction["game_index"],
            "target_turn": prediction["target_turn"],
            "posterior_probability": p_post,
            "uniform_probability": p_uniform,
            "posterior_log_probability": math.log(max(p_post, 1e-300)),
            "uniform_log_probability": math.log(max(p_uniform, 1e-300)),
            "posterior_supported": p_post > 0,
            "uniform_supported": p_uniform > 0,
            "posterior_ess": prediction["posterior_ess"],
            "posterior_updated": prediction["posterior_updated"],
            "posterior_fallback": prediction["posterior_fallback"],
            "posterior_elapsed_ms": prediction["posterior_elapsed_ms"],
        })
    if len(scored) < 30:
        result = {"experiment_id": "M-604", "status": "FAIL_MINIMUM_TARGET_PLAYS", "metrics_computed": False,
                  "eligible_play_targets": len(scored), "minimum": 30, "strength_inference": False}
        RESULTS.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(result))
        return
    by_game_delta = defaultdict(list)
    for row in scored:
        by_game_delta[row["game_index"]].append(row["posterior_log_probability"] - row["uniform_log_probability"])
    game_means = np.asarray([statistics.fmean(by_game_delta[g]) for g in sorted(by_game_delta)])
    rng = np.random.default_rng(604)
    boot = np.empty(20_000)
    for index in range(len(boot)):
        boot[index] = rng.choice(game_means, size=len(game_means), replace=True).mean()
    ci = [float(x) for x in np.quantile(boot, [0.025, 0.975])]
    mean_delta = float(game_means.mean())
    result = {
        "experiment_id": "M-604",
        "status": "PILOT_COMPLETE",
        "interpretation": "reused-cohort predictive pilot only; no playing-strength inference",
        "prediction_freeze_sha256": digest(PREDICTION_FREEZE),
        "eligible_games": len(game_means),
        "eligible_target_plays": len(scored),
        "mean_paired_nats_per_play": mean_delta,
        "game_cluster_bootstrap_ci95": ci,
        "posterior_action_support_rate": statistics.fmean(row["posterior_supported"] for row in scored),
        "uniform_action_support_rate": statistics.fmean(row["uniform_supported"] for row in scored),
        "posterior_updated_rate": statistics.fmean(row["posterior_updated"] for row in scored),
        "posterior_mean_ess": statistics.fmean(row["posterior_ess"] for row in scored),
        "posterior_mean_inference_ms": statistics.fmean(row["posterior_elapsed_ms"] for row in scored),
        "registered_positive_gate": ci[0] > 0.05 and statistics.fmean(row["posterior_supported"] for row in scored) >= 0.70,
        "registered_negative_gate": ci[1] <= 0.0,
        "state_rows": scored,
        "strength_inference": False,
        "default_change_authorized": False,
    }
    RESULTS.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: result[key] for key in (
        "status", "eligible_games", "eligible_target_plays", "mean_paired_nats_per_play",
        "game_cluster_bootstrap_ci95", "posterior_action_support_rate", "registered_positive_gate",
        "registered_negative_gate",
    )}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--predict", action="store_true")
    group.add_argument("--score", action="store_true")
    args = parser.parse_args()
    make_predictions() if args.predict else score_frozen_predictions()
