"""Frozen M1094 loss/control public-view continuation diagnostic (M1095)."""
from __future__ import annotations

import hashlib
import json
import random
import statistics
import sys
import time
import os
from pathlib import Path

import numpy as np
import scrabble_native

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
SAMPLE = EXP / "M1095_frozen_sample.json"
OUTPUT = EXP / "M1095_paired_continuation_results.json"
PROGRESS = EXP / "M1095_paired_continuation_progress.jsonl"
SELECTION_WORLDS = 128
HELDOUT_WORLDS = 256
WORLD_SEED_BASE = 109501

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scrabble_engine.agents import _rank_search_candidates
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.m692_public_data import deserialize_view
from scrabble_engine.moves import Move, generate_plays, notation
from scrabble_engine.native_bridge import _ensure_trie, _rack_counts, pack_board_cells
from scrabble_engine.search_sampling import sample_opponent_rack
from scrabble_engine.tiles import LETTERS


def move_key(move: Move) -> tuple:
    return move.placement_key()


def trace_move_key(action: dict) -> tuple:
    if action.get("kind") != "play":
        raise ValueError("frozen M1095 decision must be a recorded play")
    return tuple(sorted((int(p["row"]), int(p["col"]), str(p["letter"]), bool(p["is_blank"]))
                        for p in action["placements"]))


def as_public_view(raw: dict, lexicon):
    data = {
        "board": [[None if cell == "." else cell for cell in row] for row in raw["board"]],
        "rack": list(raw["rack"]),
        "unseen": raw["unseen"],
        "opponent_rack_size": int(raw["opponent_rack_size"]),
        "bag_count": int(raw["bag_count"]),
        # M1094 stores actor-relative scores as [actor, opponent].
        "scores": [int(raw["scores"][0]), int(raw["scores"][1])],
        "player": 0,
        "endgame_mode": "wespa_double",
        "consecutive_zeros": int(raw["consecutive_zeros"]),
    }
    return deserialize_view(data, lexicon)


def points(margin: float) -> float:
    return 1.0 if margin > 0.0 else 0.5 if margin == 0.0 else 0.0


def percentile(values: list[float]) -> list[float]:
    return [float(x) for x in np.quantile(np.asarray(values, dtype=np.float64), [0.025, 0.975])]


