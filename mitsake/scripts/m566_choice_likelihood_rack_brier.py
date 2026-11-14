"""M566: test whether calibrated action-likelihood temperature improves rack beliefs."""
from __future__ import annotations

import hashlib
import json
import random
import statistics
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import Move
from scrabble_engine.opponent_belief import update_rack_posterior
from scrabble_engine.rules import Placement

EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
TURNS = EXP / "bench-external" / "M-566_macondo_simming_20269818_20games_turns.jsonl"
OUT = EXP / "M-566_choice_likelihood_rack_brier_results.json"
ANALYSIS_FREEZE = EXP / "M-566_analysis_freeze.json"
TILE_TYPES = tuple("ABCDEFGHIJKLMNOPQRSTUVWXYZ?")
BOOTSTRAP_REPS = 20_000
BOOTSTRAP_SEED = 566


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def board_rows(game: Game) -> list[str]:
    return ["".join("." if tile is None else tile.letter.lower() if tile.is_blank else tile.letter
                    for tile in row) for row in game.board.grid]


def new_tile_count(row: dict) -> int:
    return sum(1 for before, after in zip(row["board_before"], row["board_after"])
               for old, new in zip(before, after) if old == "." and new != ".")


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
                raise AssertionError(("board overwrote an existing tile", r, c, old, new))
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


def brier(prediction: dict[str, float], actual: Counter[str]) -> float:
    size = sum(actual.values())
    return sum((prediction.get(token, 0.0) - actual[token] / size) ** 2
               for token in TILE_TYPES) / len(TILE_TYPES)


def replay_integrity(by_game: dict[int, list[dict]], lexicon) -> dict:
    reports = []
    for game_index in range(20):
        records = sorted(by_game[game_index], key=lambda row: int(row["turn_index"]))
        seed = 20269818 + game_index
        if [int(row["turn_index"]) for row in records] != list(range(len(records))):
            raise AssertionError(("noncontiguous turns", seed))
        game = Game.new(lexicon, seed=seed)
        search_seat = int(records[0]["search_seat"])
        for row in records:
            if (game.turn != int(row["player"]) or game.scores != row["scores_before"]
                    or board_rows(game) != row["board_before"] or len(game.bag) != int(row["bag_count_before"])
                    or [len(r) for r in game.racks] != row["rack_sizes_before"]):
                raise AssertionError(("pre-state replay mismatch", seed, row["turn_index"]))
            player = int(row["player"])
            if player == search_seat:
                if "acting_rack_before" in row:
                    raise AssertionError(("search rack leakage", seed, row["turn_index"]))
            else:
                from scrabble_engine.tiles import rack_token
                if row.get("acting_rack_before") != rack_token(game.racks[player]):
                    raise AssertionError(("Macondo rack telemetry mismatch", seed, row["turn_index"]))
            game.apply(move_from_row(row))
            if (board_rows(game) != row["board_after"] or game.scores != row["scores_after"]
                    or len(game.bag) != int(row["bag_count_after"])
                    or [len(r) for r in game.racks] != row["rack_sizes_after"]):
                raise AssertionError(("post-state replay mismatch", seed, row["turn_index"]))
        if not game.over:
            raise AssertionError(("game did not terminate", seed))
        reports.append({"seed": seed, "turn_rows": len(records), "terminal": True, "end_reason": game.end_reason})
    return {"games": reports, "game_count": len(reports), "turn_rows": sum(r["turn_rows"] for r in reports)}


def infer_predictions(previous_view, previous_move, current_view, *, seed: int) -> tuple[dict, dict]:
    outputs = []
    for temperature in (3.0, 4.0):
        posterior = update_rack_posterior(
            previous_view, previous_move, current_view,
            rng=random.Random(seed), particle_budget=64, temperature=temperature,
            normalized_softmax=True, batch_normalized_softmax=True,
            max_inference_seconds=0.500, inference_batch_size=64,
            deadline_aware_batch=True,
        )
        distribution = rack_distribution(posterior.particles, current_view.opponent_rack_size)
        if not posterior.updated or not distribution:
            distribution = uniform_distribution(current_view)
        outputs.append((distribution, posterior))
    return outputs[0], outputs[1]


def actual_rack_at_turn(records: list[dict], lexicon, target_turn: int, player: int) -> Counter[str]:
    game = Game.new(lexicon, seed=int(records[0]["seed"]))
    for row in records:
        if int(row["turn_index"]) == target_turn:
            if game.turn != player or board_rows(game) != row["board_before"]:
                raise AssertionError(("label replay mismatch", row["seed"], target_turn))
            return Counter("?" if tile.is_blank else tile.letter for tile in game.racks[1 - player])
        game.apply(move_from_row(row))
    raise AssertionError(("target turn missing", records[0]["seed"], target_turn))


