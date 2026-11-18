"""Frozen M667 replay and prequential evaluation for online action models."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
ENGINE = ROOT / "mitsake"
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
DATA = EXP / "M-667_data"
TURN_FILES = {
    "development": DATA / "M-667_development_turns.jsonl",
    "heldout": DATA / "M-667_heldout_turns.jsonl",
}
PANEL_FILES = {
    "development": DATA / "M-667_development_panel.json",
    "heldout": DATA / "M-667_heldout_panel.json",
}
SPLITS = {
    "development": (20296048, 20296088),
    "heldout": (20296088, 20296128),
}
GAMMAS = (0.75, 1.0, 1.25, 1.5, 2.0)
BASELINE_GAMMA = 1.25
BOOTSTRAP_SEED = 6675001
BOOTSTRAP_REPLICATES = 10_000

sys.path.insert(0, str(ENGINE))
sys.path.insert(0, str(ENGINE / "scripts"))
import m632_score_phase_policy as replay
from scrabble_engine.bayesian_action_mixture import (
    score_prequential_actions,
)
from scrabble_engine.evaluate import equity, leave_value, remaining_letters
from scrabble_engine.klv2_reader import lexicon_uses_klv2
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_plays


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def extract_and_replay(
    turns_path: Path,
    expected_seeds: list[int],
    expected_game_indices: list[int],
    panel_by_index: dict[int, dict],
) -> tuple[dict[int, list[dict]], dict]:
    raw = [json.loads(line) for line in turns_path.read_text(encoding="utf-8").splitlines() if line.strip()]
    if not expected_seeds:
        raise ValueError("expected seed list is empty")
    by_game: dict[int, list[dict]] = defaultdict(list)
    for row in raw:
        if row.get("experiment_id") != "M-667" or row.get("schema_version") != 1:
            raise AssertionError("unexpected turn telemetry schema or experiment id")
        by_game[int(row["game_index"])].append(row)
    if len(expected_seeds) != len(expected_game_indices):
        raise ValueError("expected seed and game-index vectors differ in length")
    expected_seed_by_index = dict(zip(expected_game_indices, expected_seeds))
    if sorted(by_game) != expected_game_indices:
        raise AssertionError(("game ids", sorted(by_game), expected_game_indices))

    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    if lexicon.name.lower() != "nwl23" or not lexicon_uses_klv2(lexicon.name):
        raise AssertionError(("NWL23/KLv2 not active", lexicon.name))
    eligible_by_game: dict[int, list[dict]] = defaultdict(list)
    replayed = exchanges = passes = settlement_rows = rack_leaks = 0

    for game_id, game_rows in by_game.items():
        game_rows.sort(key=lambda row: int(row["turn_index"]))
        if [int(row["turn_index"]) for row in game_rows] != list(range(len(game_rows))):
            raise AssertionError(("turn gap", game_id))
        if len(game_rows) > 16 or (not game_rows[-1].get("game_over") and len(game_rows) != 16):
            raise AssertionError(("invalid cap/terminal boundary", game_id, len(game_rows)))
        seeds = {int(row["seed"]) for row in game_rows}
        if seeds != {expected_seed_by_index[game_id]}:
            raise AssertionError(("seed mismatch", game_id, seeds))
        panel_game = panel_by_index[game_id]
        if (
            int(panel_game["turn_count"]) != len(game_rows)
            or bool(panel_game["truncated"]) != (len(game_rows) == 16 and not game_rows[-1].get("game_over"))
            or int(panel_game["search_seat"]) != (0 if game_id % 2 == 0 else 1)
        ):
            raise AssertionError(("panel/turn metadata mismatch", game_id))

        for row in game_rows:
            if int(row["game_index"]) != game_id or int(row["search_seat"]) != int(panel_game["search_seat"]):
                raise AssertionError(("game/seat metadata mismatch", game_id, row["turn_index"]))
            if row.get("agent_id") not in {"search", "macondo-simming"}:
                raise AssertionError(("unexpected acting agent", row.get("agent_id")))
            player = int(row["player"])
            expected_agent = "search" if player == int(panel_game["search_seat"]) else "macondo-simming"
            if row["agent_id"] != expected_agent:
                raise AssertionError(("player/agent mismatch", game_id, row["turn_index"]))
            is_macondo = row["agent_id"] == "macondo-simming"
            if not is_macondo:
                rack_leaks += int("acting_rack_before" in row)
                continue
            if "acting_rack_before" not in row:
                raise AssertionError(("missing Macondo pre-action rack", row["seed"], row["turn_index"]))
            board = replay.board_from_rows(row["board_before"])
            board_after = replay.board_from_rows(row["board_after"])
            rack = replay.rack_from_tokens(row["acting_rack_before"])
            sizes_before, sizes_after = row["rack_sizes_before"], row["rack_sizes_after"]
            bag_before, bag_after = int(row["bag_count_before"]), int(row["bag_count_after"])
            if (
                len(rack) != int(sizes_before[player])
                or board.tile_count() + sum(sizes_before) + bag_before != 100
                or board_after.tile_count() + sum(sizes_after) + bag_after != 100
            ):
                raise AssertionError(("tile/rack conservation", row["seed"], row["turn_index"]))

            kind = row.get("move_kind")
            if kind == "exchange":
                notation = row.get("move_notation", "")
                exchanged = notation.split(" ", 1)[1] if " " in notation else ""
                rack_tokens = Counter(tile.token().upper() for tile in rack)
                if (
                    not exchanged
                    or Counter(char.upper() for char in exchanged) - rack_tokens
                    or bag_before < 7
                    or bag_before != bag_after
                    or row["board_before"] != row["board_after"]
                    or sizes_before != sizes_after
                    or int(row["move_score"]) != 0
                ):
                    raise AssertionError(("invalid exchange", row["seed"], row["turn_index"]))
                exchanges += 1
                continue
            if kind == "pass":
                if (
                    int(row["move_score"]) != 0
                    or row["board_before"] != row["board_after"]
                    or bag_before != bag_after
                    or sizes_before != sizes_after
                ):
                    raise AssertionError(("invalid pass", row["seed"], row["turn_index"]))
                passes += 1
                continue
            if kind != "play":
                raise AssertionError(("unknown move kind", kind, row["seed"], row["turn_index"]))

            delta = frozenset(
                (r, c, board_after.grid[r][c].letter, board_after.grid[r][c].is_blank)
                for r in range(15)
                for c in range(15)
                if board.grid[r][c] is None and board_after.grid[r][c] is not None
            )
            legal = generate_plays(board, rack, lexicon)
            matches = [move for move in legal if replay.placement_id(move) == delta]
            if len(matches) != 1:
                raise AssertionError(("observed play not uniquely legal", row["seed"], row["turn_index"], len(matches)))
            if any(
                board.grid[r][c] != board_after.grid[r][c]
                for r in range(15)
                for c in range(15)
                if board.grid[r][c] is not None
            ):
                raise AssertionError(("play changed an existing board tile", row["seed"], row["turn_index"]))
            if int(sizes_before[1 - player]) != int(sizes_after[1 - player]):
                raise AssertionError(("opponent rack size changed", row["seed"], row["turn_index"]))
            actual = matches[0]
            if int(row["move_score"]) != actual.score:
                if not (row.get("game_over") and row.get("end_reason") == "playout" and int(row["move_score"]) >= actual.score):
                    raise AssertionError(("score mismatch", row["seed"], row["turn_index"]))
                settlement_rows += 1
            placed_count = len(actual.placements)
            expected_draw = int(sizes_after[player]) - (int(sizes_before[player]) - placed_count)
            if expected_draw < 0 or bag_before - bag_after != expected_draw:
                raise AssertionError(("draw transition", row["seed"], row["turn_index"]))

            scores = np.asarray([move.score for move in legal], dtype=np.float64)
            equities = np.asarray([equity(board, rack, move, lexicon_name=lexicon.name) for move in legal], dtype=np.float64)
            leaves = np.asarray(
                [leave_value(remaining_letters(rack, move.placements), lexicon_name=lexicon.name) for move in legal],
                dtype=np.float64,
            )
            if not np.allclose(equities, scores + leaves, rtol=0.0, atol=1e-9):
                raise AssertionError(("KLv2 leave identity", row["seed"], row["turn_index"]))
            replayed += 1
            if bag_before >= 10:
                chosen_id = replay.placement_id(actual)
                chosen_indices = [index for index, move in enumerate(legal) if replay.placement_id(move) == chosen_id]
                if len(chosen_indices) != 1:
                    raise AssertionError(("chosen action identity", row["seed"], row["turn_index"]))
                eligible_by_game[game_id].append({
                    "seed": int(row["seed"]),
                    "game_index": game_id,
                    "turn_index": int(row["turn_index"]),
                    "scores": scores,
                    "leaves": leaves,
                    "chosen_index": chosen_indices[0],
                    "legal_count": len(legal),
                    "bag_count_before": bag_before,
                })

    if rack_leaks:
        raise AssertionError(("Mitsake rack leak", rack_leaks))
    integrity = {
        "games": len(by_game),
        "turn_rows": len(raw),
        "replayed_macondo_plays": replayed,
        "eligible_bag_ge_10_plays": sum(len(rows) for rows in eligible_by_game.values()),
        "eligible_game_groups": len(eligible_by_game),
        "exchanges": exchanges,
        "passes": passes,
        "playout_settlement_rows": settlement_rows,
        "mitsake_rack_leaks": rack_leaks,
        "active_lexicon": lexicon.name,
        "klv2_active": True,
        "seed_by_game": [expected_seed_by_index[index] for index in expected_game_indices],
    }
    return eligible_by_game, integrity


def score_game(rows: list[dict]) -> dict:
    rows = sorted(rows, key=lambda row: row["turn_index"])
    scored = score_prequential_actions(
        [(row["scores"], row["leaves"], row["chosen_index"]) for row in rows],
        GAMMAS,
        baseline_gamma=BASELINE_GAMMA,
        scale=6.0,
    )
    action_gains = []
    actions = []
    for row, result in zip(rows, scored):
        mixture_logp = result.mixture_log_probability
        baseline_logp = result.baseline_log_probability
        gain = baseline_logp - mixture_logp
        action_gains.append(gain)
        posterior = [math.exp(value) for value in result.posterior_log_weights]
        entropy = -math.fsum(weight * math.log(weight) for weight in posterior if weight > 0.0)
        actions.append({
            "turn_index": row["turn_index"],
            "bag_count_before": row["bag_count_before"],
            "legal_count": row["legal_count"],
            "mixture_logp": mixture_logp,
            "fixed_gamma_1_25_logp": baseline_logp,
            "gain_fixed_minus_mixture": gain,
            "posterior_weights": posterior,
            "posterior_entropy_nats": entropy,
        })
    return {
        "seed": rows[0]["seed"] if rows else None,
        "actions": len(rows),
        "mean_gain": float(np.mean(action_gains)) if action_gains else None,
        "action_rows": actions,
    }


def bootstrap_interval(game_gains: list[float]) -> list[float]:
    values = np.asarray(game_gains, dtype=np.float64)
    rng = np.random.Generator(np.random.PCG64(BOOTSTRAP_SEED))
    indices = rng.integers(0, len(values), size=(BOOTSTRAP_REPLICATES, len(values)))
    boot_means = values[indices].mean(axis=1)
    return [float(np.quantile(boot_means, 0.025)), float(np.quantile(boot_means, 0.975))]


def analyze_stage(stage: str, games: dict[int, list[dict]], integrity: dict, turns_path: Path) -> dict:
    if stage not in SPLITS:
        raise ValueError(f"unknown stage: {stage}")
    start, end = SPLITS[stage]
    first_game_index = 0 if stage == "development" else 40
    expected_indices = range(first_game_index, first_game_index + 40)
    expected_seed_by_index = {i: start + (i - first_game_index) for i in expected_indices}
    game_results = {}
    for game_index in expected_indices:
        seed = expected_seed_by_index[game_index]
        rows = games.get(game_index, [])
        if rows and any(row["seed"] != seed for row in rows):
            raise AssertionError(("split seed assignment", game_index, seed))
        if rows:
            game_results[str(seed)] = score_game(rows)
        else:
            game_results[str(seed)] = {"seed": seed, "actions": 0, "mean_gain": None, "action_rows": []}

    complete = [item for item in game_results.values() if item["actions"] > 0]
    game_gains = [float(item["mean_gain"]) for item in complete]
    action_count = sum(int(item["actions"]) for item in complete)
    if stage == "heldout":
        support_pass = len(complete) >= 30 and action_count >= 250
        if support_pass:
            ci = bootstrap_interval(game_gains)
            mean_gain = float(np.mean(game_gains))
            gate = mean_gain >= 0.01 and ci[0] > 0.0
        else:
            ci = None
            mean_gain = float(np.mean(game_gains)) if game_gains else None
            gate = False
    else:
        support_pass = len(complete) >= 20 and action_count >= 150
        ci = None
        mean_gain = float(np.mean(game_gains)) if game_gains else None
        gate = False
    all_actions = [action for game in complete for action in game["action_rows"]]
    bag_strata = {}
    for label, lower, upper in (("10-19", 10, 20), ("20-29", 20, 30), ("30-39", 30, 40), ("40+", 40, None)):
        selected = [action for action in all_actions
                    if action["bag_count_before"] >= lower
                    and (upper is None or action["bag_count_before"] < upper)]
        bag_strata[label] = {
            "actions": len(selected),
            "mean_gain_nats_per_action": (
                float(np.mean([action["gain_fixed_minus_mixture"] for action in selected]))
                if selected else None
            ),
        }
    first_four = [action for game in complete for action in game["action_rows"][:4]]
    return {
        "experiment_id": "M-667",
        "stage": stage,
        "status": "SCORED_SUPPORT_PASS" if support_pass else "SUPPORT_INSUFFICIENT",
        "outcomes_read": True,
        "seed_range": [start, end - 1],
        "eligible_action_filter": "Macondo legal play and bag_count_before >= 10",
        "model_grid": list(GAMMAS),
        "uniform_prior_reset_per_game": True,
        "baseline_gamma": BASELINE_GAMMA,
        "eligible_games": len(complete),
        "eligible_actions": action_count,
        "eligible_action_bag_count_strata": bag_strata,
        "first_four_eligible_actions": {
            "actions": len(first_four),
            "mean_mixture_log_probability": (
                float(np.mean([action["mixture_logp"] for action in first_four])) if first_four else None
            ),
            "mean_fixed_gamma_log_probability": (
                float(np.mean([action["fixed_gamma_1_25_logp"] for action in first_four]))
                if first_four else None
            ),
        },
        "mean_game_weighted_gain_nats_per_action": mean_gain,
        "game_cluster_bootstrap_95_ci": ci,
        "advancement_gate_passed": bool(gate),
        "integrity": integrity,
        "turns_sha256": sha256(turns_path),
        "games": game_results,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--stage", choices=tuple(SPLITS), required=True)
    parser.add_argument("--turns", type=Path)
    parser.add_argument("--panel", type=Path)
    parser.add_argument("--freeze", type=Path, default=EXP / "M-667_implementation_freeze.json")
    parser.add_argument("--collection-manifest", type=Path, default=EXP / "M-667_collection_manifest.json")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if args.out.exists():
        raise FileExistsError(f"refusing to overwrite {args.out}")
    freeze = json.loads(args.freeze.read_text(encoding="utf-8"))
    if freeze.get("status") != "FROZEN_BEFORE_COLLECTION_AND_SCORING":
        raise RuntimeError("M667 source freeze gate failed")
    for item in freeze.get("frozen_files", []):
        path = Path(item["path"])
        if not path.is_absolute():
            path = ROOT / path
        if not path.is_file() or path.stat().st_size != item["bytes"] or sha256(path) != item["sha256"]:
            raise RuntimeError(f"M667 frozen source/runtime input changed: {item['path']}")
    manifest = json.loads(args.collection_manifest.read_text(encoding="utf-8"))
    if manifest.get("status") != "COMPLETE" or manifest.get("freeze_sha256") != sha256(args.freeze):
        raise RuntimeError("M667 collection manifest gate failed")
    stage_turns = args.turns or TURN_FILES[args.stage]
    stage_panel = args.panel or PANEL_FILES[args.stage]
    turn_artifact_name = f"{args.stage}_turns"
    panel_artifact_name = f"{args.stage}_panel"
    for name, path in ((turn_artifact_name, stage_turns), (panel_artifact_name, stage_panel)):
        artifact = manifest.get(name, {})
        if artifact.get("sha256") != sha256(path) or artifact.get("bytes") != path.stat().st_size:
            raise RuntimeError(f"M667 {name} artifact integrity failed")
    panel = json.loads(stage_panel.read_text(encoding="utf-8"))
    if panel.get("experiment_id") != "M-667" or panel.get("stage") != args.stage or len(panel.get("games", [])) != 40:
        raise AssertionError("M667 stage panel completeness mismatch")
    start, end = SPLITS[args.stage]
    first_index = 0 if args.stage == "development" else 40
    expected = list(range(start, end))
    panel_games = panel["games"]
    if (
        [int(game["seed"]) for game in panel_games] != expected
        or [int(game["game_index"]) for game in panel_games]
        != list(range(first_index, first_index + 40))
        or any(
            int(game.get("turn_count", 0)) < 1
            or int(game["turn_count"]) > 16
            or bool(game["truncated"]) != (game.get("end_reason") == "turn_limit")
            or (game["truncated"] and int(game["turn_count"]) != 16)
            for game in panel_games
        )
    ):
        raise AssertionError("M667 seed/game/truncation coverage mismatch")
    stage_seeds = list(range(start, end))
    stage_indices = list(range(first_index, first_index + 40))
    panel_by_index = {int(game["game_index"]): game for game in panel_games}
    turns = extract_and_replay(stage_turns, stage_seeds, stage_indices, panel_by_index)
    games, integrity = turns
    scored = analyze_stage(args.stage, games, integrity, stage_turns)
    scored["freeze_sha256"] = sha256(args.freeze)
    scored["panel_sha256"] = sha256(stage_panel)
    scored["collection_manifest_sha256"] = sha256(args.collection_manifest)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(scored, indent=2) + "\n", encoding="utf-8")
    summary = {key: value for key, value in scored.items() if key != "games"}
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
