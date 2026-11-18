"""Replay public M642 transitions and freeze paired, label-blind predictions."""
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
TURN_PATH = EXP / "bench-external/M-642_macondo_simming_20271143_80games_turns.jsonl"
MANIFEST = EXP / "M-642_collection_manifest.json"
IMPLEMENTATION_FREEZE = EXP / "M-642_implementation_freeze.json"
PREDICTIONS = EXP / "M-642_label_blind_predictions.json"
PREDICTION_FREEZE = EXP / "M-642_prediction_freeze.json"
TILE_TYPES = tuple("ABCDEFGHIJKLMNOPQRSTUVWXYZ?")


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def verify_frozen_inputs() -> dict:
    frozen = json.loads(IMPLEMENTATION_FREEZE.read_text(encoding="utf-8"))
    if (frozen.get("experiment_id") != "M-642"
            or frozen.get("status") != "FROZEN_PRE_COLLECTION"
            or frozen.get("seed_range") != [20271143, 20271223]):
        raise AssertionError("invalid M642 implementation freeze")
    for item in frozen["frozen_files"]:
        path = Path(item["path"])
        if not path.is_absolute():
            path = ROOT / path
        raw = path.read_bytes()
        if digest(raw) != item["sha256"] or len(raw) != item["bytes"]:
            raise AssertionError(("frozen source mismatch", item["path"]))
    return frozen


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
    for label, gamma in (("control", 1.0), ("treatment", 1.25)):
        started = time.perf_counter()
        posterior = update_rack_posterior(
            state["previous_view"], state["previous_move"], view,
            rng=random.Random(state["proposal_seed"]), particle_budget=64,
            temperature=6.0, leave_coefficient=gamma, normalized_softmax=True,
            batch_normalized_softmax=True, max_inference_seconds=0.500,
            inference_batch_size=64, deadline_aware_batch=True,
        )
        distribution = rack_distribution(posterior.particles, view.opponent_rack_size)
        if not posterior.updated or not distribution:
            distribution = uniform_distribution(view)
        outputs[label] = {
            "temperature": 6.0, "leave_coefficient": gamma,
            "probabilities": [float(distribution.get(token, 0.0)) for token in TILE_TYPES],
            "updated": bool(posterior.updated), "fallback_reason": posterior.fallback_reason,
            "particle_count": int(posterior.particle_count),
            "effective_sample_size": float(posterior.effective_sample_size),
            "elapsed_ms": (time.perf_counter() - started) * 1000.0,
        }
    return {
        "game_index": state["game_index"], "seed": state["seed"],
        "turn_index": state["turn_index"], "observed_action_bag_before": state["observed_action_bag_before"],
        "current_bag": state["current_bag"], "target_rack_size": int(view.opponent_rack_size),
        "uniform_probabilities": [float(uniform_distribution(view).get(t, 0.0)) for t in TILE_TYPES],
        "control": outputs["control"], "treatment": outputs["treatment"],
        "proposal_seed": state["proposal_seed"],
    }


