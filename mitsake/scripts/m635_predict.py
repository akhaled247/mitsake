"""Freeze label-blind T3 and phase-likelihood rack predictions for M635."""
from __future__ import annotations

import hashlib
import json
import random
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import Move
from scrabble_engine.opponent_belief import update_rack_posterior
from scrabble_engine.rules import Placement

EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
TURN_PATH = EXP / "bench-external/M-635_macondo_simming_20270883_40games_turns.jsonl"
PREDICTIONS = EXP / "M-635_label_blind_predictions.json"
PREDICTION_FREEZE = EXP / "M-635_prediction_freeze.json"
TILE_TYPES = tuple("ABCDEFGHIJKLMNOPQRSTUVWXYZ?")
PHASES = ("high", "low")


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def board_rows(game: Game) -> list[str]:
    return ["".join("." if tile is None else tile.letter.lower() if tile.is_blank else tile.letter
                    for tile in row) for row in game.board.grid]


def move_from_row(row: dict) -> Move:
    kind = row["move_kind"]
    if kind == "pass":
        return Move(kind="pass")
    if kind == "exchange":
        notation = row["move_notation"]
        if not notation.startswith("EXCH "):
            raise AssertionError(("bad exchange notation", notation))
        return Move(kind="exchange", exchange=tuple(notation[5:].replace(" ", "")))
    if kind != "play":
        raise AssertionError(("unknown move kind", kind))
    placements = []
    for r, (before, after) in enumerate(zip(row["board_before"], row["board_after"])):
        if len(before) != 15 or len(after) != 15:
            raise AssertionError("board width mismatch")
        for c, (old, new) in enumerate(zip(before, after)):
            if old == "." and new != ".":
                placements.append(Placement(r, c, new.upper(), new.islower()))
            elif old != new:
                raise AssertionError(("board overwrote existing tile", r, c, old, new))
    if not placements:
        raise AssertionError(("play without board delta", row["seed"], row["turn_index"]))
    return Move(kind="play", placements=tuple(placements))


def rack_distribution(particles, rack_size: int) -> dict[str, float]:
    amounts: Counter[str] = Counter()
    total_weight = 0.0
    for rack, weight in particles:
        total_weight += float(weight)
        for token, count in Counter(rack).items():
            amounts[token] += float(weight) * count / rack_size
    if total_weight <= 0.0:
        return {}
    return {token: amount / total_weight for token, amount in amounts.items()}


def uniform_distribution(view) -> dict[str, float]:
    total = sum(view.unseen.values())
    if total <= 0:
        raise AssertionError("empty unseen pool")
    return {token: view.unseen.get(token, 0) / total for token in TILE_TYPES}


def predict_one(state: dict) -> dict:
    view = state["current_view"]
    outputs = {}
    temperatures = {"t3": 3.0, "phase": 6.0 if state["phase"] == "high" else 4.0}
    for label, temperature in temperatures.items():
        started = time.perf_counter()
        posterior = update_rack_posterior(
            state["previous_view"], state["previous_move"], view,
            rng=random.Random(state["proposal_seed"]), particle_budget=64,
            temperature=temperature, normalized_softmax=True,
            batch_normalized_softmax=True, max_inference_seconds=0.500,
            inference_batch_size=64, deadline_aware_batch=True,
        )
        distribution = rack_distribution(posterior.particles, view.opponent_rack_size)
        if not posterior.updated or not distribution:
            distribution = uniform_distribution(view)
        outputs[label] = {
            "temperature": temperature,
            "probabilities": [float(distribution.get(token, 0.0)) for token in TILE_TYPES],
            "updated": bool(posterior.updated),
            "fallback_reason": posterior.fallback_reason,
            "particle_count": int(posterior.particle_count),
            "effective_sample_size": float(posterior.effective_sample_size),
            "elapsed_ms": (time.perf_counter() - started) * 1000.0,
        }
    return {
        "game_index": state["game_index"], "seed": state["seed"],
        "turn_index": state["turn_index"], "phase": state["phase"],
        "opponent_bag_before": state["opponent_bag_before"],
        "target_rack_size": int(view.opponent_rack_size),
        "uniform_probabilities": [float(uniform_distribution(view).get(t, 0.0)) for t in TILE_TYPES],
        "t3": outputs["t3"], "phase_model": outputs["phase"],
        "proposal_seed": state["proposal_seed"],
    }


