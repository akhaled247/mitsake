"""Open rack labels only after the M634 prediction artifact is frozen."""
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
TURN_PATH = EXP / "bench-external/M-634_macondo_simming_20270863_20games_turns.jsonl"
PREDICTIONS = EXP / "M-634_label_blind_predictions.json"
PREDICTION_FREEZE = EXP / "M-634_prediction_freeze.json"
OUT = EXP / "M-634_phase_likelihood_rack_posterior_results.json"
TILE_TYPES = tuple("ABCDEFGHIJKLMNOPQRSTUVWXYZ?")
PHASES = ("high", "low")
REPS = 20_000


def sha256(data: bytes) -> str:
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


def verify_replay(by_game: dict[int, list[dict]], lexicon) -> dict:
    reports = []
    for game_index in range(20):
        records = sorted(by_game[game_index], key=lambda row: int(row["turn_index"]))
        seed = 20270863 + game_index
        if [int(row["turn_index"]) for row in records] != list(range(len(records))):
            raise AssertionError(("noncontiguous turns", seed))
        game = Game.new(lexicon, seed=seed)
        search_seat = int(records[0]["search_seat"])
        for row in records:
            if (game.turn != int(row["player"]) or game.scores != row["scores_before"]
                    or board_rows(game) != row["board_before"]
                    or len(game.bag) != int(row["bag_count_before"])
                    or [len(r) for r in game.racks] != row["rack_sizes_before"]):
                raise AssertionError(("pre-state replay mismatch", seed, row["turn_index"]))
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
                raise AssertionError(("post-state replay mismatch", seed, row["turn_index"]))
        if not game.over or not records[-1]["game_over"]:
            raise AssertionError(("incomplete terminal game", seed))
        reports.append({"game_index": game_index, "seed": seed,
                        "turn_rows": len(records), "terminal": True})
    return {"games": reports, "game_count": 20,
            "turn_rows": sum(row["turn_rows"] for row in reports), "integrity": "PASS"}


