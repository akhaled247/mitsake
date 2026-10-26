"""EX-026: replay EX-021 decisions and compare utility components.

Not a strength match. Does not overwrite the EX-021 JSON.
Shared-rack scores reuse the equity candidate's recorded samples so the only
change is that every candidate sees those racks. A fresh diagnostic seed is
not an arm: it would change the sample and the sharing pattern together.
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
from scrabble_engine.decision_trace import ablation_selected, bag_phase, champion_selected_index
from scrabble_engine.evaluate import equity, tie_key
from scrabble_engine.game import ENDGAME_DOUBLE, TURN_GUARD, Game
from scrabble_engine.lexicon import get_cached_lexicon
from scrabble_engine.moves import generate_plays, notation
from scrabble_engine.tiles import Tile

EX021 = AI_VAULT_ROOT / "experiments" / "EX-021_disagreement_audit_2026-10-13.json"
OUT = AI_VAULT_ROOT / "experiments" / "EX-026_decision_component_replay_2026-10-13.json"

ABLATIONS = (
    "drop_reply",
    "hold_reply",
    "drop_score",
    "hold_score",
    "drop_leave",
    "hold_leave",
    "drop_exposure",
)


def _ranked(view):
    plays = generate_plays(view.board, view.rack, view.lexicon)
    return sorted(
        plays,
        key=lambda move: (equity(view.board, view.rack, move), move.score, tie_key(move)),
        reverse=True,
    )


def _tiles_from_multiset(text: str) -> list[Tile]:
    return [Tile("?", True) if letter == "?" else Tile(letter, False) for letter in text]


def _search_move(view, seed: int, trace: bool):
    agent = SearchAgent(seed=seed, candidates=6, trials=4, exact_endgame=True, decision_trace=trace)
    move = agent.choose(view)
    stats = agent.last_stats
    exact = bool(stats and stats.simulations == 0 and stats.exact_seconds > 0)
    return move, exact, agent.last_decision_trace


def _score_leave(candidate) -> float:
    return candidate.score + candidate.leave


def analyze_trace(trace, ranked, view) -> dict:
    chosen = trace.candidates[trace.selected_index]
    equity_best = trace.candidates[0]
    delta = trace.component_delta
    override = not trace.equity_best_selected
    item = {
        "formula": trace.formula,
        "equity_best_selected": trace.equity_best_selected,
        "selected_notation": trace.selected_notation,
        "equity_best_notation": trace.equity_best_notation,
        "bag_count": view.bag_count,
        "phase": bag_phase(view.bag_count),
        "candidate_count": len(trace.candidates),
        "trial_count": trace.trial_count,
        "rollout_index": trace.extras.get("rollout_index"),
        "selected_index": trace.selected_index,
    }
    if delta is None:
        item["component_delta"] = None
    else:
        item["component_delta"] = delta
        sacrifice = _score_leave(equity_best) - _score_leave(chosen)
        reply_reduction = None
        if delta["mean_reply"] is not None:
            reply_reduction = -delta["mean_reply"]
        item["score_leave_sacrifice"] = sacrifice
        item["reply_reduction"] = reply_reduction
        item["lower_reply"] = reply_reduction is not None and reply_reduction > 0
        item["reply_reduction_exceeds_sacrifice"] = (
            reply_reduction is not None and reply_reduction > sacrifice
        )
        item["positive_sacrifice"] = sacrifice > 0
    if override and all(trial.reply_score is not None for candidate in trace.candidates for trial in candidate.trials):
        item["ablation_selected"] = {
            mode: ablation_selected(trace.candidates, mode) for mode in ABLATIONS
        }
        item["ablation_returns_to_equity"] = {
            mode: item["ablation_selected"][mode] == 0 for mode in ABLATIONS
        }
    else:
        item["ablation_selected"] = None
        item["ablation_returns_to_equity"] = None

    shared = _attach_shared(trace, ranked, view)
    item.update(shared)
    if shared.get("shared_status") == "ok" and override:
        racks = [_tiles_from_multiset(trial.sampled_unseen_multiset) for trial in trace.candidates[0].trials]
        per_trial_matches = []
        for trial_index in range(len(racks)):
            one = evaluate_candidates_on_racks(
                view,
                ranked[: len(trace.candidates)],
                [racks[trial_index]],
            )
            per_trial_matches.append(champion_selected_index(one) == shared["shared_selected_index"])
        item["shared_trials_matching_mean"] = sum(per_trial_matches)
        item["shared_trial_count"] = len(per_trial_matches)
    return item


def _attach_shared(trace, ranked, view) -> dict:
    if any(trial.utility_kind != "legacy" or trial.reply_score is None for candidate in trace.candidates for trial in candidate.trials):
        return {"shared_status": "blocked_non_legacy_trial", "shared_seconds": 0.0}
    started = time.perf_counter()
    racks = [_tiles_from_multiset(trial.sampled_unseen_multiset) for trial in trace.candidates[0].trials]
    moves = ranked[: len(trace.candidates)]
    means = evaluate_candidates_on_racks(view, moves, racks)
    shared_seconds = time.perf_counter() - started
    if abs(means[0] - trace.candidates[0].mean_utility) > 1e-6:
        return {
            "shared_status": "confound_equity_rescore_mismatch",
            "shared_seconds": shared_seconds,
            "rescore_equity_mean": means[0],
            "recorded_equity_mean": trace.candidates[0].mean_utility,
        }
    shared_index = champion_selected_index(means)
    equity_leave = trace.candidates[0].leave
    chosen_on_shared = means[shared_index]
    # Reply on shared racks: utility = score - reply + leave => reply = score + leave - utility.
    def reply_at(index: int) -> float:
        candidate = trace.candidates[index]
        return candidate.score + candidate.leave - means[index]

    recorded_reply_reduction = None
    if trace.component_delta and trace.component_delta["mean_reply"] is not None:
        recorded_reply_reduction = -trace.component_delta["mean_reply"]
    shared_reply_reduction = reply_at(0) - reply_at(shared_index) if shared_index != 0 else 0.0
    shared_sacrifice = None
    if shared_index != 0:
        shared_sacrifice = (trace.candidates[0].score + equity_leave) - (
            trace.candidates[shared_index].score + trace.candidates[shared_index].leave
        )
    return {
        "shared_status": "ok",
        "shared_seconds": shared_seconds,
        "shared_selected_index": shared_index,
        "shared_selected_notation": trace.candidates[shared_index].notation,
        "shared_override": shared_index != 0,
        "shared_same_notation": trace.candidates[shared_index].notation == trace.selected_notation,
        "shared_reply_reduction": shared_reply_reduction if shared_index != 0 else None,
        "shared_score_leave_sacrifice": shared_sacrifice,
        "shared_lower_reply": shared_index != 0 and shared_reply_reduction > 0,
        "shared_reply_exceeds_sacrifice": (
            shared_index != 0 and shared_sacrifice is not None and shared_reply_reduction > shared_sacrifice
        ),
        "independent_reply_reduction": recorded_reply_reduction,
        "means_check_equity": means[0],
    }


def replay(lexicon, recorded: dict) -> dict:
    games_out = []
    mismatches = []
    analyses = []
    compared = 0
    for index, recorded_game in enumerate(recorded["game_rows"]):
        game_seed = recorded["seed"] + index
        search_starts = index % 2 == 0
        game = Game.new(lexicon, seed=game_seed, endgame_mode=ENDGAME_DOUBLE)
        heuristic = HeuristicAgent()
        playing = SearchAgent(seed=game_seed, candidates=6, trials=4, exact_endgame=True, decision_trace=True)
        rows = []
        ply = 0
        while game.end_reason is None and ply < TURN_GUARD:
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
                applied = search_move
            else:
                search_move, exact, trace = _search_move(view, game_seed * 1000 + ply, True)
                applied = heuristic_move
            s_note = notation(view.board, search_move)
            h_note = notation(view.board, heuristic_move)
            e_note = notation(view.board, ranked[0])
            override = (not exact) and s_note != e_note
            row = {
                "ply": ply,
                "search": s_note,
                "heuristic": h_note,
                "equity1": e_note,
                "exact": exact,
                "override": override,
            }
            recorded_row = recorded_game["rows"][len(rows)]
            compared += 1
            for key in ("ply", "search", "heuristic", "equity1", "exact", "override"):
                if row[key] != recorded_row[key]:
                    mismatches.append(
                        {
                            "game": index,
                            "ply": ply,
                            "field": key,
                            "replay": row[key],
                            "recorded": recorded_row[key],
                        }
                    )
            if not exact and trace is not None:
                if trace.extras.get("rollout_index") != trace.selected_index:
                    mismatches.append(
                        {
                            "game": index,
                            "ply": ply,
                            "field": "floor_changed_choice",
                            "replay": trace.selected_index,
                            "recorded": trace.extras.get("rollout_index"),
                        }
                    )
                detail = analyze_trace(trace, ranked, view)
                detail["game"] = index
                detail["ply"] = ply
                detail["search_to_move"] = search_to_move
                analyses.append(detail)
            rows.append(row)
            game.apply(applied)
            ply += 1
        games_out.append(
            {
                "seed": game_seed,
                "search_starts": search_starts,
                "end_reason": game.end_reason,
                "rows": len(rows),
                "recorded_rows": len(recorded_game["rows"]),
            }
        )
    return {
        "games": games_out,
        "compared_rows": compared,
        "mismatches": mismatches,
        "analyses": analyses,
    }


def _rate(hits: int, total: int):
    if total == 0:
        return None
    return hits / total


def summarize(analyses: list[dict]) -> dict:
    rollout = analyses
    overrides = [row for row in rollout if not row["equity_best_selected"]]
    shared_ok = [row for row in rollout if row.get("shared_status") == "ok"]
    shared_overrides = [row for row in overrides if row.get("shared_status") == "ok"]
    lower = [row for row in overrides if row.get("lower_reply")]
    lower_and_larger = [row for row in lower if row.get("reply_reduction_exceeds_sacrifice")]
    positive = [row for row in overrides if row.get("positive_sacrifice")]
    positive_lower = [row for row in positive if row.get("lower_reply")]
    positive_larger = [row for row in positive_lower if row.get("reply_reduction_exceeds_sacrifice")]

    def ablation_rate(mode: str) -> dict:
        usable = [row for row in overrides if row.get("ablation_returns_to_equity")]
        hits = sum(1 for row in usable if row["ablation_returns_to_equity"][mode])
        return {"n": len(usable), "returns_to_equity": hits, "rate": _rate(hits, len(usable))}

    phases = {}
    for name in ("early", "mid", "late"):
        group = [row for row in rollout if row["phase"] == name]
        group_overrides = [row for row in group if not row["equity_best_selected"]]
        phases[name] = {
            "decisions": len(group),
            "overrides": len(group_overrides),
            "override_rate": _rate(len(group_overrides), len(group)),
            "lower_reply_rate": _rate(sum(1 for row in group_overrides if row.get("lower_reply")), len(group_overrides)),
        }
    exposure_bins = {"zero": [], "nonzero": []}
    for row in overrides:
        delta = row.get("component_delta") or {}
        exposure = delta.get("exposure")
        key = "zero" if exposure == 0 else "nonzero"
        exposure_bins[key].append(row)

    shared_still = [row for row in shared_overrides if row.get("shared_override")]
    shared_same = [row for row in shared_ok if row.get("shared_same_notation")]
    trial_match_rows = [row for row in shared_overrides if "shared_trials_matching_mean" in row]
    trial_hits = sum(row["shared_trials_matching_mean"] for row in trial_match_rows)
    trial_total = sum(row["shared_trial_count"] for row in trial_match_rows)
    return {
        "rollout_decisions": len(rollout),
        "candidates": sum(row["candidate_count"] for row in rollout),
        "overrides": len(overrides),
        "override_rate": _rate(len(overrides), len(rollout)),
        "lower_reply": len(lower),
        "lower_reply_rate": _rate(len(lower), len(overrides)),
        "reply_reduction_exceeds_sacrifice": len(lower_and_larger),
        "reply_reduction_exceeds_sacrifice_rate_of_overrides": _rate(len(lower_and_larger), len(overrides)),
        "reply_reduction_exceeds_sacrifice_rate_of_lower_reply": _rate(len(lower_and_larger), len(lower)),
        "positive_sacrifice": len(positive),
        "positive_sacrifice_and_lower_reply": len(positive_lower),
        "positive_sacrifice_reply_exceeds": len(positive_larger),
        "ablation": {mode: ablation_rate(mode) for mode in ABLATIONS},
        "phases": phases,
        "exposure_bins": {
            key: {
                "overrides": len(rows),
                "lower_reply_rate": _rate(sum(1 for row in rows if row.get("lower_reply")), len(rows)),
            }
            for key, rows in exposure_bins.items()
        },
        "shared_ok": len(shared_ok),
        "shared_override_rate": _rate(sum(1 for row in shared_ok if row.get("shared_override")), len(shared_ok)),
        "shared_override_remains_among_independent_overrides": _rate(len(shared_still), len(shared_overrides)),
        "shared_same_notation_rate": _rate(len(shared_same), len(shared_ok)),
        "shared_lower_reply_among_shared_overrides": _rate(
            sum(1 for row in shared_still if row.get("shared_lower_reply")),
            len(shared_still),
        ),
        "shared_reply_exceeds_sacrifice_among_shared_overrides": _rate(
            sum(1 for row in shared_still if row.get("shared_reply_exceeds_sacrifice")),
            len(shared_still),
        ),
        "shared_seconds": sum(row.get("shared_seconds") or 0.0 for row in rollout),
        "paired_trial_agrees_with_shared_mean": _rate(trial_hits, trial_total),
        "paired_trial_observations": trial_total,
        "mean_component_delta_on_overrides": _mean_deltas(overrides),
    }


def _mean_deltas(overrides: list[dict]) -> dict:
    keys = ("immediate_score", "leave", "exposure", "mean_reply", "mean_utility")
    totals = {key: 0.0 for key in keys}
    counts = {key: 0 for key in keys}
    for row in overrides:
        delta = row.get("component_delta") or {}
        for key in keys:
            value = delta.get(key)
            if value is None:
                continue
            totals[key] += value
            counts[key] += 1
    return {key: (totals[key] / counts[key] if counts[key] else None) for key in keys}


def main() -> None:
    backend = "native" if os.environ.get("SCRABBLE_NATIVE") == "1" else "python"
    out = OUT if backend == "native" else OUT.with_name(OUT.stem + "_python.json")
    if out.exists():
        print(f"refusing to overwrite {out}", file=sys.stderr)
        raise SystemExit(2)
    recorded = json.loads(EX021.read_text(encoding="utf-8"))
    lexicon = get_cached_lexicon(str(ROOT / "lexicons" / "enable1.txt"))
    started = time.perf_counter()
    body = replay(lexicon, recorded)
    elapsed = time.perf_counter() - started
    summary = summarize(body["analyses"])
    exact = not body["mismatches"] and all(
        game["rows"] == game["recorded_rows"] for game in body["games"]
    )
    report = {
        "research_artifact": True,
        "label": "EX-026 decision component replay",
        "reproduction": "exact" if exact else "approximate",
        "ex021": str(EX021.relative_to(ROOT)),
        "seed": recorded["seed"],
        "recorded_backend": recorded["movegen_backend"],
        "replay_backend": "native" if os.environ.get("SCRABBLE_NATIVE") == "1" else "python",
        "elapsed_seconds": elapsed,
        "compared_rows": body["compared_rows"],
        "mismatch_count": len(body["mismatches"]),
        "mismatches": body["mismatches"][:20],
        "games": body["games"],
        "summary": summary,
        "decisions": body["analyses"],
    }
    out.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps({"reproduction": report["reproduction"], "mismatch_count": report["mismatch_count"], "summary": summary, "elapsed_seconds": elapsed}, indent=2))


if __name__ == "__main__":
    main()
