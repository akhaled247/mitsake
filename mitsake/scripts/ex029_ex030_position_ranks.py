"""EX-029 rank order and EX-030 reduced budgets on the EX-021 positions.

One native replay feeds both preregistered labels. No match. No new draws.
"""


from __future__ import annotations
from scrabble_engine.repo_layout import AI_VAULT_ROOT, ENGINE_ROOT, REPO_ROOT

import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scrabble_engine.agents import HeuristicAgent, SearchAgent, evaluate_candidates_on_racks
from scrabble_engine.decision_trace import champion_selected_index, ranks_from_means
from scrabble_engine.evaluate import equity, tie_key
from scrabble_engine.game import ENDGAME_DOUBLE, TURN_GUARD, Game
from scrabble_engine.lexicon import get_cached_lexicon
from scrabble_engine.moves import generate_plays, notation
from scrabble_engine.tiles import Tile
from scripts.ex028_reply_calibration import champion_defaults_ok, spearman

EX021 = AI_VAULT_ROOT / "experiments" / "EX-021_disagreement_audit_2026-10-13.json"
PRE_B = AI_VAULT_ROOT / "experiments" / "EX-029_rank_shift_preregistration.md"
PRE_A = AI_VAULT_ROOT / "experiments" / "EX-030_reduced_budget_preregistration.md"
OUT_B = AI_VAULT_ROOT / "experiments" / "EX-029_rank_shift_2026-10-14.json"
OUT_A = AI_VAULT_ROOT / "experiments" / "EX-030_reduced_budget_2026-10-14.json"
LEXICON = ROOT / "lexicons" / "enable1.txt"
WALL_CAP_SECONDS = 1200.0
EXPECTED_WINNER_CHANGES = 60


def mean_of(values: list[float]) -> float:
    return sum(values) / len(values)


def trial_utilities(candidate, indexes: tuple[int, ...]) -> list[float]:
    by_index = {trial.trial_index: trial.utility for trial in candidate.trials}
    return [by_index[index] for index in indexes]


def racks_for(candidate, indexes: tuple[int, ...]) -> list[list[Tile]]:
    by_index = {trial.trial_index: trial.sampled_unseen_multiset for trial in candidate.trials}
    racks = []
    for index in indexes:
        text = by_index[index]
        racks.append([Tile("?", True) if letter == "?" else Tile(letter, False) for letter in text])
    return racks


def sampling_signal(notation_change_rate: float, override_gap: float) -> str:
    if notation_change_rate >= 0.20 or override_gap >= 0.10:
        return "SIGNAL"
    return "NO_SIGNAL"


def rank_label(order_change_rate: float) -> str:
    if order_change_rate >= 0.20:
        return "RANK_SHIFT"
    return "NO_RANK_SHIFT"


def budget_summary(rows: list[dict], independent_key: str, shared_key: str) -> dict:
    changes = 0
    independent_overrides = 0
    shared_overrides = 0
    for row in rows:
        if row[independent_key] != row[shared_key]:
            changes += 1
        if row[independent_key + "_index"] != 0:
            independent_overrides += 1
        if row[shared_key + "_index"] != 0:
            shared_overrides += 1
    count = len(rows)
    notation_rate = changes / count
    independent_rate = independent_overrides / count
    shared_rate = shared_overrides / count
    gap = abs(independent_rate - shared_rate)
    return {
        "decisions": count,
        "notation_changes": changes,
        "notation_change_rate": notation_rate,
        "independent_override_rate": independent_rate,
        "shared_override_rate": shared_rate,
        "override_gap": gap,
        "label": sampling_signal(notation_rate, gap),
    }


def _ranked(view):
    plays = generate_plays(view.board, view.rack, view.lexicon)
    return sorted(
        plays,
        key=lambda move: (equity(view.board, view.rack, move), move.score, tie_key(move)),
        reverse=True,
    )


def _search(view, seed: int):
    agent = SearchAgent(seed=seed, candidates=6, trials=4, exact_endgame=True, decision_trace=True)
    move = agent.choose(view)
    stats = agent.last_stats
    exact = bool(stats and stats.simulations == 0 and stats.exact_seconds > 0)
    return move, exact, agent.last_decision_trace


