"""Preregistered public-view matched-world loss reference for M1076."""
from __future__ import annotations

import json
import random
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scrabble_engine.agents import _rank_search_candidates
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.m692_public_data import deserialize_view
from scrabble_engine.moves import Move, Placement, generate_plays, notation
from scrabble_engine.native_bridge import native_diagnostic_depth2_trial_values
from scrabble_engine.search_sampling import sample_opponent_rack

EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
ID = "M1076"
SUMMARY = EXP / f"{ID}_panel_summary.json"
GAMES = EXP / f"{ID}_game_progress.jsonl"
TURNS = EXP / f"{ID}_turn_progress.jsonl"
OUTPUT = EXP / f"{ID}_loss_reference.json"
WORLDS = 256
BOOTSTRAP_REPLICATES = 20_000


def _placement_key(move: Move) -> tuple:
    return move.placement_key()


def _move_key_from_event(event: dict) -> tuple:
    raw = event.get("move_before")
    if not isinstance(raw, dict) or raw.get("kind") != "play":
        raise ValueError("loss reference requires a recorded play action")
    return tuple(sorted((int(p["row"]), int(p["col"]), str(p["letter"]), bool(p["is_blank"])) for p in raw["placements"]))


def _position_event(events: list[dict]) -> dict | None:
    search_events = [e for e in events if e.get("agent_id") == "search" and e.get("event_type") == "completed_decision"]
    if not search_events:
        return None
    negative_responses = [
        e for e in events
        if e.get("agent_id") == "macondo-level5-prob"
        and e.get("spread_search_before") is not None
        and e.get("spread_search_after") is not None
        and float(e["spread_search_after"]) - float(e["spread_search_before"]) < 0
    ]
    if negative_responses:
        response = min(
            negative_responses,
            key=lambda e: float(e["spread_search_after"]) - float(e["spread_search_before"]),
        )
        previous = [e for e in search_events if int(e["turn_index"]) < int(response["turn_index"])]
        chosen = max(previous, key=lambda e: int(e["turn_index"])) if previous else None
    else:
        chosen = max(search_events, key=lambda e: int(e["turn_index"]))
    if chosen is None or not chosen.get("public_view_before"):
        return None
    if chosen.get("move_kind") == "play":
        return chosen
    earlier_plays = [
        e for e in search_events
        if int(e["turn_index"]) <= int(chosen["turn_index"])
        and e.get("move_kind") == "play" and e.get("public_view_before")
    ]
    return max(earlier_plays, key=lambda e: int(e["turn_index"])) if earlier_plays else None


