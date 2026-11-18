"""Open M642 rack labels only after paired public-state predictions are frozen."""
from __future__ import annotations

import hashlib
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import Move
from scrabble_engine.rules import Placement
from scrabble_engine.tiles import rack_token

EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
TURN_PATH = EXP / "bench-external/M-642_macondo_simming_20271143_80games_turns.jsonl"
PANEL_PATH = EXP / "bench-external/M-642_macondo_simming_20271143_80games.json"
MANIFEST = EXP / "M-642_collection_manifest.json"
IMPLEMENTATION_FREEZE = EXP / "M-642_implementation_freeze.json"
PREDICTIONS = EXP / "M-642_label_blind_predictions.json"
PREDICTION_FREEZE = EXP / "M-642_prediction_freeze.json"
OUT = EXP / "M-642_leave_likelihood_rack_posterior_results.json"
TILE_TYPES = tuple("ABCDEFGHIJKLMNOPQRSTUVWXYZ?")
REPS = 20_000


def sha256(data: bytes) -> str:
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
        if sha256(raw) != item["sha256"] or len(raw) != item["bytes"]:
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
        for c, (old, new) in enumerate(zip(before, after)):
            if old == "." and new != ".":
                placements.append(Placement(r, c, new.upper(), new.islower()))
            elif old != new:
                raise AssertionError(("board overwrite", r, c, old, new))
    if not placements:
        raise AssertionError(("play without board delta", row["seed"], row["turn_index"]))
    return Move(kind="play", placements=tuple(placements))


def brier(probabilities: list[float], actual: Counter[str], rack_size: int) -> float:
    if len(probabilities) != len(TILE_TYPES) or rack_size <= 0:
        raise AssertionError("invalid frozen probability vector or rack size")
    if abs(sum(probabilities) - 1.0) > 1e-8:
        raise AssertionError(("probability vector not normalized", sum(probabilities)))
    return sum((probabilities[i] - actual[token] / rack_size) ** 2
               for i, token in enumerate(TILE_TYPES)) / len(TILE_TYPES)


