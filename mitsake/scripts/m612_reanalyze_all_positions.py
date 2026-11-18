"""M612 corrected complete-cohort analysis; includes every uniquely replayed position."""
from __future__ import annotations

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
from scrabble_engine.agents import _rank_search_candidates
from scrabble_engine.board import Board
from scrabble_engine.evaluate import equity
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_plays, tie_key
from scrabble_engine.tiles import Tile

EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
TURNS = EXP / "bench-external" / "M-565_macondo_simming_20269798_20games_turns.jsonl"
FREEZE = EXP / "M-612_inputs_freeze.json"
OUTPUT = EXP / "M-612_corrected_results.json"
REPEATS = 20_000
BOOT_SEED = 612


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def board_from_rows(rows: list[str]) -> Board:
    if len(rows) != 15 or any(len(row) != 15 for row in rows):
        raise AssertionError("invalid board telemetry")
    board = Board()
    for r, line in enumerate(rows):
        for c, char in enumerate(line):
            if char != ".":
                board.place(r, c, Tile(char.upper(), char.islower()))
    return board


def rack_from_tokens(value: str) -> tuple[Tile, ...]:
    return tuple(Tile("?" if char == "?" else char.upper(), char == "?") for char in value)


def identity(move) -> tuple:
    return move.placement_key()


