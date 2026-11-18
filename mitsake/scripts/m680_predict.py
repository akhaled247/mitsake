"""Replay public M680 states and freeze label-blind posterior predictions."""
from __future__ import annotations

import hashlib
import json
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))

from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.m680_composition_belief import exact_composition_from_public_transition
from scrabble_engine.moves import Move
from scrabble_engine.opponent_belief import update_rack_posterior
from scrabble_engine.rules import Placement

EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
TURN_PATH = EXP / "bench-external/M-680_macondo_simming_20296238_180games_turns.jsonl"
MANIFEST = EXP / "M-680_collection_manifest.json"
IMPLEMENTATION_FREEZE = EXP / "M-680_implementation_freeze.json"
PREDICTIONS = EXP / "M-680_label_blind_predictions.json"
PREDICTION_FREEZE = EXP / "M-680_prediction_freeze.json"
FIRST_SEED = 20296238
GAMES = 180
TILE_TYPES = tuple("ABCDEFGHIJKLMNOPQRSTUVWXYZ?")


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
                raise AssertionError(("board overwrote a tile", r, c, old, new))
    if not placements:
        raise AssertionError(("play without board delta", row["seed"], row["turn_index"]))
    return Move(kind="play", placements=tuple(placements))


def uniform_distribution(view) -> list[float]:
    total = sum(view.unseen.values())
    if total <= 0:
        raise AssertionError("empty public unseen pool")
    return [float(view.unseen.get(token, 0)) / total for token in TILE_TYPES]


def particle_distribution(posterior, rack_size: int, uniform: list[float]) -> tuple[list[float], bool]:
    if not posterior.updated or rack_size <= 0 or not posterior.particles:
        return uniform, False
    totals = {token: 0.0 for token in TILE_TYPES}
    total_weight = sum(float(weight) for _, weight in posterior.particles)
    if total_weight <= 0.0:
        return uniform, False
    for rack, weight in posterior.particles:
        for token, count in Counter(rack).items():
            totals[token] += float(weight) * count / rack_size
    values = [totals[token] / total_weight for token in TILE_TYPES]
    if abs(sum(values) - 1.0) > 1e-8:
        raise AssertionError("particle rack composition is not normalized")
    return values, True


def predict_state(state: dict) -> dict:
    view = state["current_view"]
    uniform = uniform_distribution(view)
    control = update_rack_posterior(
        state["previous_view"], state["previous_move"], view,
        rng=random.Random(state["proposal_seed"]), particle_budget=64,
        temperature=6.0, leave_coefficient=1.0, normalized_softmax=True,
        batch_normalized_softmax=True, max_inference_seconds=0.500,
        inference_batch_size=64, deadline_aware_batch=True,
    )
    control_values, control_updated = particle_distribution(
        control, view.opponent_rack_size, uniform
    )
    treatment = exact_composition_from_public_transition(
        state["previous_view"], state["previous_move"], view,
        temperature=6.0, max_worlds=250_000,
    )
    treatment_ok = treatment.elapsed_seconds * 1000.0 <= 1200.0
    return {
        "game_index": state["game_index"], "seed": state["seed"],
        "turn_index": state["turn_index"], "current_bag": state["current_bag"],
        "observed_action_bag_before": state["observed_action_bag_before"],
        "target_rack_size": int(view.opponent_rack_size),
        "split": state["split"], "proposal_seed": state["proposal_seed"],
        "uniform_probabilities": uniform,
        "control": {
            "probabilities": control_values, "updated": control_updated,
            "fallback_reason": control.fallback_reason,
            "particle_count": int(control.particle_count),
            "effective_sample_size": float(control.effective_sample_size),
            "elapsed_ms": float(control.sampling_seconds * 1000.0),
        },
        "treatment": {
            "probabilities": list(treatment.composition) if treatment_ok else uniform,
            "updated": treatment_ok,
            "fallback_reason": None if treatment_ok else "exact_update_over_1200ms",
            "candidate_racks": treatment.candidate_racks,
            "supported_racks": treatment.supported_racks,
            "elapsed_ms": float(treatment.elapsed_seconds * 1000.0),
        },
    }


