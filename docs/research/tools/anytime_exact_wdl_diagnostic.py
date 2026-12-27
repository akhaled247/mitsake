"""Bounded public bag-empty W/D/L diagnostic on archived control turns.

Exploration/development diagnostic only: no official seeds, no new match panel,
no champion default change, and no strength claim.

For each archived control game (M1474 + M1476, full game denominator), select
the first search decision with bag_count == 0 and combined rack tiles <= the
public tile cap (default 10). Then compute:
  * exact minimax root value (bounded reference budget),
  * exact minimax value of the archived champion action (by solving its child),
  * timed candidate exact solve (default 1,800 ms, candidate anytime semantics).

W/D/L crossings are *minimax* sign changes between the champion action value
and the exact optimal value. They are reported separately from archived actual
game outcomes, which involve the imperfect Macondo opponent.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import os
import subprocess
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(r"C:\GitHub\scrabble")
MITS = ROOT / "mitsake"
if str(MITS) not in sys.path:
    sys.path.insert(0, str(MITS))

from scrabble_engine.endgame import game_from_public_view  # noqa: E402
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402
from scrabble_engine.m692_public_data import deserialize_view  # noqa: E402
from scrabble_engine.moves import Move, pass_move  # noqa: E402
from scrabble_engine.native_bridge import (  # noqa: E402
    _ensure_trie,
    native_solve_exact_fast_bounded,
)
from scrabble_engine.rules import Placement  # noqa: E402

EXPERIMENTS = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
SOURCES = [("M1474", "M1474_main_control"), ("M1476", "M1476_main_control")]


def input_provenance() -> dict:
    files = {}
    for _label, stem in SOURCES:
        for suffix in ("_panel.json", "_turns.jsonl"):
            path = EXPERIMENTS / f"{stem}{suffix}"
            raw = path.read_bytes()
            files[path.relative_to(ROOT).as_posix()] = {
                "bytes": len(raw),
                "sha256": hashlib.sha256(raw).hexdigest(),
            }
    return files


def engine_revision() -> str:
    try:
        return subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
        ).strip()
    except Exception:
        return "unknown"


def sign(value: int | None) -> int | None:
    if value is None:
        return None
    return (value > 0) - (value < 0)


def move_from_record(raw: dict) -> Move:
    kind = raw["kind"]
    if kind == "pass":
        return pass_move()
    if kind == "exchange":
        return Move(kind="exchange", exchange=tuple(raw.get("exchange", [])))
    placements = tuple(
        Placement(
            int(p["row"]),
            int(p["col"]),
            str(p["letter"]),
            bool(p.get("is_blank", False)),
        )
        for p in raw["placements"]
    )
    return Move(kind="play", placements=placements, score=int(raw.get("score", 0)))


def load_archives():
    panels = {}
    games = {}
    turns_by_game = defaultdict(list)
    for label, stem in SOURCES:
        panel_path = EXPERIMENTS / f"{stem}_panel.json"
        turns_path = EXPERIMENTS / f"{stem}_turns.jsonl"
        panel = json.loads(panel_path.read_text(encoding="utf-8-sig"))
        panels[label] = panel
        for game in panel["games_detail"]:
            key = (label, int(game["index"]))
            assert key not in games
            games[key] = game
        with turns_path.open(encoding="utf-8-sig") as f:
            for line in f:
                row = json.loads(line)
                if row.get("agent_id") != "search":
                    continue
                key = (label, int(row["game_index"]))
                assert int(games[key]["seed"]) == int(row["seed"])
                turns_by_game[key].append(row)
    for key in games:
        turns_by_game[key].sort(key=lambda row: int(row["turn_index"]))
    return panels, games, turns_by_game


def build_decision_rows(games, turns_by_game, tile_cap: int):
    selected = []
    universe = []
    for key in sorted(games):
        label, game_index = key
        panel_game = games[key]
        turns = turns_by_game.get(key, [])
        archived_spread = int(panel_game["spread_search"])
        archived_outcome = sign(archived_spread)
        first_bag_empty_total = None
        first_bag_empty_turn = None
        eligible = None
        bag_empty_count = 0
        for decision in turns:
            pv = decision["public_view_before"]
            if int(pv["bag_count"]) != 0:
                continue
            bag_empty_count += 1
            total = len(pv["rack"]) + int(pv["opponent_rack_size"])
            if first_bag_empty_total is None:
                first_bag_empty_total = total
                first_bag_empty_turn = int(decision["turn_index"])
            if eligible is None and 0 < total <= tile_cap:
                eligible = decision
        if eligible is not None:
            category = "included_first_eligible"
            selected.append((key, eligible))
        elif not turns:
            category = "excluded_no_search_decisions"
        elif bag_empty_count == 0:
            category = "excluded_no_bag_empty_search_decision"
        else:
            category = "excluded_bag_empty_but_above_tile_cap"
        universe.append(
            {
                "source": f"{label}_main_control_turns.jsonl",
                "panel": f"{label}_main_control",
                "seed": int(panel_game["seed"]),
                "game_index": game_index,
                "archived_outcome": archived_outcome,
                "archived_spread": archived_spread,
                "search_decisions": len(turns),
                "bag_empty_search_decisions": bag_empty_count,
                "first_bag_empty_total_tiles": first_bag_empty_total,
                "first_bag_empty_turn_index": first_bag_empty_turn,
                "category": category,
                "eligible_turn_index": (
                    int(eligible["turn_index"]) if eligible is not None else None
                ),
                "eligible_total_tiles": (
                    len(eligible["public_view_before"]["rack"])
                    + int(eligible["public_view_before"]["opponent_rack_size"])
                    if eligible is not None
                    else None
                ),
            }
        )
    return selected, universe


def solve_bounded(
    game,
    *,
    root_player: int,
    budget_ms: int,
    max_rack_tiles: int = 14,
):
    started = time.perf_counter()
    result, completed, solver_ms = native_solve_exact_fast_bounded(
        game,
        time_budget_ms=budget_ms,
        root_player=root_player,
        max_rack_tiles=max_rack_tiles,
        preserve_completed_root_action=False,
        root_order=0,
    )
    wall_ms = (time.perf_counter() - started) * 1000.0
    return result, bool(completed), float(solver_ms), float(wall_ms)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--tile-cap", type=int, default=10)
    parser.add_argument("--reference-budget-ms", type=int, default=4000)
    parser.add_argument("--champion-budget-ms", type=int, default=4000)
    parser.add_argument("--candidate-budget-ms", type=int, default=1800)
    parser.add_argument(
        "--out",
        type=Path,
        default=ROOT
        / "docs"
        / "research"
        / "discovery"
        / "ANYTIME_EXACT_WDL_FIRST_ELIGIBLE_2026-12-27.json",
    )
    parser.add_argument("--resume", action="store_true")
    args = parser.parse_args()

    workers = os.environ.get("MITSAKE_SEARCH_PARALLEL_WORKERS", "4")
    lex = get_cached_lexicon(default_lexicon_path())
    _ensure_trie(lex)
    panels, games, turns_by_game = load_archives()
    selected, universe = build_decision_rows(games, turns_by_game, args.tile_cap)

    existing = {}
    partial_path = args.out.with_suffix(args.out.suffix + ".partial")
    if args.resume and partial_path.exists():
        old = json.loads(partial_path.read_text(encoding="utf-8"))
        existing = {
            (row["source"], row["seed"], row["game_index"]): row
            for row in old.get("rows", [])
        }

    rows = []
    for ordinal, (key, decision) in enumerate(selected):
        label, game_index = key
        source = f"{label}_main_control_turns.jsonl"
        panel_game = games[key]
        row_key = (source, int(decision["seed"]), game_index)
        if row_key in existing:
            rows.append(existing[row_key])
            continue
        pv = decision["public_view_before"]
        view = deserialize_view(pv, lex)
        game = game_from_public_view(view)
        root_player = int(view.player)
        current_margin = int(game.scores[root_player] - game.scores[1 - root_player])
        total_tiles = len(pv["rack"]) + int(pv["opponent_rack_size"])
        archived_spread = int(panel_game["spread_search"])
        archived_outcome = sign(archived_spread)
        recorded_spread_before = decision.get("spread_search_before")
        row = {
            "source": source,
            "panel": f"{label}_main_control",
            "seed": int(decision["seed"]),
            "game_index": game_index,
            "turn_index": int(decision["turn_index"]),
            "move": decision["move_notation"],
            "total_tiles": total_tiles,
            "root_player": root_player,
            "current_margin": current_margin,
            "recorded_spread_before": recorded_spread_before,
            "current_margin_matches_recorded_spread_before": (
                recorded_spread_before is None
                or int(recorded_spread_before) == current_margin
            ),
            "archived_outcome": archived_outcome,
            "archived_spread": archived_spread,
        }

        # Exact optimal root value (minimax from the public state, including the
        # current game margin).
        ref_res, ref_complete, ref_ms, ref_wall_ms = solve_bounded(
            game,
            root_player=root_player,
            budget_ms=args.reference_budget_ms,
        )
        row.update(
            {
                "reference_complete": bool(ref_complete),
                "reference_ms": round(ref_ms, 1),
                "reference_wall_ms": round(ref_wall_ms, 1),
            }
        )
        if ref_complete:
            opt_diff = int(ref_res.score_diff)
            row.update(
                {
                    "optimal_minimax_diff": opt_diff,
                    "optimal_minimax_sign": sign(opt_diff),
                    "optimal_is_pass": bool(ref_res.move is None),
                    "optimal_expected_diff_excluding_margin": opt_diff - current_margin,
                }
            )

        # Timed candidate solve (same budget used for anytime integration probes).
        # Run independently of the reference to measure coverage on all eligible
        # decisions; only crossings use both results.
        cand_res, cand_complete, cand_ms, cand_wall_ms = solve_bounded(
            game,
            root_player=root_player,
            budget_ms=args.candidate_budget_ms,
        )
        candidate_has_move = bool(cand_res.move is not None)
        row.update(
            {
                "candidate_complete": bool(cand_complete),
                "candidate_ms": round(cand_ms, 1),
                "candidate_wall_ms": round(cand_wall_ms, 1),
                "candidate_has_move": candidate_has_move,
                "candidate_diff": (
                    int(cand_res.score_diff) if cand_complete else None
                ),
                "candidate_sign": (
                    sign(int(cand_res.score_diff)) if cand_complete else None
                ),
            }
        )

        # Exact value of the archived champion action.
        child = copy.deepcopy(game, {id(game.lexicon): game.lexicon})
        child.apply(move_from_record(decision["move_before"]))
        if child.over:
            champion_diff = int(
                child.scores[root_player] - child.scores[1 - root_player]
            )
            champion_complete = True
            champ_ms = 0.0
            champ_wall_ms = 0.0
            champion_terminal = True
        else:
            champ_res, champion_complete, champ_ms, champ_wall_ms = solve_bounded(
                child,
                root_player=root_player,
                budget_ms=args.champion_budget_ms,
            )
            champion_diff = (
                int(champ_res.score_diff) if champion_complete else None
            )
            champion_terminal = False
        row.update(
            {
                "champion_complete": bool(champion_complete),
                "champion_ms": round(champ_ms, 1),
                "champion_wall_ms": round(champ_wall_ms, 1),
                "champion_terminal_after_move": champion_terminal,
                "champion_is_pass": decision["move_before"].get("kind") == "pass",
                "champion_diff": champion_diff,
                "champion_sign": sign(champion_diff),
            }
        )
        if ref_complete and champion_complete:
            opt_diff = row["optimal_minimax_diff"]
            regret = opt_diff - champion_diff
            row["exact_regret"] = regret
            row["minimax_crossing"] = row["optimal_minimax_sign"] != row["champion_sign"]
            if row["minimax_crossing"]:
                pair = (row["optimal_minimax_sign"], row["champion_sign"])
                row["crossing_kind"] = {
                    (1, 0): "exact_win_vs_champion_draw",
                    (1, -1): "exact_win_vs_champion_loss",
                    (0, -1): "exact_draw_vs_champion_loss",
                }.get(pair, f"unexpected_{pair[0]}_{pair[1]}")
            else:
                row["crossing_kind"] = None
            # Anytime agent overrides only when the exact solver completes and
            # returns a concrete move; otherwise it keeps the champion action.
            if row["candidate_complete"]:
                assert row["candidate_diff"] == opt_diff, (
                    f"candidate exact value mismatch {row_key}: "
                    f"{row['candidate_diff']} vs {opt_diff}"
                )
            captured = bool(
                row["minimax_crossing"]
                and row["candidate_complete"]
                and row["candidate_has_move"]
            )
            row["candidate_captures_crossing"] = captured
            # Descriptive actual-game indicators (not causal replay claims).
            row["archived_outcome_matches_exact_sign"] = (
                archived_outcome == row["optimal_minimax_sign"]
            )
            row["archived_loss_despite_exact_win"] = bool(
                archived_outcome == -1 and row["optimal_minimax_sign"] == 1
            )
            row["archived_loss_despite_exact_win_champion_move_dropped_it"] = bool(
                archived_outcome == -1
                and row["optimal_minimax_sign"] == 1
                and row["champion_sign"] != 1
            )
        else:
            row["minimax_crossing"] = None
            row["crossing_kind"] = None
            row["candidate_captures_crossing"] = None
            row["exact_regret"] = None

        rows.append(row)
        # Crash-safe partial write.
        partial = {
            "schema": "mitsake-anytime-exact-wdl-diagnostic-partial/v1",
            "tile_cap": args.tile_cap,
            "rows": rows,
        }
        partial_path.write_text(
            json.dumps(partial, indent=2), encoding="utf-8"
        )
        if (ordinal + 1) % 10 == 0 or ordinal == 0:
            print(
                json.dumps(
                    {
                        "progress": f"{ordinal + 1}/{len(selected)}",
                        "key": row_key,
                        "total": total_tiles,
                        "ref_complete": ref_complete,
                        "champion_complete": champion_complete,
                        "candidate_complete": cand_complete,
                        "crossing": row["minimax_crossing"],
                    }
                ),
                flush=True,
            )
    partial_path.unlink(missing_ok=True)

    # Summary with full game denominator.
    resolved = [
        row
        for row in rows
        if row.get("reference_complete") and row.get("champion_complete")
    ]
    ref_resolved = [row for row in rows if row.get("reference_complete")]
    crossings = [row for row in resolved if row.get("minimax_crossing")]
    captured = [row for row in crossings if row.get("candidate_captures_crossing")]
    category_counts = Counter(item["category"] for item in universe)
    selected_total = len(rows)

    def outcome_counts(subset):
        c = Counter(row.get("archived_outcome") for row in subset)
        return {"win": c[1], "draw": c[0], "loss": c[-1]}

    def stratum(row):
        margin = abs(int(row["current_margin"]))
        if margin <= 10:
            return "abs_margin_le_10"
        if margin <= 25:
            return "abs_margin_11_25"
        return "abs_margin_gt_25"

    stratum_summary = {}
    for name in ["abs_margin_le_10", "abs_margin_11_25", "abs_margin_gt_25"]:
        subset = [row for row in rows if stratum(row) == name]
        s_res = [
            row
            for row in subset
            if row.get("reference_complete") and row.get("champion_complete")
        ]
        s_cross = [row for row in s_res if row.get("minimax_crossing")]
        stratum_summary[name] = {
            "eligible_denominator": len(subset),
            "reference_unresolved": len(subset)
            - sum(1 for row in subset if row.get("reference_complete")),
            "reference_resolved": sum(
                1 for row in subset if row.get("reference_complete")
            ),
            "champion_value_unresolved_after_reference": sum(
                1
                for row in subset
                if row.get("reference_complete")
                and not row.get("champion_complete")
            ),
            "both_resolved_denominator": len(s_res),
            "minimax_crossings": len(s_cross),
            "candidate_captured_crossings": sum(
                1 for row in s_cross if row.get("candidate_captures_crossing")
            ),
            "archived_outcomes_all_eligible": outcome_counts(subset),
        }

    prior_path = (
        ROOT
        / "docs"
        / "research"
        / "discovery"
        / "ANYTIME_EXACT_REGRET_28STATES_2026-12-27.json"
    )
    prior_check = None
    if prior_path.exists():
        prior_rows = json.loads(
            prior_path.read_text(encoding="utf-8")
        ).get("rows", [])
        prior_map = {
            (row["source"], row["seed"], row["game_index"], row["move"]): row
            for row in prior_rows
        }
        current_map = {
            (row["source"], row["seed"], row["game_index"], row["move"]): row
            for row in rows
        }
        overlap_keys = sorted(set(prior_map) & set(current_map))
        prior_resolved = [
            row
            for row in prior_rows
            if row.get("opt_diff") is not None
            and row.get("champion_diff") is not None
        ]
        overlap_resolved = [
            (prior_map[key], current_map[key])
            for key in overlap_keys
            if prior_map[key].get("opt_diff") is not None
            and current_map[key].get("optimal_minimax_diff") is not None
        ]
        prior_check = {
            "old_rows_total": len(prior_rows),
            "old_rows_both_values_resolved": len(prior_resolved),
            "old_resolved_signs": {
                "opt_win": sum(
                    1 for row in prior_resolved if row["opt_diff"] > 0
                ),
                "opt_loss": sum(
                    1 for row in prior_resolved if row["opt_diff"] < 0
                ),
                "minimax_crossings": sum(
                    1
                    for row in prior_resolved
                    if sign(row["opt_diff"]) != sign(row["champion_diff"])
                ),
            },
            "old_abs_opt_diff_bins": {
                ">25": sum(
                    1 for row in prior_resolved if abs(row["opt_diff"]) > 25
                ),
                "11_25": sum(
                    1
                    for row in prior_resolved
                    if 11 <= abs(row["opt_diff"]) <= 25
                ),
                "6_10": sum(
                    1
                    for row in prior_resolved
                    if 6 <= abs(row["opt_diff"]) <= 10
                ),
                "le_5": sum(
                    1 for row in prior_resolved if abs(row["opt_diff"]) <= 5
                ),
            },
            "selected_overlap_rows": len(overlap_keys),
            "overlap_both_opt_resolved": len(overlap_resolved),
            "opt_diff_exact_matches": sum(
                1
                for old_row, new_row in overlap_resolved
                if old_row["opt_diff"] == new_row["optimal_minimax_diff"]
            ),
            "overlap_champion_compared": sum(
                1
                for old_row, new_row in overlap_resolved
                if old_row.get("champion_diff") is not None
                and new_row.get("champion_diff") is not None
            ),
            "champion_diff_exact_matches": sum(
                1
                for old_row, new_row in overlap_resolved
                if old_row.get("champion_diff") is not None
                and new_row.get("champion_diff") is not None
                and old_row["champion_diff"] == new_row["champion_diff"]
            ),
            "margin_matches_recorded_spread_before_all_selected": sum(
                1
                for row in rows
                if row.get("current_margin_matches_recorded_spread_before")
            ),
            "margin_checks_denominator": len(rows),
        }

    summary = {
        "game_denominator_total": len(universe),
        "game_categories": dict(category_counts),
        "eligible_selected_decisions": selected_total,
        "selected_tile_distribution": dict(
            sorted(Counter(row["total_tiles"] for row in rows).items())
        ),
        "selected_archived_outcomes": outcome_counts(rows),
        "denominator_note": (
            "All eligible selected decisions retained; unresolved values are "
            "reported separately and never dropped from prevalence denominators."
        ),
        "resolution": {
            "reference_complete": sum(
                1 for row in rows if row.get("reference_complete")
            ),
            "reference_unresolved": sum(
                1 for row in rows if not row.get("reference_complete")
            ),
            "champion_value_complete_given_reference": sum(
                1 for row in resolved
            ),
            "champion_value_unresolved_given_reference": sum(
                1
                for row in ref_resolved
                if not row.get("champion_complete")
            ),
            "candidate_complete_all_selected": sum(
                1 for row in rows if row.get("candidate_complete")
            ),
            "candidate_unresolved_all_selected": sum(
                1 for row in rows if not row.get("candidate_complete")
            ),
        },
        "minimax_wdl": {
            "both_values_resolved": len(resolved),
            "optimal_sign_counts": {
                "win": sum(
                    1 for row in resolved if row["optimal_minimax_sign"] == 1
                ),
                "draw": sum(
                    1 for row in resolved if row["optimal_minimax_sign"] == 0
                ),
                "loss": sum(
                    1 for row in resolved if row["optimal_minimax_sign"] == -1
                ),
            },
            "champion_action_sign_counts": {
                "win": sum(
                    1 for row in resolved if row["champion_sign"] == 1
                ),
                "draw": sum(
                    1 for row in resolved if row["champion_sign"] == 0
                ),
                "loss": sum(
                    1 for row in resolved if row["champion_sign"] == -1
                ),
            },
            "minimax_crossing_count": len(crossings),
            "minimax_crossing_kinds": dict(
                Counter(row["crossing_kind"] for row in crossings)
            ),
            "crossings_candidate_captured": len(captured),
            "crossings_candidate_timed_out_or_nonmove": len(crossings) - len(captured),
            "crossing_rows": [
                {
                    "source": row["source"],
                    "seed": row["seed"],
                    "game_index": row["game_index"],
                    "turn_index": row["turn_index"],
                    "total_tiles": row["total_tiles"],
                    "current_margin": row["current_margin"],
                    "optimal_minimax_diff": row["optimal_minimax_diff"],
                    "champion_diff": row["champion_diff"],
                    "exact_regret": row["exact_regret"],
                    "archived_outcome": row["archived_outcome"],
                    "candidate_complete": row["candidate_complete"],
                    "candidate_captures_crossing": row[
                        "candidate_captures_crossing"
                    ],
                }
                for row in crossings
            ],
            "mean_exact_regret_both_resolved": (
                round(
                    sum(row["exact_regret"] for row in resolved) / len(resolved),
                    4,
                )
                if resolved
                else None
            ),
            "nonzero_regret_count": sum(
                1 for row in resolved if row["exact_regret"] > 0
            ),
            "sign_unchanged_with_positive_regret_count": sum(
                1
                for row in resolved
                if row["exact_regret"] > 0 and not row["minimax_crossing"]
            ),
        },
        "candidate_all_selected": {
            "complete": sum(1 for row in rows if row.get("candidate_complete")),
            "unresolved": sum(
                1 for row in rows if not row.get("candidate_complete")
            ),
            "complete_on_reference_resolved": sum(
                1
                for row in ref_resolved
                if row.get("candidate_complete")
            ),
            "unresolved_on_reference_resolved": sum(
                1
                for row in ref_resolved
                if not row.get("candidate_complete")
            ),
        },
        "actual_opponent_descriptive": {
            "note": "Archived outcomes are actual Macondo play, not minimax guarantees.",
            "both_resolved_archived_outcome_counts": outcome_counts(resolved),
            "archived_outcome_equals_optimal_sign": sum(
                1
                for row in resolved
                if row["archived_outcome"] == row["optimal_minimax_sign"]
            ),
            "archived_outcome_equals_champion_action_sign": sum(
                1
                for row in resolved
                if row["archived_outcome"] == row["champion_sign"]
            ),
            "archived_loss_despite_exact_optimal_win": sum(
                1
                for row in resolved
                if row["archived_outcome"] == -1
                and row["optimal_minimax_sign"] == 1
            ),
            "archived_loss_despite_exact_optimal_win_and_champion_dropped_it": sum(
                1
                for row in resolved
                if row["archived_outcome"] == -1
                and row["optimal_minimax_sign"] == 1
                and row["champion_sign"] != 1
            ),
            "archived_win_despite_optimal_minimax_loss": sum(
                1
                for row in resolved
                if row["archived_outcome"] == 1
                and row["optimal_minimax_sign"] == -1
            ),
        },
        "public_closeness_strata_full_eligible_denominator": stratum_summary,
    }
    if prior_check is not None:
        summary["prior_28_perspective_check"] = prior_check

    artifact = {
        "schema": "mitsake-anytime-exact-wdl-diagnostic/v1",
        "stage": "exploration_mechanism_development",
        "claim_scope": "bounded_local_public_archived_state_diagnostic_no_official_seeds_no_panel",
        "engine_revision": engine_revision(),
        "input_provenance": input_provenance(),
        "config": {
            "tile_cap_public_eligibility": args.tile_cap,
            "reference_budget_ms": args.reference_budget_ms,
            "champion_budget_ms": args.champion_budget_ms,
            "candidate_budget_ms": args.candidate_budget_ms,
            "solver_parallel_workers_env": workers,
            "selection_rule": (
                "first search decision per archived game with bag_count == 0 "
                "and combined rack tiles <= tile_cap"
            ),
            "minimax_definition": (
                "exact empty-bag perfect-information minimax spread from the "
                "public state; solver score_diff includes current game margin "
                "and is from the archived search player's perspective"
            ),
        },
        "summary": summary,
        "game_universe": universe,
        "rows": rows,
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(artifact, indent=2), encoding="utf-8")
    print(json.dumps({"written": str(args.out), "summary": summary}, indent=2), flush=True)


if __name__ == "__main__":
    main()