def main() -> None:
    if OUT.exists():
        raise SystemExit("refusing to overwrite M642 scoring output")
    implementation = verify_frozen_inputs()
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    freeze = json.loads(PREDICTION_FREEZE.read_text(encoding="utf-8"))
    prediction_bytes = PREDICTIONS.read_bytes()
    turn_bytes = TURN_PATH.read_bytes()
    if (manifest.get("status") != "COMPLETE"
            or manifest.get("freeze_sha256") != sha256(IMPLEMENTATION_FREEZE.read_bytes())
            or manifest.get("seed_range") != [20271143, 20271223]
            or manifest.get("turns", {}).get("sha256") != sha256(turn_bytes)
            or manifest.get("turns", {}).get("bytes") != len(turn_bytes)):
        raise SystemExit("collection manifest/turn stream mismatch")
    if (freeze.get("status") != "PREDICTIONS_FROZEN_BEFORE_LABEL_SCORING"
            or sha256(prediction_bytes) != freeze.get("prediction_sha256")
            or freeze.get("turn_stream_sha256") != sha256(turn_bytes)
            or freeze.get("implementation_freeze_sha256") != sha256(IMPLEMENTATION_FREEZE.read_bytes())):
        raise SystemExit("prediction freeze mismatch; rack labels remain unopened")
    predictions = json.loads(prediction_bytes)
    if predictions.get("status") != "LABEL_BLIND_PREDICTIONS_FROZEN":
        raise SystemExit("prediction artifact is not label-blind/frozen")
    panel_bytes = PANEL_PATH.read_bytes()
    if (manifest.get("panel", {}).get("sha256") != sha256(panel_bytes)
            or manifest.get("panel", {}).get("bytes") != len(panel_bytes)):
        raise SystemExit("collection panel hash mismatch")
    panel = json.loads(panel_bytes)
    expected_seeds = list(range(20271143, 20271223))
    if ([int(game["seed"]) for game in panel.get("games", [])] != expected_seeds
            or [int(game["game_index"]) for game in panel.get("games", [])] != list(range(80))):
        raise AssertionError("M642 panel seed/game coverage mismatch")
    if sha256(turn_bytes) != freeze.get("turn_stream_sha256"):
        raise SystemExit("turn stream changed after prediction freeze")

    turns = [json.loads(line) for line in turn_bytes.decode("utf-8").splitlines() if line.strip()]
    by_game: dict[int, list[dict]] = defaultdict(list)
    for row in turns:
        by_game[int(row["game_index"])].append(row)
    if sorted(by_game) != list(range(80)):
        raise AssertionError(("expected 80 games", sorted(by_game)))
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    replay_games = []
    for game_index in range(80):
        records = sorted(by_game[game_index], key=lambda row: int(row["turn_index"]))
        seed = 20271143 + game_index
        if [int(row["turn_index"]) for row in records] != list(range(len(records))):
            raise AssertionError(("noncontiguous turns", seed))
        if len(records) > 16 or not (len(records) == 16 or records[-1]["game_over"]):
            raise AssertionError(("game did not reach cap or finish", seed))
        game = Game.new(lexicon, seed=seed)
        search_seat = int(records[0]["search_seat"])
        for row in records:
            if (game.turn != int(row["player"]) or game.scores != row["scores_before"]
                    or board_rows(game) != row["board_before"]
                    or len(game.bag) != int(row["bag_count_before"])
                    or [len(r) for r in game.racks] != row["rack_sizes_before"]):
                raise AssertionError(("pre-state mismatch", seed, row["turn_index"]))
            player = int(row["player"])
            if player == search_seat:
                if "acting_rack_before" in row:
                    raise AssertionError(("search rack leak", seed, row["turn_index"]))
            elif row.get("acting_rack_before") != rack_token(game.racks[player]):
                raise AssertionError(("Macondo rack label mismatch", seed, row["turn_index"]))
            game.apply(move_from_row(row))
            if (board_rows(game) != row["board_after"] or game.scores != row["scores_after"]
                    or len(game.bag) != int(row["bag_count_after"])
                    or [len(r) for r in game.racks] != row["rack_sizes_after"]):
                raise AssertionError(("post-state mismatch", seed, row["turn_index"]))
        replay_games.append({"game_index": game_index, "seed": seed, "turn_rows": len(records),
                             "reached_cap": len(records) == 16})

    observations = []
    for pred in predictions["predictions"]:
        game_index, seed, target_turn = int(pred["game_index"]), int(pred["seed"]), int(pred["turn_index"])
        game = Game.new(lexicon, seed=seed)
        target = None
        for row in sorted(by_game[game_index], key=lambda item: int(item["turn_index"])):
            if int(row["turn_index"]) == target_turn:
                if game.turn != int(row["player"]) or game.turn != int(row["search_seat"]):
                    raise AssertionError(("selected turn is not search decision", seed, target_turn))
                target = Counter("?" if tile.is_blank else tile.letter for tile in game.racks[1 - game.turn])
                if sum(target.values()) != int(pred["target_rack_size"]):
                    raise AssertionError(("target rack size mismatch", seed, target_turn))
                break
            game.apply(move_from_row(row))
        if target is None:
            raise AssertionError(("prediction turn absent", seed, target_turn))
        observations.append({
            "game_index": game_index, "seed": seed, "turn_index": target_turn,
            "current_bag": pred["current_bag"],
            "brier_treatment_minus_control": brier(pred["treatment"]["probabilities"], target, pred["target_rack_size"])
                                             - brier(pred["control"]["probabilities"], target, pred["target_rack_size"]),
            "brier_control": brier(pred["control"]["probabilities"], target, pred["target_rack_size"]),
            "brier_treatment": brier(pred["treatment"]["probabilities"], target, pred["target_rack_size"]),
            "brier_uniform": brier(pred["uniform_probabilities"], target, pred["target_rack_size"]),
            "updated_control": pred["control"]["updated"], "updated_treatment": pred["treatment"]["updated"],
            "elapsed_ms_control": pred["control"]["elapsed_ms"],
            "elapsed_ms_treatment": pred["treatment"]["elapsed_ms"],
            "fallback_control": pred["control"]["fallback_reason"],
            "fallback_treatment": pred["treatment"]["fallback_reason"],
        })
    if len({row["game_index"] for row in observations}) < 60:
        raise AssertionError("selected group count fell below preregistered threshold")

    game_rows = {row["game_index"]: row for row in observations}
    ids = sorted(game_rows)
    deltas = np.array([game_rows[i]["brier_treatment_minus_control"] for i in ids], dtype=float)
    rng = np.random.default_rng(64250001)
    samples = rng.integers(0, len(ids), size=(REPS, len(ids)))
    boot = deltas[samples].mean(axis=1)
    ci = [float(x) for x in np.quantile(boot, [0.025, 0.975])]
    mean_delta = float(deltas.mean())
    mean_uniform_delta = float(np.mean([game_rows[i]["brier_treatment"] - game_rows[i]["brier_uniform"] for i in ids]))
    complete_control = float(np.mean([game_rows[i]["updated_control"] for i in ids]))
    complete_treatment = float(np.mean([game_rows[i]["updated_treatment"] for i in ids]))
    primary_pass = ci[1] < -0.00001
    compute_pass = complete_control >= 0.75 and complete_treatment >= 0.75
    uniform_pass = mean_uniform_delta <= 0.00010
    output = {
        "experiment_id": "M-642", "status": "SCORED_INTEGRITY_PASS",
        "interpretation": "leave-weighted action-likelihood transfer to hidden-rack composition prediction only; no strength claim",
        "primary_family": "Belief state, rack inference, and hidden-information modeling",
        "replay_integrity": {"games": replay_games, "game_count": 80,
                             "turn_rows": sum(len(by_game[i]) for i in range(80)), "status": "PASS"},
        "prediction_sha256": freeze["prediction_sha256"], "turn_stream_sha256": sha256(turn_bytes),
        "selected_states": len(observations), "game_clusters": len(ids), "observations": observations,
        "primary": {"mean_brier_treatment_minus_control": mean_delta, "game_cluster_bootstrap_ci95": ci,
                    "upper_ci_lt_minus_0_00001": primary_pass,
                    "updated_fraction_control": complete_control,
                    "updated_fraction_treatment": complete_treatment,
                    "compute_feasibility_pass": compute_pass,
                    "mean_brier_treatment_minus_uniform": mean_uniform_delta,
                    "uniform_guardrail_pass": uniform_pass,
                    "predictive_gate_pass": primary_pass and compute_pass and uniform_pass},
        "bootstrap_replicates": REPS, "bootstrap_seed": 64250001,
    }
    OUT.write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": output["status"], "primary": output["primary"]}, indent=2))


if __name__ == "__main__":
    main()