def replay_and_select(turns: list[dict], panel: dict, lexicon) -> tuple[dict, list[dict]]:
    by_game: dict[int, list[dict]] = defaultdict(list)
    for row in turns:
        if "acting_rack_before" in row and int(row["player"]) == int(row["search_seat"]):
            raise AssertionError(("search rack leak", row["seed"], row["turn_index"]))
        by_game[int(row["game_index"])].append(row)
    if sorted(by_game) != list(range(GAMES)):
        raise AssertionError(("seed/game coverage mismatch", sorted(by_game)))
    panel_games = panel.get("games", [])
    expected_seeds = list(range(FIRST_SEED, FIRST_SEED + GAMES))
    if ([int(g["seed"]) for g in panel_games] != expected_seeds
            or [int(g["game_index"]) for g in panel_games] != list(range(GAMES))):
        raise AssertionError("panel seed/game coverage mismatch")
    if any(game.get("truncated") for game in panel_games):
        raise AssertionError("incomplete game in full-game cohort")

    selected = []
    coverage = []
    replay_rows = 0
    for game_index in range(GAMES):
        records = sorted(by_game[game_index], key=lambda row: int(row["turn_index"]))
        seed = FIRST_SEED + game_index
        if [int(row["turn_index"]) for row in records] != list(range(len(records))):
            raise AssertionError(("noncontiguous turns", seed))
        if not records or not records[-1]["game_over"]:
            raise AssertionError(("game not complete", seed))
        game = Game.new(lexicon, seed=seed)
        search_seat = int(records[0]["search_seat"])
        previous_search_view = previous_search_move = None
        previous_row = None
        selected_state = False
        for row in records:
            if (game.turn != int(row["player"]) or game.scores != row["scores_before"]
                    or board_rows(game) != row["board_before"]
                    or len(game.bag) != int(row["bag_count_before"])
                    or [len(r) for r in game.racks] != row["rack_sizes_before"]):
                raise AssertionError(("public pre-state mismatch", seed, row["turn_index"]))
            player = int(row["player"])
            if player == search_seat:
                if "acting_rack_before" in row:
                    raise AssertionError(("search-side rack leak", seed, row["turn_index"]))
            elif not row.get("acting_rack_before"):
                raise AssertionError(("missing captured Macondo rack", seed, row["turn_index"]))

            view = game.public_view()
            if (not selected_state and player == search_seat
                    and 1 <= len(game.bag) <= 3 and previous_row is not None
                    and int(previous_row["player"]) != search_seat
                    and previous_row["move_kind"] == "play"
                    and previous_search_view is not None
                    and previous_search_move is not None
                    and previous_search_move.kind == "play"
                    and view.opponent_rack_size > 0):
                selected_state = True
                selected.append({
                    "game_index": game_index, "seed": seed,
                    "turn_index": int(row["turn_index"]),
                    "observed_action_bag_before": int(previous_row["bag_count_before"]),
                    "current_bag": len(game.bag), "previous_view": previous_search_view,
                    "previous_move": previous_search_move, "current_view": view,
                    "proposal_seed": seed * 1009 + int(row["turn_index"]),
                    "split": "development" if game_index < 60 else
                             "validation" if game_index < 120 else "heldout",
                })

            move = move_from_row(row)
            game.apply(move)
            if (board_rows(game) != row["board_after"] or game.scores != row["scores_after"]
                    or len(game.bag) != int(row["bag_count_after"])
                    or [len(r) for r in game.racks] != row["rack_sizes_after"]):
                raise AssertionError(("public post-state mismatch", seed, row["turn_index"]))
            if player == search_seat:
                previous_search_view, previous_search_move = view, move
            previous_row = row
            replay_rows += 1
        coverage.append({"game_index": game_index, "seed": seed,
                         "selected": selected_state, "turn_rows": len(records)})
    summary = {
        "games": GAMES, "public_turn_rows": replay_rows,
        "selected_states": len(selected),
        "selected_game_groups": len({s["game_index"] for s in selected}),
        "split_counts": {name: sum(s["split"] == name for s in selected)
                         for name in ("development", "validation", "heldout")},
        "selection_by_game": coverage,
    }
    return summary, selected