def descriptor_cell_select(plays, equities: list[float], *, slot_count: int = 12):
    n = len(plays)
    score_order = sorted(range(n), key=lambda i: (plays[i].score, tie_key(plays[i])))
    leave_order = sorted(range(n), key=lambda i: (equities[i] - plays[i].score, tie_key(plays[i])))
    score_rank = [0] * n
    leave_rank = [0] * n
    for rank, index in enumerate(score_order):
        score_rank[index] = rank
    for rank, index in enumerate(leave_order):
        leave_rank[index] = rank
    cells: dict[tuple[int, int], int] = {}
    for index, move in enumerate(plays):
        score_bin = min(3, (4 * score_rank[index]) // n)
        leave_bin = min(2, (3 * leave_rank[index]) // n)
        cell = score_bin, leave_bin
        current = cells.get(cell)
        if current is None or (equities[index], move.score, tie_key(move)) > (
            equities[current], plays[current].score, tie_key(plays[current])
        ):
            cells[cell] = index
    chosen = list(cells.values())
    chosen_set = set(chosen)
    fallback_order = sorted(range(n), key=lambda i: (equities[i], plays[i].score, tie_key(plays[i])), reverse=True)
    for index in fallback_order:
        if len(chosen) >= min(slot_count, n):
            break
        if index not in chosen_set:
            chosen.append(index)
            chosen_set.add(index)
    chosen.sort(key=lambda i: (equities[i], plays[i].score, tie_key(plays[i])), reverse=True)
    return chosen, len(cells)


def candidate_mass(indices: list[int], values: np.ndarray) -> float:
    scaled = values / 4.0
    weights = np.exp(scaled - float(np.max(scaled)))
    return float(weights[indices].sum() / weights.sum())


def percentile(sorted_values: list[float], p: float) -> float:
    at = (len(sorted_values) - 1) * p
    low, high = math.floor(at), math.ceil(at)
    if low == high:
        return sorted_values[low]
    return sorted_values[low] * (high - at) + sorted_values[high] * (at - low)


def main() -> int:
    correction_freeze = json.loads((EXP / "M-612_correction_freeze.json").read_text(encoding="utf-8"))
    for relative, expected in correction_freeze["sha256"].items():
        if digest(ROOT / relative) != expected:
            raise RuntimeError(f"M612 correction freeze mismatch: {relative}")
    if OUTPUT.exists():
        raise FileExistsError(f"refusing to overwrite {OUTPUT}")
    freeze = json.loads(FREEZE.read_text(encoding="utf-8"))
    for relative, expected in freeze["sha256"].items():
        if digest(ROOT / relative) != expected:
            raise RuntimeError(f"M612 frozen input changed: {relative}")
    started = time.perf_counter()
    turns = [json.loads(line) for line in TURNS.read_text(encoding="utf-8").splitlines() if line.strip()]
    by_game: dict[int, list[dict]] = defaultdict(list)
    for row in turns:
        by_game[int(row["game_index"])].append(row)
    if sorted(by_game) != list(range(20)) or any(not rows[-1]["game_over"] for rows in by_game.values()):
        raise RuntimeError("M612 requires all 20 frozen terminal M565 games")
    lex = get_cached_lexicon(str(default_lexicon_path()))
    game_rows: dict[int, list[dict]] = defaultdict(list)
    position_rows = []
    replayed, exchanges = 0, 0
    for game_index, rows in sorted(by_game.items()):
        for row in rows:
            if row["agent_id"] != "macondo-simming":
                if "acting_rack_before" in row:
                    raise AssertionError("opponent rack leaked into a non-Macondo row")
                continue
            if "acting_rack_before" not in row:
                raise AssertionError("missing Macondo acting rack")
            if row["move_kind"] == "exchange":
                exchanges += 1
                continue
            if row["move_kind"] != "play":
                continue
            board = board_from_rows(row["board_before"])
            after = board_from_rows(row["board_after"])
            rack = rack_from_tokens(row["acting_rack_before"])
            legal = generate_plays(board, rack, lex)
            delta = {(r, c, after.grid[r][c].letter, after.grid[r][c].is_blank)
                     for r in range(15) for c in range(15)
                     if board.grid[r][c] is None and after.grid[r][c] is not None}
            actual_matches = [i for i, move in enumerate(legal)
                              if {(p.row, p.col, p.letter, p.is_blank) for p in move.placements} == delta]
            if len(actual_matches) != 1:
                raise AssertionError(("actual move did not replay uniquely", row["seed"], row["turn_index"], len(actual_matches)))
            actual = actual_matches[0]
            if int(row["move_score"]) != legal[actual].score:
                if not row["game_over"] or row["end_reason"] != "playout" or int(row["move_score"]) < legal[actual].score:
                    raise AssertionError("unexplained Macondo move-score difference")
            replayed += 1
            equities = [equity(board, rack, move, lexicon_name=lex.name) for move in legal]
            view = type("CandidateView", (), {"board": board, "rack": rack, "lexicon": lex})()
            score = np.asarray([move.score for move in legal], dtype=float)
            eq = np.asarray(equities, dtype=float)
            qd_started = time.perf_counter()
            qd_indices, occupied = descriptor_cell_select(legal, equities)
            qd_elapsed = time.perf_counter() - qd_started
            e4s8_started = time.perf_counter()
            e4s8_moves = _rank_search_candidates(legal, view, candidates=12, candidate_pool="equity4_score8")
            e4s8_elapsed = time.perf_counter() - e4s8_started
            old_started = time.perf_counter()
            old_pool = _rank_search_candidates(legal, view, candidates=12, candidate_pool="strategic_action_abstraction")
            old12 = old_pool[:12]
            old_elapsed = time.perf_counter() - old_started
            qd_selected_ids = {identity(legal[i]) for i in qd_indices}
            if len(qd_indices) > 12 or len(qd_selected_ids) != len(qd_indices):
                raise AssertionError("descriptor-cell selector violated candidate cap or uniqueness")
            e4s8_idx = [i for i, move in enumerate(legal) if identity(move) in {identity(m) for m in e4s8_moves}]
            old_idx = [i for i, move in enumerate(legal) if identity(move) in {identity(m) for m in old12}]
            qd_ids = {identity(legal[i]) for i in qd_indices}
            e4_ids = {identity(move) for move in e4s8_moves}
            old_ids = {identity(move) for move in old12}
            best_eq = float(np.max(eq))
            qd_regret = best_eq - max(eq[qd_indices])
            e4_regret = best_eq - max(eq[e4s8_idx])
            old_regret = best_eq - max(eq[old_idx])
            item = {
                "game_index": game_index, "seed": row["seed"], "turn_index": row["turn_index"],
                "actual_covered_qd": identity(legal[actual]) in qd_ids,
                "actual_covered_e4s8": identity(legal[actual]) in e4_ids,
                "actual_covered_old_maximin_top12": identity(legal[actual]) in old_ids,
                "qd_size": len(qd_indices), "qd_occupied_cells": occupied,
                "qd_unique_size": len(qd_selected_ids),
                "e4s8_size": len(e4s8_moves), "old_maximin_size": len(old12),
                "qd_equity_regret": float(qd_regret), "e4s8_equity_regret": float(e4_regret),
                "old_maximin_equity_regret": float(old_regret),
                "qd_softmax_mass": candidate_mass(qd_indices, eq),
                "e4s8_softmax_mass": candidate_mass(e4s8_idx, eq),
                "old_maximin_softmax_mass": candidate_mass(old_idx, eq),
                "qd_runtime_ms": qd_elapsed * 1000,
                "e4s8_runtime_ms": e4s8_elapsed * 1000,
                "old_maximin_runtime_ms": old_elapsed * 1000,
            }
            position_rows.append(item)
            game_rows[game_index].append(item)
    if len(position_rows) < 200 or len(game_rows) < 15:
        raise RuntimeError(f"M612 feasibility gate failed: plays={len(position_rows)} games={len(game_rows)}")
    game_deltas = [float(np.mean([r["actual_covered_qd"] - r["actual_covered_e4s8"] for r in rows]))
                   for _, rows in sorted(game_rows.items())]
    rng = np.random.default_rng(BOOT_SEED)
    values = np.asarray(game_deltas, dtype=float)
    boot = np.asarray([rng.choice(values, size=len(values), replace=True).mean() for _ in range(REPEATS)])
    ci = [float(x) for x in np.quantile(boot, [.025, .975])]
    qd_regrets = sorted(r["qd_equity_regret"] for r in position_rows)
    mean_gain = float(np.mean(game_deltas))
    primary_pass = mean_gain >= .02 and ci[0] > 0
    legality_pass = all(r["qd_size"] <= 12 and r["qd_unique_size"] == r["qd_size"] for r in position_rows)
    quality_pass = float(np.mean(qd_regrets)) <= 2.0 and percentile(qd_regrets, .95) <= 8.0
    mean_qd_ms = float(np.mean([r["qd_runtime_ms"] for r in position_rows]))
    mean_e4s8_ms = float(np.mean([r["e4s8_runtime_ms"] for r in position_rows]))
    runtime_pass = mean_qd_ms <= 2.0 * mean_e4s8_ms
    output = {
        "experiment_id": "M-612", "classification": "opened_development_mechanism_diagnostic_no_strength_inference",
        "primary_family": "root candidate generation and action support",
        "secondary_families": [], "family_streak_after": 1,
        "games": len(game_rows), "plays": len(position_rows), "replayed_macondo_plays": replayed,
        "exchanges_excluded": exchanges, "primary": {
            "mean_game_coverage_delta_qd_minus_e4s8": mean_gain,
            "game_cluster_bootstrap_ci95": ci,
            "registered_coverage_gate_pass": primary_pass,
        },
        "quality": {"mean_qd_equity_regret": float(np.mean(qd_regrets)),
                    "p95_qd_equity_regret": percentile(qd_regrets, .95),
                    "registered_regret_gates_pass": quality_pass,
                    "mean_e4s8_equity_regret": float(np.mean([r["e4s8_equity_regret"] for r in position_rows])),
                    "mean_old_maximin_top12_regret": float(np.mean([r["old_maximin_equity_regret"] for r in position_rows]))},
        "descriptives": {
            "qd_actual_action_coverage": float(np.mean([r["actual_covered_qd"] for r in position_rows])),
            "e4s8_actual_action_coverage": float(np.mean([r["actual_covered_e4s8"] for r in position_rows])),
            "old_maximin_top12_action_coverage": float(np.mean([r["actual_covered_old_maximin_top12"] for r in position_rows])),
            "mean_qd_occupied_cells": float(np.mean([r["qd_occupied_cells"] for r in position_rows])),
            "mean_qd_softmax_mass": float(np.mean([r["qd_softmax_mass"] for r in position_rows])),
            "mean_e4s8_softmax_mass": float(np.mean([r["e4s8_softmax_mass"] for r in position_rows])),
            "mean_qd_selector_ms": float(np.mean([r["qd_runtime_ms"] for r in position_rows])),
            "mean_e4s8_selector_ms": float(np.mean([r["e4s8_runtime_ms"] for r in position_rows])),
            "mean_old_maximin_selector_ms": float(np.mean([r["old_maximin_runtime_ms"] for r in position_rows])),
        },
        "correctness": {"legal_support": True, "deduplicated": True, "candidate_cap": 12,
                        "bootstrap_replicates": REPEATS, "bootstrap_seed": BOOT_SEED},
        "runtime_gate": {"mean_qd_selector_ms": mean_qd_ms, "mean_e4s8_selector_ms": mean_e4s8_ms,
                         "required_qd_over_e4s8_ratio_le": 2.0, "pass": runtime_pass},
        "mechanism_gate_pass": primary_pass and quality_pass and legality_pass and runtime_pass,
        "strength_inference": False, "default_or_champion_change": False,
        "freeze_sha256": digest(FREEZE), "position_rows": position_rows,
        "elapsed_seconds": time.perf_counter() - started,
    }
    OUTPUT.write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"games": len(game_rows), "plays": len(position_rows), "coverage_gain": mean_gain,
                      "coverage_ci95": ci, "mean_regret": output["quality"]["mean_qd_equity_regret"],
                      "p95_regret": output["quality"]["p95_qd_equity_regret"],
                      "mechanism_gate_pass": output["mechanism_gate_pass"], "output": str(OUTPUT)}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