def run() -> tuple[dict, dict]:
    started = time.perf_counter()
    if OUT_B.exists() or OUT_A.exists():
        raise SystemExit("refusing to overwrite EX-029 or EX-030 output")
    if not PRE_B.exists() or not PRE_A.exists():
        raise SystemExit("preregistration missing")
    if not champion_defaults_ok():
        raise SystemExit("champion defaults mismatch")
    lexicon = get_cached_lexicon(str(LEXICON))
    if len(lexicon.words) != 168551:
        raise SystemExit("lexicon size")
    recorded = json.loads(EX021.read_text(encoding="utf-8"))
    rows = []
    mismatches = []
    invalid = None
    compared = 0
    for index, recorded_game in enumerate(recorded["game_rows"]):
        game_seed = recorded["seed"] + index
        search_starts = index % 2 == 0
        game = Game.new(lexicon, seed=game_seed, endgame_mode=ENDGAME_DOUBLE)
        heuristic = HeuristicAgent()
        playing = SearchAgent(seed=game_seed, candidates=6, trials=4, exact_endgame=True, decision_trace=True)
        ply = 0
        seen = 0
        while game.end_reason is None and ply < TURN_GUARD:
            if time.perf_counter() - started > WALL_CAP_SECONDS:
                invalid = "wall_cap"
                break
            view = game.public_view()
            search_to_move = (game.turn == 0) if search_starts else (game.turn == 1)
            ranked = _ranked(view)
            heuristic_move = heuristic.choose(view)
            if not ranked:
                game.apply(heuristic_move if not search_to_move else playing.choose(view))
                ply += 1
                continue
            if search_to_move:
                search_move = playing.choose(view)
                stats = playing.last_stats
                exact = bool(stats and stats.simulations == 0 and stats.exact_seconds > 0)
                trace = playing.last_decision_trace
            else:
                search_move, exact, trace = _search(view, game_seed * 1000 + ply)
            row = {
                "ply": ply,
                "search": notation(view.board, search_move),
                "heuristic": notation(view.board, heuristic_move),
                "equity1": notation(view.board, ranked[0]),
                "exact": exact,
                "override": (not exact) and notation(view.board, search_move) != notation(view.board, ranked[0]),
            }
            recorded_row = recorded_game["rows"][seen]
            compared += 1
            for key in ("ply", "search", "heuristic", "equity1", "exact", "override"):
                if row[key] != recorded_row[key]:
                    mismatches.append({"game": index, "ply": ply, "field": key})
            if not exact and trace is None:
                invalid = f"missing_trace game={index} ply={ply}"
                break
            if not exact and trace is not None:
                if trace.extras.get("rollout_index") != trace.selected_index:
                    mismatches.append({"game": index, "ply": ply, "field": "floor"})
                if len(trace.candidates) != 6 or trace.trial_count != 4:
                    invalid = f"shape game={index} ply={ply}"
                    break
                moves = ranked[:6]
                full_racks = racks_for(trace.candidates[0], (0, 1, 2, 3))
                two_racks = full_racks[:2]
                shared_full = evaluate_candidates_on_racks(view, moves, full_racks)
                shared_two = evaluate_candidates_on_racks(view, moves, two_racks)
                independent_full = [candidate.mean_utility for candidate in trace.candidates]
                independent_two = [mean_of(trial_utilities(candidate, (0, 1))) for candidate in trace.candidates]
                if abs(shared_full[0] - independent_full[0]) > 1e-6:
                    invalid = f"full_rescore game={index} ply={ply}"
                    break
                if abs(shared_two[0] - independent_two[0]) > 1e-6:
                    invalid = f"two_rescore game={index} ply={ply}"
                    break
                full_independent_index = champion_selected_index(independent_full)
                full_shared_index = champion_selected_index(shared_full)
                two_independent_index = champion_selected_index(independent_two)
                two_shared_index = champion_selected_index(shared_two)
                top_independent = champion_selected_index(independent_full[:3])
                top_shared = champion_selected_index(shared_full[:3])
                coefficient = spearman(independent_full, shared_full)
                rows.append(
                    {
                        "game": index,
                        "ply": ply,
                        "independent_ranks": ranks_from_means(independent_full),
                        "shared_ranks": ranks_from_means(shared_full),
                        "order_changed": ranks_from_means(independent_full) != ranks_from_means(shared_full),
                        "spearman": coefficient,
                        "full_independent_notation": trace.candidates[full_independent_index].notation,
                        "full_shared_notation": trace.candidates[full_shared_index].notation,
                        "full_independent_notation_index": full_independent_index,
                        "full_shared_notation_index": full_shared_index,
                        "two_independent_notation": trace.candidates[two_independent_index].notation,
                        "two_shared_notation": trace.candidates[two_shared_index].notation,
                        "two_independent_notation_index": two_independent_index,
                        "two_shared_notation_index": two_shared_index,
                        "top3_independent_notation": trace.candidates[top_independent].notation,
                        "top3_shared_notation": trace.candidates[top_shared].notation,
                        "top3_independent_notation_index": top_independent,
                        "top3_shared_notation_index": top_shared,
                    }
                )
            game.apply(search_move if search_to_move else heuristic_move)
            seen += 1
            ply += 1
        if invalid or mismatches:
            break
        if game.end_reason != recorded_game["end_reason"] or seen != len(recorded_game["rows"]):
            invalid = f"game_end {index}"
            break
    wall = time.perf_counter() - started
    if wall > WALL_CAP_SECONDS and invalid is None:
        invalid = "wall_cap"
    winner_changes = sum(
        1 for row in rows if row["full_independent_notation"] != row["full_shared_notation"]
    )
    if invalid is None and (mismatches or len(rows) != 109 or compared != 117 or winner_changes != EXPECTED_WINNER_CHANGES):
        invalid = f"checksum rows={len(rows)} compared={compared} winner_changes={winner_changes} mismatches={len(mismatches)}"
    order_changes = sum(1 for row in rows if row["order_changed"])
    defined = [row["spearman"] for row in rows if row["spearman"] is not None]
    order_rate = (order_changes / len(rows)) if rows else None
    rank_status = "INVALID" if invalid else rank_label(order_rate)
    two = budget_summary(rows, "two_independent_notation", "two_shared_notation") if rows else None
    top3 = budget_summary(rows, "top3_independent_notation", "top3_shared_notation") if rows else None
    if invalid:
        two_label = "INVALID"
        top3_label = "INVALID"
    else:
        two_label = two["label"]
        top3_label = top3["label"]
    common = {
        "wall_seconds": wall,
        "invalid_reason": invalid,
        "mismatches": mismatches,
        "rollout_decisions": len(rows),
        "compared_rows": compared,
        "winner_notation_changes_4x6": winner_changes,
        "strength_claim": False,
        "movegen_backend": "native" if os.environ.get("SCRABBLE_NATIVE") == "1" else "python",
    }
    report_b = {
        **common,
        "research_artifact": True,
        "label": "EX-029 rank shift",
        "status": rank_status,
        "order_changes": order_changes,
        "order_change_rate": order_rate,
        "spearman_defined": len(defined),
        "mean_spearman": (sum(defined) / len(defined)) if defined else None,
        "rows": rows,
    }
    report_a = {
        **common,
        "research_artifact": True,
        "label": "EX-030 reduced budget",
        "status": two_label,
        "primary_trials_0_1_candidates_6": two,
        "secondary_candidates_3_trials_4": {**(top3 or {}), "label": top3_label},
    }
    return report_b, report_a


def main() -> None:
    report_b, report_a = run()
    OUT_B.write_text(json.dumps(report_b, indent=2), encoding="utf-8")
    OUT_A.write_text(json.dumps(report_a, indent=2), encoding="utf-8")
    print(json.dumps({
        "ex029": report_b["status"],
        "order_change_rate": report_b["order_change_rate"],
        "mean_spearman": report_b["mean_spearman"],
        "ex030": report_a["status"],
        "primary": report_a["primary_trials_0_1_candidates_6"],
        "secondary": report_a["secondary_candidates_3_trials_4"],
        "wall_seconds": report_b["wall_seconds"],
        "invalid_reason": report_b["invalid_reason"],
    }, indent=2))
    if report_b["status"] == "INVALID" or report_a["status"] == "INVALID":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