def replay_and_select(turns: list[dict], lexicon) -> tuple[dict, list[dict]]:
    by_game: dict[int, list[dict]] = defaultdict(list)
    for row in turns:
        by_game[int(row["game_index"])].append(row)
    if sorted(by_game) != list(range(80)):
        raise AssertionError(("expected game indices 0..79", sorted(by_game)))
    selected = []
    coverage = []
    replay_rows = 0
    for game_index in range(80):
        records = sorted(by_game[game_index], key=lambda row: int(row["turn_index"]))
        seed = 20271143 + game_index
        if [int(row["turn_index"]) for row in records] != list(range(len(records))):
            raise AssertionError(("noncontiguous turns", seed))
        if len(records) > 16 or not (len(records) == 16 or records[-1]["game_over"]):
            raise AssertionError(("game neither reached 16-ply cap nor ended", seed, len(records)))
        game = Game.new(lexicon, seed=seed)
        search_seat = int(records[0]["search_seat"])
        search_plays = 0
        previous_search_view = previous_search_move = None
        previous_row = None
        selected_game = False
        for row in records:
            if (game.turn != int(row["player"]) or game.scores != row["scores_before"]
                    or board_rows(game) != row["board_before"]
                    or len(game.bag) != int(row["bag_count_before"])
                    or [len(r) for r in game.racks] != row["rack_sizes_before"]):
                raise AssertionError(("public pre-state mismatch", seed, row["turn_index"]))
            if int(row["player"]) == search_seat and "acting_rack_before" in row:
                raise AssertionError(("search-side rack leak", seed, row["turn_index"]))
            view = game.public_view()
            if (not selected_game and game.turn == search_seat and search_plays >= 5
                    and len(game.bag) >= 10 and previous_row is not None
                    and int(previous_row["player"]) != search_seat
                    and previous_row["move_kind"] == "play"
                    and int(previous_row["bag_count_before"]) >= 10
                    and previous_search_view is not None and previous_search_move is not None
                    and previous_search_move.kind == "play"
                    and 1 <= len(previous_search_move.placements) <= 6):
                selected_game = True
                selected.append({
                    "game_index": game_index, "seed": seed,
                    "turn_index": int(row["turn_index"]),
                    "observed_action_bag_before": int(previous_row["bag_count_before"]),
                    "current_bag": len(game.bag), "previous_view": previous_search_view,
                    "previous_move": previous_search_move, "current_view": view,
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
        coverage.append({"game_index": game_index, "seed": seed, "selected": selected_game,
                         "turn_rows": len(records), "reached_cap": len(records) == 16})
    summary = {"games": 80, "public_turn_rows": replay_rows, "all_games_capped_or_ended": True,
               "selected_states": len(selected), "selected_game_groups": len({s["game_index"] for s in selected}),
               "selection_by_game": coverage}
    return summary, selected


def main() -> None:
    if PREDICTIONS.exists() or PREDICTION_FREEZE.exists():
        raise SystemExit("refusing to overwrite M642 prediction artifacts")
    frozen = verify_frozen_inputs()
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    raw = TURN_PATH.read_bytes()
    if (manifest.get("status") != "COMPLETE"
            or manifest.get("freeze_sha256") != digest(IMPLEMENTATION_FREEZE.read_bytes())
            or manifest.get("seed_range") != [20271143, 20271223]
            or manifest.get("turns", {}).get("sha256") != digest(raw)
            or manifest.get("turns", {}).get("bytes") != len(raw)):
        raise AssertionError("M642 collection manifest/turn stream mismatch")
    turns = [{k: v for k, v in json.loads(line).items() if k != "acting_rack_before"}
             for line in raw.decode("utf-8").splitlines() if line.strip()]
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    replay, states = replay_and_select(turns, lexicon)
    if replay["selected_game_groups"] < 60:
        report = {"experiment_id": "M-642", "status": "COHORT_INFEASIBLE",
                  "metrics_computed": False, "replay": replay, "turn_stream_sha256": digest(raw)}
        PREDICTIONS.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
        raise SystemExit("fewer than 60 eligible game groups; labels remain unopened")
    predictions = [predict_one(state) for state in states]
    output = {
        "experiment_id": "M-642", "status": "LABEL_BLIND_PREDICTIONS_FROZEN",
        "primary_family": "Belief state, rack inference, and hidden-information modeling",
        "replay": replay, "tile_type_order": list(TILE_TYPES), "particle_budget": 64,
        "inference_deadline_ms": 500, "inference_batch_size": 64,
        "control_gamma": 1.0, "treatment_gamma": 1.25, "temperature": 6.0,
        "implementation_freeze_sha256": digest(IMPLEMENTATION_FREEZE.read_bytes()),
        "predictions": predictions, "turn_stream_sha256": digest(raw),
    }
    payload = (json.dumps(output, indent=2) + "\n").encode("utf-8")
    PREDICTIONS.write_bytes(payload)
    freeze = {"experiment_id": "M-642", "status": "PREDICTIONS_FROZEN_BEFORE_LABEL_SCORING",
              "prediction_file": PREDICTIONS.name, "prediction_sha256": digest(payload),
              "prediction_bytes": len(payload), "turn_stream_sha256": digest(raw),
              "implementation_freeze_sha256": digest(IMPLEMENTATION_FREEZE.read_bytes()),
              "selected_state_count": len(predictions), "selected_game_groups": replay["selected_game_groups"]}
    PREDICTION_FREEZE.write_text(json.dumps(freeze, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": output["status"], "states": len(predictions),
                      "game_groups": replay["selected_game_groups"],
                      "prediction_sha256": freeze["prediction_sha256"]}, indent=2))


if __name__ == "__main__":
    main()