def run_position(row: dict, index: int, lexicon) -> dict:
    trace_path = EXP / row["trace"]
    actual_hash = hashlib.sha256(trace_path.read_bytes()).hexdigest()
    if actual_hash != row["trace_sha256"]:
        raise RuntimeError(f"frozen trace hash changed: {row['trace']}")
    view = as_public_view(row["view"], lexicon)
    legal = generate_plays(view.board, view.rack, view.lexicon)
    legal_by_key = {move_key(move): move for move in legal}
    chosen_key = trace_move_key(row["chosen_action"])
    if chosen_key not in legal_by_key:
        raise RuntimeError(f"recorded M1094 action is not legal at seed {row['seed']}")
    chosen = legal_by_key[chosen_key]

    # The champion's public root pool is six static-equity plays. Add a compact
    # score-ranked tail to test omission separately from ranking.
    current_pool = _rank_search_candidates(legal, view, candidates=6, candidate_pool="equity")
    full_equity_rank = {
        move_key(move): rank for rank, move in enumerate(
            _rank_search_candidates(legal, view, candidates=len(legal), candidate_pool="equity"), 1
        )
    }
    score_pool = sorted(legal, key=lambda m: (m.score, m.placement_key()), reverse=True)[:4]
    candidate_list = list(current_pool)
    seen = {move_key(m) for m in candidate_list}
    if chosen_key not in seen:
        candidate_list.append(chosen)
        seen.add(chosen_key)
    score_additions = []
    for move in score_pool:
        if move_key(move) not in seen:
            score_additions.append(move)
            seen.add(move_key(move))
    for move in score_additions:
        if len(candidate_list) >= 8:
            break
        candidate_list.append(move)
    if len(candidate_list) > 8:
        raise RuntimeError("M1095 root set exceeded frozen cap")
    chosen_index = next(i for i, move in enumerate(candidate_list) if move_key(move) == chosen_key)

    seed = WORLD_SEED_BASE + index * 10_000
    sampler = random.Random(seed)
    worlds = []
    for wi in range(SELECTION_WORLDS + HELDOUT_WORLDS):
        rack = sample_opponent_rack(view.unseen, view.opponent_rack_size, sampler)
        worlds.append({"rack": rack, "evaluator_seed": seed + 1_000_000 + wi})
    started = time.perf_counter()
    _ensure_trie(view.lexicon)
    sampled_worlds = [[tile.token() for tile in world["rack"]] for world in worlds]
    root_keys = [[(p.row, p.col, LETTERS.index(p.letter), bool(p.is_blank))
                  for p in move.placements] for move in candidate_list]
    rng_states = [random.Random(int(world["evaluator_seed"])).getstate() for world in worlds]
    unseen = sorted((str(token), int(count)) for token, count in view.unseen.items() if count)
    started = time.perf_counter()
    matrix = scrabble_native.diagnostic_legacy_depth2_trial_values(
        pack_board_cells(view.board), _rack_counts(view.rack), unseen,
        sampled_worlds, root_keys, rng_states, True,
    )
    elapsed_ms = (time.perf_counter() - started) * 1000.0
    initial_margin = float(view.scores[0] - view.scores[1])
    margins = [[initial_margin + float(value) for value in values] for values in matrix]
    wdl_points = [[points(value) for value in values] for values in margins]
    split = SELECTION_WORLDS
    selection_points = [statistics.fmean(x[:split]) for x in wdl_points]
    selection_spreads = [statistics.fmean(x[:split]) for x in margins]
    wdl_choice = max(range(len(candidate_list)), key=lambda i: (selection_points[i], selection_spreads[i], -i))
    spread_choice = max(range(len(candidate_list)), key=lambda i: (selection_spreads[i], selection_points[i], -i))

    heldout_margins = [[x for x in values[split:]] for values in margins]
    heldout_points = [[x for x in values[split:]] for values in wdl_points]
    wdl_delta = [heldout_points[wdl_choice][j] - heldout_points[chosen_index][j]
                 for j in range(HELDOUT_WORLDS)]
    spread_delta = [heldout_margins[wdl_choice][j] - heldout_margins[chosen_index][j]
                    for j in range(HELDOUT_WORLDS)]
    spread_choice_wdl_delta = [heldout_points[spread_choice][j] - heldout_points[chosen_index][j]
                               for j in range(HELDOUT_WORLDS)]
    candidate_records = []
    for i, move in enumerate(candidate_list):
        value = margins[i][split:]
        mp = heldout_points[i][split:]
        candidate_records.append({
            "notation": notation(view.board, move),
            "score": int(move.score),
            "chosen_in_m1094": i == chosen_index,
            "in_champion_equity6": move_key(move) in {move_key(x) for x in current_pool},
            "equity_rank": full_equity_rank.get(move_key(move)),
            "selection_match_point_rate": selection_points[i],
            "heldout_match_point_rate": statistics.fmean(mp),
            "heldout_win_rate": sum(x == 1.0 for x in mp) / HELDOUT_WORLDS,
            "heldout_draw_rate": sum(x == 0.5 for x in mp) / HELDOUT_WORLDS,
            "heldout_loss_rate": sum(x == 0.0 for x in mp) / HELDOUT_WORLDS,
            "heldout_mean_margin": statistics.fmean(value),
        })
    return {
        "seed": row["seed"], "game_index": row["game_index"], "seat": row["seat"],
        "stratum": row["stratum"], "terminal_spread": row["terminal_spread"],
        "terminal_result": row["terminal_result"], "decision_line": row["decision_line"],
        "own_decision_index": row["own_decision_index"], "actor_lead": row["actor_lead"],
        "bag_count": row["bag_count"], "recorded_action": row["chosen_notation"],
        "recorded_action_in_champion_equity6": chosen_key in {move_key(x) for x in current_pool},
        "candidate_count": len(candidate_list), "selection_worlds": SELECTION_WORLDS,
        "heldout_worlds": HELDOUT_WORLDS, "native_matrix_wall_ms": elapsed_ms,
        "wdl_selected_action": notation(view.board, candidate_list[wdl_choice]),
        "spread_selected_action": notation(view.board, candidate_list[spread_choice]),
        "wdl_policy_vs_recorded_match_point_delta": statistics.fmean(wdl_delta),
        "wdl_policy_vs_recorded_match_point_delta_ci95": percentile(wdl_delta),
        "wdl_policy_vs_recorded_nonloss_delta": (
            sum(x >= 0.5 for x in heldout_points[wdl_choice])
            - sum(x >= 0.5 for x in heldout_points[chosen_index])
        ) / HELDOUT_WORLDS,
        "wdl_policy_vs_recorded_mean_spread_delta": statistics.fmean(spread_delta),
        "wdl_policy_vs_recorded_mean_spread_delta_ci95": percentile(spread_delta),
        "spread_policy_vs_recorded_match_point_delta": statistics.fmean(spread_choice_wdl_delta),
        "candidates": candidate_records,
        "model_limit": "public-view sampled opponent rack; one greedy opponent reply and one greedy counter-response with leave; W/D signs of modeled margin, not calibrated full-game outcomes",
    }