def _evaluate_position(event: dict, game: dict, turns: list[dict], position_index: int, lexicon) -> dict:
    view = deserialize_view(event["public_view_before"], lexicon)
    legal = generate_plays(view.board, view.rack, view.lexicon)
    chosen_key = _move_key_from_event(event)
    legal_by_key = {_placement_key(move): move for move in legal}
    if chosen_key not in legal_by_key:
        raise RuntimeError("recorded budget96 action is not in the public-view legal root set")
    actual = legal_by_key[chosen_key]
    admitted = _rank_search_candidates(
        legal, view, candidates=12, candidate_pool="equity4_score8_budget96"
    )
    top_equity = _rank_search_candidates(legal, view, candidates=7, candidate_pool="equity")
    admitted_keys = {_placement_key(move) for move in admitted}
    eval_moves = list(admitted)
    seen = set(admitted_keys)
    for move in top_equity:
        key = _placement_key(move)
        if key not in seen and len(eval_moves) < 20:
            eval_moves.append(move)
            seen.add(key)
    if chosen_key not in seen:
        eval_moves.append(actual)
    chosen_index = next(i for i, move in enumerate(eval_moves) if _placement_key(move) == chosen_key)

    world_seed = 10760101 + position_index * 100_000
    sampler = random.Random(world_seed)
    worlds = []
    for index in range(WORLDS):
        rack = sample_opponent_rack(view.unseen, view.opponent_rack_size, sampler)
        worlds.append({"rack": rack, "evaluator_seed": world_seed + 1_000_000 + index})
    matrix = native_diagnostic_depth2_trial_values(view, eval_moves, worlds, transition="legal_state")
    chosen_values = matrix[chosen_index]
    bootstrap_seed = 10760201 + position_index
    rng = np.random.default_rng(bootstrap_seed)
    bootstrap_indices = rng.integers(0, WORLDS, size=(BOOTSTRAP_REPLICATES, WORLDS), dtype=np.int16)
    value_matrix = np.asarray(matrix, dtype=np.float64)
    gaps = value_matrix - value_matrix[chosen_index][None, :]
    bootstrap_gaps = np.stack(
        [gaps[i, bootstrap_indices].mean(axis=1) for i in range(len(eval_moves))], axis=0
    )
    candidate_records = []
    for index, move in enumerate(eval_moves):
        per_world_gaps = gaps[index].tolist()
        mean_gap = float(np.mean(per_world_gaps))
        interval = np.quantile(bootstrap_gaps[index], [.025, .975]).tolist()
        candidate_records.append({
            "action": notation(view.board, move),
            "placement_key": repr(_placement_key(move)),
            "in_budget96_admission_set": _placement_key(move) in admitted_keys,
            "equity_rank": next((rank for rank, m in enumerate(top_equity, start=1) if _placement_key(m) == _placement_key(move)), None),
            "mean_reference_value": sum(float(x) for x in matrix[index]) / WORLDS,
            "mean_gap_vs_chosen": mean_gap,
            "gap_ci_95": interval,
        })
    best_index = max(
        (i for i in range(len(eval_moves)) if i != chosen_index),
        key=lambda i: sum(float(matrix[i][j]) - float(chosen_values[j]) for j in range(WORLDS)) / WORLDS,
        default=chosen_index,
    )
    best = candidate_records[best_index]
    alternative_bootstrap = [bootstrap_gaps[i] for i in range(len(eval_moves)) if i != chosen_index]
    max_gap_bootstrap = np.max(np.stack(alternative_bootstrap), axis=0) if alternative_bootstrap else np.zeros(BOOTSTRAP_REPLICATES)
    selected_gap_ci = np.quantile(max_gap_bootstrap, [.025, .975]).tolist()
    if best["mean_gap_vs_chosen"] <= 0 or selected_gap_ci[0] <= 0:
        mechanism = "no_supported_action_regret"
    elif best["in_budget96_admission_set"]:
        mechanism = "admitted_root_misranking"
    else:
        mechanism = "outside_pool_root_opportunity"
    provenance = {
        key: event.get(key)
        for key in ("turn_index", "search_full_decision_wall_ms", "search_native_call_ms", "search_algorithm_elapsed_ms", "search_fallback_provenance")
    }
    return {
        "seed_cluster": int(game["seed"]),
        "game_index": int(game["game_index"]),
        "terminal_result": game["result"],
        "terminal_spread": game.get("spread_for_strength"),
        "selected_turn": int(event["turn_index"]),
        "selected_view": event["public_view_before"],
        "chosen_action": notation(view.board, actual),
        "decision_provenance": provenance,
        "worlds": WORLDS,
        "admitted_root_count": len(admitted),
        "evaluated_root_count": len(eval_moves),
        "root_evaluations": candidate_records,
        "best_reference_action": best["action"],
        "best_reference_gap_ci_95": selected_gap_ci,
        "mechanism": mechanism,
        "world_seed_base": world_seed,
        "bootstrap_seed": bootstrap_seed,
    }