def public_replay_and_select(turns: list[dict], lexicon) -> tuple[dict, list[dict]]:
    by_game: dict[int, list[dict]] = defaultdict(list)
    for row in turns:
        by_game[int(row["game_index"])].append(row)
    if sorted(by_game) != list(range(40)):
        raise AssertionError(("expected game indices 0..19", sorted(by_game)))

    selected: list[dict] = []
    coverage = []
    replay_rows = 0
    for game_index in range(40):
        records = sorted(by_game[game_index], key=lambda row: int(row["turn_index"]))
        seed = 20270883 + game_index
        if [int(row["turn_index"]) for row in records] != list(range(len(records))):
            raise AssertionError(("noncontiguous turns", seed))
        game = Game.new(lexicon, seed=seed)
        search_seat = int(records[0]["search_seat"])
        search_plays = 0
        previous_search_view = previous_search_move = None
        previous_row = None
        selected_phase = {phase: False for phase in PHASES}
        for row in records:
            if (game.turn != int(row["player"]) or game.scores != row["scores_before"]
                    or board_rows(game) != row["board_before"]
                    or len(game.bag) != int(row["bag_count_before"])
                    or [len(r) for r in game.racks] != row["rack_sizes_before"]):
                raise AssertionError(("public pre-state mismatch", seed, row["turn_index"]))
            if int(row["player"]) == search_seat and "acting_rack_before" in row:
                raise AssertionError(("search-side rack leak", seed, row["turn_index"]))
            view = game.public_view()
            if (game.turn == search_seat and search_plays >= 5 and len(game.bag) > 0
                    and previous_row is not None and int(previous_row["player"]) != search_seat
                    and previous_row["move_kind"] == "play"
                    and previous_search_view is not None and previous_search_move is not None
                    and previous_search_move.kind == "play"
                    and 1 <= len(previous_search_move.placements) <= 6):
                opponent_bag = int(previous_row["bag_count_before"])
                phase = "high" if opponent_bag >= 10 else "low"
                if not selected_phase[phase]:
                    selected_phase[phase] = True
                    selected.append({
                        "game_index": game_index, "seed": seed,
                        "turn_index": int(row["turn_index"]), "phase": phase,
                        "opponent_bag_before": opponent_bag,
                        "previous_view": previous_search_view,
                        "previous_move": previous_search_move,
                        "current_view": view,
                        "proposal_seed": seed * 1009 + int(row["turn_index"]),
                    })
            move = move_from_row(row)
            game.apply(move)
            if (board_rows(game) != row["board_after"] or game.scores != row["scores_after"]
                    or len(game.bag) != int(row["bag_count_after"])
                    or [len(r) for r in game.racks] != row["rack_sizes_after"]):
                raise AssertionError(("public post-state mismatch", seed, row["turn_index"]))
            if int(row["player"]) == search_seat:
                if move.kind == "play":
                    search_plays += 1
                previous_search_view, previous_search_move = view, move
            previous_row = row
            replay_rows += 1
        if not game.over:
            raise AssertionError(("game did not terminate", seed))
        coverage.append({"game_index": game_index, "seed": seed, **selected_phase})
    phase_counts = {
        phase: {"states": sum(row["phase"] == phase for row in selected),
                "games": len({row["game_index"] for row in selected if row["phase"] == phase})}
        for phase in PHASES
    }
    summary = {"games": 40, "public_turn_rows": replay_rows,
               "complete_terminal_replay": True, "phase_coverage": phase_counts,
               "selection_by_game": coverage}
    return summary, selected


def main() -> None:
    if PREDICTIONS.exists() or PREDICTION_FREEZE.exists():
        raise SystemExit("refusing to overwrite M635 prediction artifacts")
    raw = TURN_PATH.read_bytes()
    # Remove rack labels immediately; this process has no true-rack values.
    turns = [{k: v for k, v in json.loads(line).items() if k != "acting_rack_before"}
             for line in raw.decode("utf-8").splitlines() if line.strip()]
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    replay, states = public_replay_and_select(turns, lexicon)
    eligible = all(replay["phase_coverage"][phase]["games"] >= 20
                   and replay["phase_coverage"][phase]["states"] >= 20 for phase in PHASES)
    if not eligible:
        report = {"experiment_id": "M-635", "status": "FAIL_PHASE_COVERAGE",
                  "metrics_computed": False, "replay": replay,
                  "turn_stream_sha256": digest(raw)}
        PREDICTIONS.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
        raise SystemExit("phase coverage below preregistered minimum; labels remain unopened")
    predictions = [predict_one(state) for state in states]
    output = {
        "experiment_id": "M-635", "status": "LABEL_BLIND_PREDICTIONS_FROZEN",
        "primary_family": "Belief state, rack inference, hidden-information modeling",
        "replay": replay, "tile_type_order": list(TILE_TYPES),
        "particle_budget": 64, "inference_deadline_ms": 500,
        "control_temperature": 3.0, "phase_temperature_map": {"high": 6.0, "low": 4.0},
        "predictions": predictions, "turn_stream_sha256": digest(raw),
    }
    payload = (json.dumps(output, indent=2) + "\n").encode("utf-8")
    PREDICTIONS.write_bytes(payload)
    freeze = {
        "experiment_id": "M-635", "status": "PREDICTIONS_FROZEN_BEFORE_LABEL_SCORING",
        "prediction_file": PREDICTIONS.name, "prediction_sha256": digest(payload),
        "prediction_bytes": len(payload), "turn_stream_sha256": digest(raw),
        "selected_state_count": len(predictions), "phase_coverage": replay["phase_coverage"],
    }
    PREDICTION_FREEZE.write_text(json.dumps(freeze, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": output["status"], "states": len(predictions),
                      "phase_coverage": replay["phase_coverage"],
                      "prediction_sha256": freeze["prediction_sha256"]}, indent=2))


if __name__ == "__main__":
    main()