def main() -> None:
    started = time.perf_counter()
    analysis_freeze = json.loads(ANALYSIS_FREEZE.read_text(encoding="utf-8"))
    for frozen in analysis_freeze["files"]:
        path = ROOT / frozen["path"]
        data = path.read_bytes()
        if hashlib.sha256(data).hexdigest() != frozen["sha256"] or len(data) != frozen["bytes"]:
            raise AssertionError(("analysis freeze mismatch", frozen["path"]))
    turns = [json.loads(line) for line in TURNS.read_text(encoding="utf-8").splitlines() if line.strip()]
    by_game: dict[int, list[dict]] = defaultdict(list)
    for row in turns:
        by_game[int(row["game_index"])].append(row)
    if sorted(by_game) != list(range(20)):
        raise AssertionError(("expected game indices 0..19", sorted(by_game)))
    for game_index in range(20):
        if not by_game[game_index][-1]["game_over"]:
            raise AssertionError(("incomplete game", game_index))
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    replay_report = replay_integrity(by_game, lexicon)

    selected_states = []
    selection_counts = []
    for game_index in range(20):
        records = by_game[game_index]
        seed = 20269818 + game_index
        game = Game.new(lexicon, seed=seed)
        search_seat = int(records[0]["search_seat"])
        search_plays = 0
        previous_search_view = None
        previous_search_move = None
        previous_search_row = None
        previous_row = None
        selected = False
        for row in records:
            view = game.public_view()
            if (not selected and game.turn == search_seat and search_plays >= 5 and len(game.bag) >= 25
                    and previous_row is not None and int(previous_row["player"]) != search_seat
                    and previous_row["move_kind"] == "play"
                    and previous_search_row is not None and previous_search_move is not None
                    and previous_search_move.kind == "play"
                    and 1 <= len(previous_search_move.placements) <= 6):
                if previous_search_view is None:
                    raise AssertionError("eligible state lacks previous own view")
                selected_states.append({
                    "game_index": game_index, "seed": seed, "turn_index": int(row["turn_index"]),
                    "bag_count": len(game.bag), "previous_view": previous_search_view,
                    "previous_move": previous_search_move, "current_view": view,
                    "search_seat": search_seat,
                })
                selected = True
            move = move_from_row(row)
            game.apply(move)
            if int(row["player"]) == search_seat:
                if move.kind == "play":
                    search_plays += 1
                previous_search_view, previous_search_move, previous_search_row = view, move, row
            previous_row = row
        selection_counts.append({"game_index": game_index, "selected": selected})

    if len(selected_states) < 15:
        output = {"experiment_id": "M-566", "status": "FAIL_FEASIBILITY_MINIMUM_STATES",
                  "metrics_computed": False, "selected_states": len(selected_states),
                  "minimum_states": 15, "replay_integrity": replay_report,
                  "selection_counts": selection_counts, "turn_stream_sha256": digest(TURNS)}
        OUT.write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(output, indent=2))
        return

    state_rows = []
    for state in selected_states:
        seed_rng = state["seed"] * 1009 + state["turn_index"]
        (pred3, post3), (pred4, post4) = infer_predictions(
            state["previous_view"], state["previous_move"], state["current_view"], seed=seed_rng
        )
        actual = actual_rack_at_turn(
            by_game[state["game_index"]], lexicon, state["turn_index"], state["search_seat"]
        )
        uniform = uniform_distribution(state["current_view"])
        state_rows.append({
            "game_index": state["game_index"], "seed": state["seed"],
            "turn_index": state["turn_index"], "bag_count": state["bag_count"],
            "brier_t3": brier(pred3, actual), "brier_t4": brier(pred4, actual),
            "brier_uniform": brier(uniform, actual),
            "updated_t3": bool(post3.updated), "updated_t4": bool(post4.updated),
            "fallback_t3": post3.fallback_reason, "fallback_t4": post4.fallback_reason,
            "particles_t3": post3.particle_count, "particles_t4": post4.particle_count,
            "ess_t3": post3.effective_sample_size, "ess_t4": post4.effective_sample_size,
            "elapsed_ms_t3": post3.sampling_seconds * 1000.0,
            "elapsed_ms_t4": post4.sampling_seconds * 1000.0,
        })

    d43 = np.asarray([row["brier_t4"] - row["brier_t3"] for row in state_rows], dtype=float)
    d4u = np.asarray([row["brier_t4"] - row["brier_uniform"] for row in state_rows], dtype=float)
    rng = np.random.default_rng(BOOTSTRAP_SEED)
    boot = np.empty(BOOTSTRAP_REPS)
    for i in range(BOOTSTRAP_REPS):
        indexes = rng.integers(0, len(state_rows), size=len(state_rows))
        boot[i] = d43[indexes].mean()
    ci = [float(v) for v in np.quantile(boot, [0.025, 0.975])]
    output = {
        "experiment_id": "M-566", "status": "PASS_MINIMUM_STATES",
        "interpretation": "hidden-rack composition calibration only; no strength claim",
        "replay_integrity": replay_report, "selection_counts": selection_counts,
        "selected_states": len(state_rows), "one_state_per_game": True,
        "primary": {"mean_brier_t4_minus_t3": float(d43.mean()),
                    "game_cluster_bootstrap_ci95": ci,
                    "support_upper_ci_lt_minus_0_00001": ci[1] < -0.00001,
                    "falsification_lower_ci_ge_0": ci[0] >= 0.0},
        "descriptives": {"mean_brier_t3": float(np.mean([r["brier_t3"] for r in state_rows])),
                         "mean_brier_t4": float(np.mean([r["brier_t4"] for r in state_rows])),
                         "mean_brier_uniform": float(np.mean([r["brier_uniform"] for r in state_rows])),
                         "mean_brier_t4_minus_uniform": float(d4u.mean()),
                         "t3_updates": sum(r["updated_t3"] for r in state_rows),
                         "t4_updates": sum(r["updated_t4"] for r in state_rows),
                         "mean_t3_elapsed_ms": statistics.mean(r["elapsed_ms_t3"] for r in state_rows),
                         "mean_t4_elapsed_ms": statistics.mean(r["elapsed_ms_t4"] for r in state_rows)},
        "particle_budget": 64, "inference_deadline_ms": 500,
        "proposal_rng_common_random_numbers": True,
        "turn_stream_sha256": digest(TURNS),
        "analysis_freeze_sha256": digest(ANALYSIS_FREEZE),
        "elapsed_seconds": time.perf_counter() - started,
        "observations": state_rows,
    }
    OUT.write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in output.items() if k not in {"observations", "selection_counts"}}, indent=2))


if __name__ == "__main__":
    main()