def main() -> None:
    summary = json.loads(SUMMARY.read_text(encoding="utf-8"))
    if summary.get("status") != "COMPLETE_INTEGRITY_PASS_EXPLORATORY" or not all(summary.get("integrity_checks", {}).values()):
        raise RuntimeError("M1076 integrity summary is not PASS; loss analysis prohibited")
    games = [json.loads(line) for line in GAMES.read_text(encoding="utf-8").splitlines() if line.strip()]
    turns = [json.loads(line) for line in TURNS.read_text(encoding="utf-8").splitlines() if line.strip()]
    game_events = {}
    for game in games:
        key = (game["arm"], int(game["seed"]), int(game["game_index"]))
        game_events[key] = [e for e in turns if (e["arm"], int(e["seed"]), int(e["game_index"])) == key]
    budget_rows = [r for r in games if r["arm"] == "budget96"]
    clock_losses = [r for r in budget_rows if r.get("forfeit") and r["forfeit"].get("reason") == "cumulative_game_clock" and r["result"] == "L"]
    completed_losses = sorted(
        [r for r in budget_rows if r["forfeit"] is None and r["result"] == "L" and r.get("spread_for_strength") is not None],
        key=lambda r: int(r["spread_for_strength"]),
    )[:5]
    nonforfeit = [r for r in budget_rows if r["forfeit"] is None and r.get("spread_for_strength") is not None]
    median_spread = sorted(int(r["spread_for_strength"]) for r in nonforfeit)[len(nonforfeit) // 2] if nonforfeit else None
    controls = [r for r in budget_rows if r["forfeit"] is None and r["result"] in ("W", "D") and r.get("spread_for_strength") is not None]
    control = min(controls, key=lambda r: abs(int(r["spread_for_strength"]) - median_spread)) if controls and median_spread is not None else None
    selected = list(completed_losses)
    if control is not None and all((r["seed"], r["game_index"]) != (control["seed"], control["game_index"]) for r in selected):
        selected.append(control)
    lexicon = get_cached_lexicon(default_lexicon_path())
    position_rows = []
    for index, game in enumerate(selected):
        key = (game["arm"], int(game["seed"]), int(game["game_index"]))
        event = _position_event(game_events[key])
        if event is None:
            position_rows.append({"seed_cluster": int(game["seed"]), "game_index": int(game["game_index"]), "status": "NO_ELIGIBLE_PLAY_VIEW"})
            continue
        position_rows.append(_evaluate_position(event, game, turns, index, lexicon))
    category_clusters = {}
    for row in position_rows:
        if row.get("terminal_result") == "L" and row.get("mechanism") in ("admitted_root_misranking", "outside_pool_root_opportunity"):
            category_clusters.setdefault(row["mechanism"], set()).add(row["seed_cluster"])
    supported = [key for key, seeds in category_clusters.items() if len(seeds) >= 3]
    out = {
        "experiment_id": ID,
        "status": "ANALYZED_PREREGISTERED_PUBLIC_VIEW_LOSSES",
        "no_outcome_driven_panel_stopping": True,
        "candidate_clock_losses": [{k: r.get(k) for k in ("seed", "game_index", "result", "forfeit", "clock_used_search_ms", "clock_used_macondo_ms")} for r in clock_losses],
        "candidate_nonforfeit_losses_selected": [{k: r.get(k) for k in ("seed", "game_index", "result", "spread_for_strength")} for r in completed_losses],
        "candidate_wd_control": None if control is None else {k: control.get(k) for k in ("seed", "game_index", "result", "spread_for_strength")},
        "positions": position_rows,
        "high_confidence_actionable_mechanism": supported,
        "mechanism_cluster_counts": {k: len(v) for k, v in category_clusters.items()},
        "limitations": [
            "The fixed legal-state depth-two reference is a local diagnostic continuation, not a calibrated full-game win-probability oracle.",
            "Loss-game sampling is preregistered for mechanism discovery, not an unbiased regret estimate across all positions.",
            "No source change or default promotion is supported by this artifact alone.",
        ],
    }
    OUTPUT.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": out["status"], "analyzed_positions": len(position_rows), "high_confidence": supported}, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