def main() -> None:
    if OUTPUT.exists():
        raise SystemExit(f"refusing to overwrite {OUTPUT}")
    if PROGRESS.exists():
        raise SystemExit(f"refusing to overwrite {PROGRESS}")
    frozen = json.loads(SAMPLE.read_text(encoding="utf-8"))
    if len(frozen["selected"]) != 10 or frozen["sampled_game_count"] != 40:
        raise RuntimeError("frozen M1095 sample shape mismatch")
    lexicon = get_cached_lexicon(default_lexicon_path())
    positions = []
    with PROGRESS.open("x", encoding="utf-8") as progress:
        for i, row in enumerate(frozen["selected"]):
            result = run_position(row, i, lexicon)
            positions.append(result)
            progress.write(json.dumps({
                "completed_positions": len(positions), "position": result,
            }, separators=(",", ":")) + "\n")
            progress.flush()
            os.fsync(progress.fileno())
            print(json.dumps({
                "progress": len(positions), "of": len(frozen["selected"]),
                "seed": result["seed"], "stratum": result["stratum"],
                "native_matrix_wall_ms": round(result["native_matrix_wall_ms"], 1),
            }), flush=True)
    losses = [p for p in positions if p["stratum"] == "loss"]
    controls = [p for p in positions if p["stratum"] == "control"]
    category = [p["wdl_policy_vs_recorded_match_point_delta"] for p in losses]
    out = {
        "experiment": "M1095",
        "status": "COMPLETE_PUBLIC_VIEW_PAIRED_CONTINUATION_DIAGNOSTIC",
        "source_panel": "M1094",
        "frozen_sample_sha256": hashlib.sha256(SAMPLE.read_bytes()).hexdigest(),
        "no_seeds_reserved": True,
        "selection_worlds": SELECTION_WORLDS,
        "heldout_worlds": HELDOUT_WORLDS,
        "loss_positions": len(losses), "control_positions": len(controls),
        "loss_positions_with_positive_heldout_match_point_delta": sum(x > 0 for x in category),
        "loss_positions_with_positive_heldout_nonloss_delta": sum(
            p["wdl_policy_vs_recorded_nonloss_delta"] > 0 for p in losses),
        "loss_mean_match_point_delta": statistics.fmean(category),
        "control_mean_match_point_delta": statistics.fmean(
            p["wdl_policy_vs_recorded_match_point_delta"] for p in controls),
        "positions": positions,
        "interpretation_limit": "Outcome-stratified local diagnostic; candidate selection uses independent discovery worlds and evaluation uses held-out paired worlds. The two-ply margin-sign W/D estimate is not a full-game oracle and cannot establish recovered competitive wins.",
    }
    OUTPUT.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: out[k] for k in (
        "status", "loss_positions_with_positive_heldout_match_point_delta",
        "loss_mean_match_point_delta", "control_mean_match_point_delta")}, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