def main() -> None:
    if OUT.exists():
        raise SystemExit("refusing to overwrite M634 scoring output")
    freeze = json.loads(PREDICTION_FREEZE.read_text(encoding="utf-8"))
    prediction_bytes = PREDICTIONS.read_bytes()
    if (freeze.get("status") != "PREDICTIONS_FROZEN_BEFORE_LABEL_SCORING"
            or sha256(prediction_bytes) != freeze.get("prediction_sha256")):
        raise SystemExit("prediction freeze mismatch; rack labels remain unopened")
    predictions = json.loads(prediction_bytes)
    if predictions.get("status") != "LABEL_BLIND_PREDICTIONS_FROZEN":
        raise SystemExit("prediction artifact is not label-blind/frozen")

    # Only after the prediction hash passes do we open the rack-bearing turn stream.
    turn_bytes = TURN_PATH.read_bytes()
    if sha256(turn_bytes) != freeze.get("turn_stream_sha256"):
        raise SystemExit("turn stream changed after prediction freeze")
    turns = [json.loads(line) for line in turn_bytes.decode("utf-8").splitlines() if line.strip()]
    by_game: dict[int, list[dict]] = defaultdict(list)
    for row in turns:
        by_game[int(row["game_index"])].append(row)
    if sorted(by_game) != list(range(20)):
        raise AssertionError(("expected game indices 0..19", sorted(by_game)))
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    replay = verify_replay(by_game, lexicon)

    state_rows = []
    for pred in predictions["predictions"]:
        game_index = int(pred["game_index"])
        turn_index = int(pred["turn_index"])
        records = by_game[game_index]
        seed = int(pred["seed"])
        game = Game.new(lexicon, seed=seed)
        target = None
        for row in sorted(records, key=lambda item: int(item["turn_index"])):
            if int(row["turn_index"]) == turn_index:
                if game.turn != int(row["player"]):
                    raise AssertionError(("label turn mismatch", seed, turn_index))
                target = Counter("?" if tile.is_blank else tile.letter
                                 for tile in game.racks[1 - game.turn])
                if sum(target.values()) != int(pred["target_rack_size"]):
                    raise AssertionError(("target rack size mismatch", seed, turn_index))
                break
            game.apply(move_from_row(row))
        if target is None:
            raise AssertionError(("prediction turn absent", seed, turn_index))
        row = {
            "game_index": game_index, "seed": seed, "turn_index": turn_index,
            "phase": pred["phase"], "opponent_bag_before": pred["opponent_bag_before"],
            "brier_t3": brier(pred["t3"]["probabilities"], target, pred["target_rack_size"]),
            "brier_phase": brier(pred["phase_model"]["probabilities"], target, pred["target_rack_size"]),
            "brier_uniform": brier(pred["uniform_probabilities"], target, pred["target_rack_size"]),
            "updated_t3": pred["t3"]["updated"],
            "updated_phase": pred["phase_model"]["updated"],
            "fallback_t3": pred["t3"]["fallback_reason"],
            "fallback_phase": pred["phase_model"]["fallback_reason"],
            "elapsed_ms_t3": pred["t3"]["elapsed_ms"],
            "elapsed_ms_phase": pred["phase_model"]["elapsed_ms"],
        }
        state_rows.append(row)

    game_phase: dict[tuple[int, str], dict[str, float]] = {}
    for row in state_rows:
        game_phase[(row["game_index"], row["phase"])] = {
            "delta": row["brier_phase"] - row["brier_t3"],
            "uniform_delta": row["brier_phase"] - row["brier_uniform"],
        }
    game_ids = sorted({row["game_index"] for row in state_rows})
    if any(sum((game_id, phase) in game_phase for game_id in game_ids) < 15 for phase in PHASES):
        raise AssertionError("frozen phase coverage fell below the registered minimum")

    def stat(sampled_games: list[int], field: str, phase: str | None = None) -> float:
        phase_means = []
        for current_phase in (PHASES if phase is None else (phase,)):
            values = [game_phase[(game_id, current_phase)][field]
                      for game_id in sampled_games if (game_id, current_phase) in game_phase]
            if not values:
                continue
            phase_means.append(float(np.mean(values)))
        return float(np.mean(phase_means))

    rng = np.random.default_rng(634)
    primary = stat(game_ids, "delta")
    uniform_delta = stat(game_ids, "uniform_delta")
    boot = np.empty(REPS)
    phase_boot = {phase: np.empty(REPS) for phase in PHASES}
    for index in range(REPS):
        sample = rng.choice(game_ids, size=len(game_ids), replace=True).tolist()
        boot[index] = stat(sample, "delta")
        for phase in PHASES:
            phase_boot[phase][index] = stat(sample, "delta", phase)
    ci = [float(value) for value in np.quantile(boot, [0.025, 0.975])]
    phase_stats = {}
    for phase in PHASES:
        point = stat(game_ids, "delta", phase)
        phase_ci = [float(value) for value in np.quantile(phase_boot[phase], [0.025, 0.975])]
        phase_rows = [row for row in state_rows if row["phase"] == phase]
        complete_t3 = sum(row["updated_t3"] for row in phase_rows) / len(phase_rows)
        complete_phase = sum(row["updated_phase"] for row in phase_rows) / len(phase_rows)
        phase_stats[phase] = {
            "states": len(phase_rows), "games": len({row["game_index"] for row in phase_rows}),
            "mean_brier_phase_minus_t3": point, "bootstrap_ci95": phase_ci,
            "updated_fraction_t3": complete_t3, "updated_fraction_phase": complete_phase,
            "mean_brier_t3": float(np.mean([row["brier_t3"] for row in phase_rows])),
            "mean_brier_phase": float(np.mean([row["brier_phase"] for row in phase_rows])),
            "mean_brier_uniform": float(np.mean([row["brier_uniform"] for row in phase_rows])),
        }
    updated_gate = all(
        phase_stats[phase][key] >= 0.75
        for phase in PHASES
        for key in ("updated_fraction_t3", "updated_fraction_phase")
    )
    primary_pass = ci[1] < -0.00001
    phase_guard = all(phase_stats[phase]["mean_brier_phase_minus_t3"] <= 0.00010 for phase in PHASES)
    calibration_guard = uniform_delta <= 0.00010
    output = {
        "experiment_id": "M-634", "status": "SCORED_INTEGRITY_PASS",
        "interpretation": "hidden-rack composition prediction only; no strength claim",
        "primary_family": "Belief state, rack inference, hidden-information modeling",
        "replay_integrity": replay,
        "prediction_sha256": freeze["prediction_sha256"],
        "turn_stream_sha256": sha256(turn_bytes),
        "selected_states": len(state_rows), "game_clusters": len(game_ids),
        "phase_results": phase_stats,
        "primary": {
            "equal_phase_weighted_mean_brier_phase_minus_t3": primary,
            "game_cluster_bootstrap_ci95": ci,
            "upper_ci_lt_minus_0_00001": primary_pass,
            "uniform_reference_mean_brier_phase_minus_uniform": uniform_delta,
            "coverage_gate_pass": updated_gate,
            "phase_noninferiority_guard_pass": phase_guard,
            "uniform_calibration_guard_pass": calibration_guard,
            "predictive_gate_pass": primary_pass and updated_gate and phase_guard and calibration_guard,
        },
        "bootstrap_replicates": REPS, "bootstrap_seed": 634,
        "observations": state_rows,
    }
    OUT.write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": output["status"], "primary": output["primary"],
                      "phase_results": phase_stats}, indent=2))


if __name__ == "__main__":
    main()
