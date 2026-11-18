"""Score M632 phase-conditioned T4 action model on frozen game groups."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))
from scrabble_engine.board import Board
from scrabble_engine.evaluate import equity
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_plays
from scrabble_engine.tiles import Tile

EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
DEV_PANEL = EXP / "bench-external" / "M-632_development_20270803_40games.json"
DEV_TURNS = EXP / "bench-external" / "M-632_development_20270803_40games_turns.jsonl"
DEV_MANIFEST = EXP / "M-632_development_collection_manifest.json"
CONFIRM_PANEL = EXP / "bench-external" / "M-632_confirmation_20270843_20games.json"
CONFIRM_TURNS = EXP / "bench-external" / "M-632_confirmation_20270843_20games_turns.jsonl"
CONFIRM_MANIFEST = EXP / "M-632_confirmation_collection_manifest.json"
DEV_OUTPUT = EXP / "M-632_development_analysis.json"
CONFIRM_OUTPUT = EXP / "M-632_confirmation_analysis.json"
BOOTSTRAP_REPS = 20_000
TEMPERATURES = (2, 3, 4, 6, 8)
PHASE_BOUNDARY = 10


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def board_from_rows(rows: list[str]) -> Board:
    if len(rows) != 15 or any(len(row) != 15 for row in rows):
        raise AssertionError("telemetry board must be a 15x15 grid")
    board = Board()
    for r, line in enumerate(rows):
        for c, char in enumerate(line):
            if char != ".":
                board.place(r, c, Tile(char.upper(), char.islower()))
    return board


def rack_from_tokens(value: str) -> tuple[Tile, ...]:
    return tuple(Tile("?" if char == "?" else char.upper(), char == "?") for char in value)


def placement_id(move) -> frozenset[tuple[int, int, str, bool]]:
    return frozenset((p.row, p.col, p.letter, p.is_blank) for p in move.placements)


def phase(bag_count: int) -> str:
    return "high_bag" if bag_count >= PHASE_BOUNDARY else "low_bag"


def log_probability(utilities: np.ndarray, chosen: int, temperature: float) -> float:
    scaled = utilities / temperature
    maximum = float(np.max(scaled))
    return float(scaled[chosen] - maximum - math.log(float(np.exp(scaled - maximum).sum())))


def extract_legal_action_rows(turns_path: Path, expected_seeds: list[int], expected_games: int) -> tuple[list[dict], dict]:
    raw_rows = [json.loads(line) for line in turns_path.read_text(encoding="utf-8").splitlines() if line.strip()]
    by_game: dict[int, list[dict]] = defaultdict(list)
    for row in raw_rows:
        by_game[int(row["game_index"])].append(row)
    if sorted(by_game) != list(range(expected_games)):
        raise AssertionError(("turn game coverage", sorted(by_game)))
    seed_by_game: dict[int, int] = {}
    for game_id, rows in by_game.items():
        rows.sort(key=lambda row: int(row["turn_index"]))
        if [int(row["turn_index"]) for row in rows] != list(range(len(rows))):
            raise AssertionError(("turn index gap", game_id))
        if not rows[-1].get("game_over"):
            raise AssertionError(("nonterminal game", game_id))
        seeds = {int(row["seed"]) for row in rows}
        if len(seeds) != 1:
            raise AssertionError(("mixed seeds in game", game_id, seeds))
        seed_by_game[game_id] = seeds.pop()
    if [seed_by_game[i] for i in range(expected_games)] != expected_seeds:
        raise AssertionError(("seed coverage", seed_by_game))

    lex = get_cached_lexicon(str(default_lexicon_path()))
    scored: list[dict] = []
    excluded = Counter()
    replayed = 0
    settlement_rows = 0
    rack_leaks = 0
    for game_id, game_rows in by_game.items():
        for row in game_rows:
            is_macondo = row.get("agent_id") == "macondo-simming"
            if not is_macondo:
                rack_leaks += int("acting_rack_before" in row)
                continue
            if "acting_rack_before" not in row:
                raise AssertionError(("missing Macondo acting rack", row["seed"], row["turn_index"]))
            player = int(row["player"])
            board = board_from_rows(row["board_before"])
            after = board_from_rows(row["board_after"])
            rack = rack_from_tokens(row["acting_rack_before"])
            before_sizes, after_sizes = row["rack_sizes_before"], row["rack_sizes_after"]
            bag_before, bag_after = int(row["bag_count_before"]), int(row["bag_count_after"])
            if (len(rack) != int(before_sizes[player])
                    or board.tile_count() + sum(before_sizes) + bag_before != 100
                    or after.tile_count() + sum(after_sizes) + bag_after != 100):
                raise AssertionError(("rack/tile conservation", row["seed"], row["turn_index"]))
            kind = row.get("move_kind")
            if kind == "exchange":
                notation = row.get("move_notation", "")
                exchanged = notation.split(" ", 1)[1] if " " in notation else ""
                if (not exchanged or Counter(ch.upper() for ch in exchanged) - Counter(t.token().upper() for t in rack)
                        or bag_before < 7 or bag_before != bag_after
                        or board.tile_count() != after.tile_count() or int(row["move_score"]) != 0):
                    raise AssertionError(("invalid exchange", row["seed"], row["turn_index"]))
                excluded["exchange"] += 1
                continue
            if kind != "play":
                excluded[str(kind or "unknown")] += 1
                continue
            delta = frozenset(
                (r, c, after.grid[r][c].letter, after.grid[r][c].is_blank)
                for r in range(15) for c in range(15)
                if board.grid[r][c] is None and after.grid[r][c] is not None
            )
            legal = generate_plays(board, rack, lex)
            matches = [move for move in legal if placement_id(move) == delta]
            if len(matches) != 1:
                raise AssertionError(("played move not uniquely legal", row["seed"], row["turn_index"], len(matches)))
            actual = matches[0]
            if int(row["move_score"]) != actual.score:
                if not (row.get("game_over") and row.get("end_reason") == "playout"
                        and int(row["move_score"]) >= actual.score):
                    raise AssertionError(("unexplained action score", row["seed"], row["turn_index"]))
                settlement_rows += 1
            played_count = len(actual.placements)
            expected_draw = int(after_sizes[player]) - (int(before_sizes[player]) - played_count)
            if expected_draw < 0 or bag_before - bag_after != expected_draw:
                raise AssertionError(("draw transition mismatch", row["seed"], row["turn_index"]))
            chosen_key = placement_id(actual)
            chosen = next(i for i, move in enumerate(legal) if placement_id(move) == chosen_key)
            scores = np.asarray([move.score for move in legal], dtype=float)
            equities = np.asarray([equity(board, rack, move, lexicon_name=lex.name) for move in legal], dtype=float)
            scored.append({"game_index": game_id, "seed": seed_by_game[game_id],
                           "turn_index": int(row["turn_index"]), "phase": phase(bag_before),
                           "scores": scores, "equities": equities, "chosen": chosen,
                           "legal_count": len(legal)})
            replayed += 1
    if rack_leaks:
        raise AssertionError(f"search-seat rack leak count={rack_leaks}")
    return scored, {"games": expected_games, "turn_rows": len(raw_rows), "legal_plays_replayed": replayed,
                    "excluded_actions": dict(excluded), "terminal_playout_settlements": settlement_rows,
                    "rack_leaks": rack_leaks, "seed_by_game": seed_by_game}


def candidate_logp(rows: list[dict], t_high: int, t_low: int) -> dict[int, list[float]]:
    values: dict[int, list[float]] = defaultdict(list)
    for row in rows:
        temperature = t_high if row["phase"] == "high_bag" else t_low
        values[row["game_index"]].append(log_probability(row["equities"], row["chosen"], temperature))
    return values


def baseline_logp(rows: list[dict]) -> dict[int, list[float]]:
    values: dict[int, list[float]] = defaultdict(list)
    for row in rows:
        values[row["game_index"]].append(log_probability(row["equities"], row["chosen"], 4.0))
    return values


def equal_game_score(per_game: dict[int, list[float]]) -> float:
    return float(np.mean([np.mean(values) for values in per_game.values() if values]))


def fit_map(rows: list[dict], training_game_ids: set[int]) -> tuple[int, int, dict]:
    train = [row for row in rows if row["game_index"] in training_game_ids]
    coverage: dict[str, dict] = {}
    eligible: dict[str, bool] = {}
    for label in ("high_bag", "low_bag"):
        selected = [row for row in train if row["phase"] == label]
        games = {row["game_index"] for row in selected}
        coverage[label] = {"plays": len(selected), "games": len(games)}
        eligible[label] = len(selected) >= 30 and len(games) >= 10
    best: tuple[float, float, int, int] | None = None
    all_candidates = []
    high_grid = TEMPERATURES if eligible["high_bag"] else (4,)
    low_grid = TEMPERATURES if eligible["low_bag"] else (4,)
    for t_high in high_grid:
        for t_low in low_grid:
            likelihood = candidate_logp(train, t_high, t_low)
            score = equal_game_score(likelihood)
            deviation = abs(math.log(t_high / 4.0)) + abs(math.log(t_low / 4.0))
            candidate = (score, -deviation, -t_high, -t_low)
            all_candidates.append({"temperatures": [t_high, t_low], "training_equal_game_loglik": score})
            if best is None or candidate > best:
                best = candidate
    assert best is not None
    selected = (-best[2], -best[3])
    distinct = any(eligible[k] and selected[i] != 4 for i, k in enumerate(("high_bag", "low_bag")))
    return selected[0], selected[1], {"phase_training_coverage": coverage,
                                     "phase_fit_eligible": eligible,
                                     "candidate_training_scores": all_candidates,
                                     "selected_map_differs_from_t4": distinct}


def bootstrap_ci(deltas: np.ndarray, seed: int) -> list[float]:
    rng = np.random.default_rng(seed)
    boot = np.empty(BOOTSTRAP_REPS, dtype=float)
    for i in range(BOOTSTRAP_REPS):
        boot[i] = rng.choice(deltas, size=len(deltas), replace=True).mean()
    return [float(x) for x in np.quantile(boot, [0.025, 0.975])]


def phase_stats(rows: list[dict]) -> dict[str, dict]:
    output = {}
    for label in ("high_bag", "low_bag"):
        selected = [row for row in rows if row["phase"] == label]
        output[label] = {"plays": len(selected), "games": len({row["game_index"] for row in selected})}
    return output


def heldout_summary(rows: list[dict], t_high: int, t_low: int) -> dict:
    base = baseline_logp(rows)
    treatment = candidate_logp(rows, t_high, t_low)
    game_ids = sorted(set(base) & set(treatment))
    deltas = np.asarray([np.mean(treatment[g]) - np.mean(base[g]) for g in game_ids], dtype=float)
    ci = bootstrap_ci(deltas, 632)
    phase_support = phase_stats(rows)
    support = (len(game_ids) >= 15 and sum(v["plays"] for v in phase_support.values()) >= 200
               and all(phase_support[p]["plays"] >= 50 for p in ("high_bag", "low_bag")))
    distinct = (t_high != 4 and phase_support["high_bag"]["plays"] > 0) or (
        t_low != 4 and phase_support["low_bag"]["plays"] > 0)
    mean = float(deltas.mean()) if len(deltas) else float("nan")
    upper = ci[1] if len(ci) == 2 else float("nan")
    lower = ci[0] if len(ci) == 2 else float("nan")
    return {"validation_games": len(game_ids), "phase_support": phase_support,
            "support_gate_pass": support, "selected_map_differs_from_t4": distinct,
            "per_game_loglikelihood_gain_nats_per_play": deltas.tolist(),
            "mean_equal_game_loglikelihood_gain_nats_per_play": mean,
            "game_cluster_bootstrap_ci95": ci,
            "mean_gate_pass": bool(support and distinct and mean >= 0.02),
            "lower_bound_gate_pass": bool(support and distinct and lower > 0.0),
            "confirmation_lower_bound_gate_pass": bool(support and distinct and lower > 0.05),
            "falsification_upper_bound_nonpositive": bool(support and upper <= 0.0)}


def verify_manifest(panel_path: Path, turns_path: Path, manifest_path: Path, panel: dict) -> None:
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if manifest.get("status") != "COMPLETE":
        raise AssertionError("collection manifest is not complete")
    for key, path in (("panel", panel_path), ("turns", turns_path)):
        frozen = manifest.get(key, {})
        if frozen.get("sha256") != digest(path) or frozen.get("bytes") != path.stat().st_size:
            raise AssertionError(("manifest artifact hash/size mismatch", key))
    scheduled = panel.get("scheduled_games", panel.get("games_scheduled"))
    if (scheduled != manifest.get("games")
            or panel.get("truncated_games", 0) != 0
            or not panel.get("turn_telemetry_includes_macondo_rack")
            or panel.get("turn_telemetry_includes_search_rack")):
        raise AssertionError("panel count, truncation, or rack telemetry mismatch")
    if panel.get("opponent_version") != "v0.13.9+NWL23.kwg+cgp-bot" or panel.get("opponent_bot") != "macondo-simming":
        raise AssertionError("opponent mismatch")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=("development", "confirmation"))
    args = parser.parse_args()
    started = time.perf_counter()
    if args.stage == "development":
        panel_path, turns_path, manifest_path = DEV_PANEL, DEV_TURNS, DEV_MANIFEST
        seeds = list(range(20270803, 20270843))
        expected_games = 40
        output_path = DEV_OUTPUT
        train_ids = set(range(20))
        test_ids = set(range(20, 40))
    else:
        panel_path, turns_path, manifest_path = CONFIRM_PANEL, CONFIRM_TURNS, CONFIRM_MANIFEST
        seeds = list(range(20270843, 20270863))
        expected_games = 20
        output_path = CONFIRM_OUTPUT
        train_ids = set()
        test_ids = set(range(20))
        if not DEV_OUTPUT.is_file():
            raise SystemExit("M632 development analysis is required before confirmation scoring")
        dev_result = json.loads(DEV_OUTPUT.read_text(encoding="utf-8"))
        if dev_result.get("status") != "PASS_VALIDATION_ADVANCE":
            raise SystemExit("M632 development validation gate did not pass")
    if output_path.exists():
        raise SystemExit(f"refusing to overwrite {output_path.name}")
    panel = json.loads(panel_path.read_text(encoding="utf-8"))
    verify_manifest(panel_path, turns_path, manifest_path, panel)
    game_details = panel.get("games_detail", [])
    if len(game_details) != expected_games or [int(g["seed"]) for g in game_details] != seeds:
        raise AssertionError("panel game seed coverage mismatch")
    if any(game.get("truncated") or not game.get("end_reason") for game in game_details):
        raise AssertionError("panel contains a truncated/nonterminal game")
    rows, integrity = extract_legal_action_rows(turns_path, seeds, expected_games)
    if args.stage == "development":
        train_rows = [row for row in rows if row["game_index"] in train_ids]
        t_high, t_low, fitting = fit_map(rows, train_ids)
        validation_rows = [row for row in rows if row["game_index"] in test_ids]
        summary = heldout_summary(validation_rows, t_high, t_low)
        if (summary["support_gate_pass"] and summary["selected_map_differs_from_t4"]
                and summary["mean_gate_pass"] and summary["lower_bound_gate_pass"]):
            status = "PASS_VALIDATION_ADVANCE"
        elif summary["falsification_upper_bound_nonpositive"]:
            status = "EVIDENCE_AGAINST_PHASE_MODEL"
        else:
            status = "INCONCLUSIVE_OR_INFEASIBLE"
        output = {"experiment_id": "M-632", "stage": "development", "status": status,
                  "interpretation": "held-out action prediction only; no strength inference",
                  "seed_range": seeds, "training_seed_range": [20270803, 20270822],
                  "validation_seed_range": [20270823, 20270842],
                  "training_eligible_plays": len(train_rows), "selected_temperatures": {
                      "bag_count_before_ge_10": t_high, "bag_count_before_lt_10": t_low},
                  "fitting": fitting, "validation": summary, "integrity": integrity,
                  "panel_sha256": digest(panel_path), "turns_sha256": digest(turns_path),
                  "collection_manifest_sha256": digest(manifest_path),
                  "elapsed_seconds": time.perf_counter() - started}
    else:
        phase_map = dev_result["selected_temperatures"]
        t_high, t_low = int(phase_map["bag_count_before_ge_10"]), int(phase_map["bag_count_before_lt_10"])
        confirmation_rows = [row for row in rows if row["game_index"] in test_ids]
        summary = heldout_summary(confirmation_rows, t_high, t_low)
        if (summary["support_gate_pass"] and summary["selected_map_differs_from_t4"]
                and summary["mean_gate_pass"] and summary["confirmation_lower_bound_gate_pass"]):
            status = "CONFIRMED_PREDICTIVE_GAIN"
        elif summary["falsification_upper_bound_nonpositive"]:
            status = "EVIDENCE_AGAINST_PHASE_MODEL"
        else:
            status = "INCONCLUSIVE_OR_INFEASIBLE"
        output = {"experiment_id": "M-632", "stage": "confirmation", "status": status,
                  "interpretation": "independent held-out action prediction only; no strength inference",
                  "seed_range": seeds, "frozen_temperatures": phase_map,
                  "development_analysis_sha256": digest(DEV_OUTPUT),
                  "confirmation": summary, "integrity": integrity,
                  "panel_sha256": digest(panel_path), "turns_sha256": digest(turns_path),
                  "collection_manifest_sha256": digest(manifest_path),
                  "elapsed_seconds": time.perf_counter() - started}
    output_path.write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"experiment_id": "M-632", "stage": args.stage, "status": output["status"],
                      "selected_temperatures": output.get("selected_temperatures", output.get("frozen_temperatures")),
                      "primary": output.get("validation", output.get("confirmation"))}, indent=2))


if __name__ == "__main__":
    main()