def main() -> None:
    if PREDICTIONS.exists() or PREDICTION_FREEZE.exists():
        raise SystemExit("refusing to overwrite M680 prediction artifacts")
    frozen = json.loads(IMPLEMENTATION_FREEZE.read_text(encoding="utf-8"))
    if frozen.get("status") != "FROZEN_PRE_COLLECTION":
        raise SystemExit("M680 implementation freeze is invalid")
    for item in frozen["frozen_files"]:
        path = Path(item["path"])
        if not path.is_absolute():
            path = ROOT / path
        if digest(path.read_bytes()) != item["sha256"] or path.stat().st_size != item["bytes"]:
            raise SystemExit(("frozen source mismatch", item["path"]))
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    turn_bytes = TURN_PATH.read_bytes()
    panel_path = EXP / "bench-external/M-680_macondo_simming_20296238_180games.json"
    panel_bytes = panel_path.read_bytes()
    if (manifest.get("status") != "COMPLETE"
            or manifest.get("seed_range") != [FIRST_SEED, FIRST_SEED + GAMES]
            or manifest.get("implementation_freeze_sha256") != digest(IMPLEMENTATION_FREEZE.read_bytes())
            or manifest.get("turns", {}).get("sha256") != digest(turn_bytes)
            or manifest.get("panel", {}).get("sha256") != digest(panel_bytes)):
        raise AssertionError("M680 collection manifest/hash mismatch")
    raw_turns = [json.loads(line) for line in turn_bytes.decode("utf-8").splitlines() if line.strip()]
    turns = [{k: v for k, v in row.items() if k != "acting_rack_before"} for row in raw_turns]
    panel = json.loads(panel_bytes)
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    replay, states = replay_and_select(turns, panel, lexicon)
    if replay["split_counts"]["heldout"] < 30:
        report = {"experiment_id": "M-680", "status": "COHORT_INFEASIBLE",
                  "metrics_computed": False, "replay": replay,
                  "turn_stream_sha256": digest(turn_bytes)}
        PREDICTIONS.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
        raise SystemExit("fewer than 30 heldout groups; labels remain unopened")
    results = [predict_state(state) for state in states]
    output = {
        "experiment_id": "M-680", "status": "LABEL_BLIND_PREDICTIONS_FROZEN",
        "primary_family": "Belief state, rack inference, and hidden-information modeling",
        "tile_type_order": list(TILE_TYPES), "particle_budget": 64,
        "control_deadline_ms": 500, "treatment_deadline_ms": 1200,
        "temperature": 6.0, "gamma": 1.0, "split_plan": [60, 60, 60],
        "replay": replay,
        "implementation_freeze_sha256": digest(IMPLEMENTATION_FREEZE.read_bytes()),
        "turn_stream_sha256": digest(turn_bytes),
        "panel_sha256": digest(panel_bytes), "predictions": results,
    }
    payload = (json.dumps(output, indent=2) + "\n").encode("utf-8")
    PREDICTIONS.write_bytes(payload)
    freeze = {
        "experiment_id": "M-680", "status": "PREDICTIONS_FROZEN_BEFORE_LABEL_SCORING",
        "prediction_file": PREDICTIONS.name, "prediction_sha256": digest(payload),
        "prediction_bytes": len(payload), "turn_stream_sha256": digest(turn_bytes),
        "panel_sha256": digest(panel_bytes),
        "implementation_freeze_sha256": digest(IMPLEMENTATION_FREEZE.read_bytes()),
        "selected_state_count": len(results),
        "heldout_game_groups": replay["split_counts"]["heldout"],
    }
    PREDICTION_FREEZE.write_text(json.dumps(freeze, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": output["status"], "states": len(results),
                      "split_counts": replay["split_counts"],
                      "prediction_sha256": freeze["prediction_sha256"]}, indent=2))


if __name__ == "__main__":
    main()
