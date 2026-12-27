"""Bounded M1475 11-14 tile first-bag-empty scope probe for the hybrid.

Exploration/development only. Uses the archived M1475 control public views as
metadata-only decision states; no official seeds, new games, outcome selection,
defaults, or strength claims. Archive IDs are join keys only, never agent RNG
seeds: fresh disjoint nonofficial diagnostic seeds are used (same fresh seed
for paired control/hybrid agents). Final/terminal outcomes are excluded from
selection and inputs. Runs the guarded champion control and the opt-in
anytime+win-certificate hybrid at the same 2,000 ms decision budget, then
attempts bounded child outcome proofs only for changed decisions.
"""
from __future__ import annotations

import argparse
import copy
import json
import os
import statistics
import subprocess
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(r"C:\GitHub\scrabble")
if str(ROOT / "mitsake") not in sys.path:
    sys.path.insert(0, str(ROOT / "mitsake"))
os.environ.setdefault("SCRABBLE_ENGINE", "rust")
os.environ.setdefault("MITSAKE_SEARCH_PARALLEL_WORKERS", "4")
from scrabble_engine.agents import SearchAgent  # noqa: E402
from scrabble_engine.endgame import game_from_public_view  # noqa: E402
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402
from scrabble_engine.m692_public_data import deserialize_view  # noqa: E402
from scrabble_engine.native_bridge import (  # noqa: E402
    _ensure_trie,
    native_prove_endgame_outcome_bounded,
)

TURNS = (
    ROOT
    / "ai-vault-scrabble"
    / "AI_Vault"
    / "experiments"
    / "M1475_main_control_turns.jsonl"
)
DEFAULT_OUT = (
    ROOT
    / "docs/research/discovery/ANYTIME_WIN_CERT_11_14_SCOPE_M1475_2026-12-27.json"
)


def sha256(path: Path) -> str:
    import hashlib

    return hashlib.sha256(path.read_bytes()).hexdigest()


def engine_revision() -> str:
    try:
        return subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
        ).strip()
    except Exception:
        return "unknown"


def move_key(move):
    if move is None:
        return None
    if move.kind == "pass":
        return ("pass",)
    if move.kind == "exchange":
        return ("exchange", tuple(sorted(move.exchange)))
    return (
        "play",
        tuple(
            sorted(
                (int(p.row), int(p.col), str(p.letter), bool(p.is_blank))
                for p in move.placements
            )
        ),
    )


def key_from_record(raw):
    if raw is None:
        return None
    kind = raw.get("kind")
    if kind == "pass":
        return ("pass",)
    if kind == "exchange":
        return ("exchange", tuple(sorted(raw.get("exchange", []))))
    return (
        "play",
        tuple(
            sorted(
                (
                    int(p["row"]),
                    int(p["col"]),
                    str(p["letter"]),
                    bool(p.get("is_blank", False)),
                )
                for p in raw.get("placements", [])
            )
        ),
    )


def move_payload(move):
    if move is None:
        return None
    return {
        "kind": move.kind,
        "score": int(getattr(move, "score", 0) or 0),
        "placements": [
            {
                "row": int(p.row),
                "col": int(p.col),
                "letter": str(p.letter),
                "is_blank": bool(p.is_blank),
            }
            for p in move.placements
        ],
        "exchange": list(move.exchange),
    }


def agent_args(
    seed: int,
    *,
    anytime_tiles: int,
    win_certificate_ms: int,
    total_deadline_ms: float,
    reserve_ms: float,
):
    return {
        "seed": seed,
        "candidates": 6,
        "trials": 4,
        "exact_endgame": True,
        "exact_endgame_tile_threshold": 6,
        "exact_endgame_anytime_tiles": anytime_tiles,
        "exact_endgame_anytime_win_certificate_ms": win_certificate_ms,
        "total_decision_deadline_ms": total_deadline_ms,
        "search_decision_deadline_reserve_ms": reserve_ms,
        "search_cooperative_movegen_deadline": True,
    }


def select_states():
    games = defaultdict(list)
    with TURNS.open(encoding="utf-8-sig") as f:
        for line in f:
            r = json.loads(line)
            if r.get("event_type") != "completed_decision":
                continue
            games[(int(r["seed"]), int(r["game_index"]))].append(r)
    selected = []
    first_totals = Counter()
    for key in sorted(games):
        rows = sorted(games[key], key=lambda r: int(r["turn_index"]))
        first_bag_empty = None
        for r in rows:
            if r.get("agent_id") != "search":
                continue
            pv = r.get("public_view_before")
            if not isinstance(pv, dict) or "rack" not in pv:
                continue
            if int(pv["bag_count"]) != 0:
                continue
            first_bag_empty = r
            break
        if first_bag_empty is None:
            continue
        pv = first_bag_empty["public_view_before"]
        total = len(pv["rack"]) + int(pv["opponent_rack_size"])
        first_totals[total] += 1
        if 11 <= total <= 14:
            selected.append((key, first_bag_empty, total))
    return selected, first_totals


def prove_child(game, root_player: int, proof_budget_ms: int, remaining_proof_budget_s: float):
    if game.over:
        margin = int(game.scores[root_player] - game.scores[1 - root_player])
        sign = (margin > 0) - (margin < 0)
        return {
            "complete": True,
            "category": int(sign),
            "terminal": True,
            "terminal_margin_search_perspective": margin,
            "nodes": 0,
            "elapsed_ms": 0.0,
            "wall_ms": 0.0,
        }
    if remaining_proof_budget_s <= 0.05:
        return {
            "complete": False,
            "category": None,
            "terminal": False,
            "nodes": 0,
            "elapsed_ms": 0.0,
            "wall_ms": 0.0,
            "skipped_due_to_budget_cap": True,
        }
    budget_ms = max(5, int(min(proof_budget_ms / 1000.0, remaining_proof_budget_s) * 1000))
    started = time.perf_counter()
    category, nodes, complete, elapsed_ms = native_prove_endgame_outcome_bounded(
        game,
        root_player=root_player,
        time_budget_ms=budget_ms,
        max_rack_tiles=14,
    )
    return {
        "complete": bool(complete),
        "category": category,
        "terminal": False,
        "nodes": int(nodes),
        "elapsed_ms": round(float(elapsed_ms), 1),
        "wall_ms": round((time.perf_counter() - started) * 1000.0, 1),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--proof-budget-ms", type=int, default=1000)
    parser.add_argument("--proof-time-cap-s", type=float, default=80.0)
    parser.add_argument("--total-wall-cap-s", type=float, default=230.0)
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    args = parser.parse_args()

    lex = get_cached_lexicon(default_lexicon_path())
    _ensure_trie(lex)
    selected, first_totals = select_states()
    if len(selected) != 53:
        raise RuntimeError(f"expected 53 M1475 first bag-empty 11-14 states, got {len(selected)}")
    print(
        json.dumps(
            {
                "selected": len(selected),
                "all_first_bag_empty_totals": dict(sorted(first_totals.items())),
            }
        ),
        flush=True,
    )
    started_all = time.perf_counter()
    proof_started = None
    proof_time_used = 0.0
    rows_out = []
    for idx, ((seed, gi), archived_row, total) in enumerate(selected):
        pv = archived_row["public_view_before"]
        view = deserialize_view(pv, lex)
        game = game_from_public_view(view)
        if game.over:
            raise RuntimeError(f"terminal view selected {seed} {gi}")
        root_player = int(view.player)
        margin = int(game.scores[root_player] - game.scores[1 - root_player])
        if int(archived_row.get("spread_search_before")) != margin:
            raise RuntimeError(f"margin mismatch {seed} {gi}")
        # Fresh disjoint nonofficial diagnostic RNG seed; archive seed is join
        # metadata only. The same fresh seed pairs control and hybrid agents.
        diagnostic_seed = 916000000 + idx
        # Guarded champion control action under the same public state and seed.
        control_agent = SearchAgent(
            **agent_args(
                diagnostic_seed,
                anytime_tiles=0,
                win_certificate_ms=0,
                total_deadline_ms=2000.0,
                reserve_ms=20.0,
            )
        )
        cstarted = time.perf_counter()
        control_move = control_agent.choose(view)
        control_ms = (time.perf_counter() - cstarted) * 1000.0
        # Opt-in hybrid at the development budget.
        hybrid_agent = SearchAgent(
            **agent_args(
                diagnostic_seed,
                anytime_tiles=14,
                win_certificate_ms=500,
                total_deadline_ms=2000.0,
                reserve_ms=20.0,
            )
        )
        hstarted = time.perf_counter()
        hybrid_move = hybrid_agent.choose(view)
        hybrid_ms = (time.perf_counter() - hstarted) * 1000.0
        stats = hybrid_agent.last_stats
        changed = move_key(hybrid_move) != move_key(control_move)
        source = (
            "win_certificate"
            if stats.exact_win_certificate_completed
            else "exact_spread"
            if stats.exact_solves > 0 and not stats.exact_endgame_fallback
            else "incumbent_fallback"
        )
        row = {
            "seed": seed,
            "game_index": gi,
            "turn_index": int(archived_row["turn_index"]),
            "total_tiles": total,
            "bag_count": int(pv["bag_count"]),
            "current_margin": margin,
            "archived_seed_join_key": seed,
            "diagnostic_seed": diagnostic_seed,
            "archived_move_notation": archived_row["move_notation"],
            "archived_move_kind": archived_row["move_kind"],
            "control_wall_ms": round(control_ms, 1),
            "hybrid_wall_ms": round(hybrid_ms, 1),
            "hybrid_decision_source": source,
            "changed_vs_guarded_control": bool(changed),
            "control_matches_archived_move": move_key(control_move)
            == key_from_record(archived_row.get("move_before")),
            "control_move": move_payload(control_move),
            "hybrid_move": move_payload(hybrid_move),
            "exact_spread_attempted": bool(
                stats.exact_solves > 0 or stats.exact_nodes > 0 or stats.exact_seconds > 0
            ),
            "exact_spread_completed": bool(stats.exact_solves > 0),
            "exact_spread_nodes": int(stats.exact_nodes),
            "exact_spread_seconds": round(float(stats.exact_seconds), 6),
            "win_cert_attempted": bool(stats.exact_win_certificate_attempted),
            "win_cert_completed": bool(stats.exact_win_certificate_completed),
            "win_cert_nodes": int(stats.exact_win_certificate_nodes),
            "win_cert_seconds": round(float(stats.exact_win_certificate_seconds), 6),
            "fallback": bool(stats.exact_endgame_fallback),
            "decision_deadline_overrun_ms": round(
                float(stats.decision_deadline_overrun_ms), 3
            ),
        }
        if changed:
            # Child outcome proofs only for changed decisions, bounded by caps.
            proofs = {}
            for arm, move in (("control_child", control_move), ("hybrid_child", hybrid_move)):
                child = copy.deepcopy(game, {id(game.lexicon): game.lexicon})
                child.apply(move)
                p_started = time.perf_counter()
                proof = prove_child(
                    child,
                    root_player,
                    args.proof_budget_ms,
                    args.proof_time_cap_s - proof_time_used,
                )
                proof_time_used += time.perf_counter() - p_started
                proofs[arm] = proof
            control_cat = proofs["control_child"]["category"]
            hybrid_cat = proofs["hybrid_child"]["category"]
            control_complete = proofs["control_child"]["complete"]
            hybrid_complete = proofs["hybrid_child"]["complete"]
            if control_complete and hybrid_complete:
                if control_cat != 1 and hybrid_cat == 1:
                    conversion = "proven_nonwin_to_win"
                elif control_cat == -1 and hybrid_cat == 0:
                    conversion = "proven_loss_to_draw"
                elif control_cat == 1 and hybrid_cat == 1:
                    conversion = "proven_win_to_win"
                elif control_cat == 1 and hybrid_cat != 1:
                    conversion = "proven_win_lost"
                else:
                    conversion = "proven_no_conversion"
            else:
                conversion = "unresolved_proof"
            row["changed_decision_child_proofs"] = proofs
            row["changed_decision_conversion_status"] = conversion
            row["child_proof_note"] = (
                "Child category is an optimal-reply proof from the actual "
                "post-action state; it does not establish later execution."
            )
        rows_out.append(row)
        if (idx + 1) % 5 == 0 or idx == 0:
            print(
                json.dumps(
                    {
                        "progress": f"{idx + 1}/{len(selected)}",
                        "elapsed_s": round(time.perf_counter() - started_all, 1),
                        "key": [seed, gi],
                        "total": total,
                        "source": source,
                        "changed": changed,
                        "hybrid_wall_ms": row["hybrid_wall_ms"],
                        "overrun_ms": row["decision_deadline_overrun_ms"],
                    }
                ),
                flush=True,
            )
        if time.perf_counter() - started_all > args.total_wall_cap_s:
            print(
                json.dumps(
                    {
                        "stopped_at_wall_cap": True,
                        "completed": idx + 1,
                        "elapsed_s": round(time.perf_counter() - started_all, 1),
                    }
                ),
                flush=True,
            )
            break

    sources = Counter(r["hybrid_decision_source"] for r in rows_out)
    changed_rows = [r for r in rows_out if r["changed_vs_guarded_control"]]
    conversion_counts = Counter(
        r.get("changed_decision_conversion_status") for r in changed_rows
    )
    wall_values = sorted(r["hybrid_wall_ms"] for r in rows_out)
    def quantile(sorted_values, q):
        if not sorted_values:
            return None
        index = min(len(sorted_values) - 1, int(round((len(sorted_values) - 1) * q)))
        return sorted_values[index]
    overruns = [r["decision_deadline_overrun_ms"] for r in rows_out]
    summary = {
        "selected_rows_expected": 53,
        "rows_completed": len(rows_out),
        "all_rows_completed": len(rows_out) == 53,
        "total_wall_s": round(time.perf_counter() - started_all, 1),
        "proof_time_used_s": round(proof_time_used, 1),
        "first_bag_empty_totals_all_M1475_games": dict(sorted(first_totals.items())),
        "tile_distribution_selected": dict(
            sorted(Counter(r["total_tiles"] for r in rows_out).items())
        ),
        "hybrid_decision_sources": dict(sorted(sources.items())),
        "exact_spread_completed": sum(r["exact_spread_completed"] for r in rows_out),
        "win_certificate_attempts": sum(r["win_cert_attempted"] for r in rows_out),
        "win_certificate_completions": sum(r["win_cert_completed"] for r in rows_out),
        "fallback_count": sum(r["fallback"] for r in rows_out),
        "changed_vs_guarded_control": len(changed_rows),
        "changed_by_source": dict(
            sorted(Counter(r["hybrid_decision_source"] for r in changed_rows).items())
        ),
        "control_matches_archived_move": sum(
            r["control_matches_archived_move"] for r in rows_out
        ),
        "hybrid_wall_ms": {
            "mean": round(statistics.fmean(wall_values), 1) if wall_values else None,
            "median": round(statistics.median(wall_values), 1) if wall_values else None,
            "p90": quantile(wall_values, 0.90),
            "p95": quantile(wall_values, 0.95),
            "max": max(wall_values) if wall_values else None,
        },
        "wall_over_2000ms_count": sum(v > 2000.0 for v in wall_values),
        "decision_deadline_overrun_count": sum(v > 0.0 for v in overruns),
        "decision_deadline_overrun_max_ms": max(overruns) if overruns else None,
        "changed_decision_conversion_counts": dict(conversion_counts),
        "unresolved_changed_proof_count": conversion_counts.get("unresolved_proof", 0),
        "proof_budget_ms_per_child": args.proof_budget_ms,
        "proof_time_cap_s": args.proof_time_cap_s,
        "total_wall_cap_s": args.total_wall_cap_s,
        "official_seeds_used": False,
        "new_games_used": False,
        "defaults_changed": False,
        "strength_inference_permitted": False,
        "selection_note": "All 53 first-bag-empty M1475 Search states with combined tiles 11-14; no outcome filtering.",
        "interpretation_note": "Archived outcome metadata only; child proofs are optimal-reply state proofs, not later game execution.",
    }
    artifact = {
        "schema": "mitsake-win-cert-11-14-scope-probe/v1",
        "stage": "exploration_mechanism_development",
        "claim_scope": "bounded_public_archived_state_scope_probe_no_official_seeds_no_new_games",
        "engine_revision": engine_revision(),
        "input_provenance": {
            TURNS.relative_to(ROOT).as_posix(): sha256(TURNS),
        },
        "config": {
            "experiment": "M1475_main_control_turns",
            "tile_range": [11, 14],
            "selection": "first search bag-empty decision per game with combined rack tiles 11-14",
            "anytime_tiles": 14,
            "win_certificate_ms": 500,
            "total_decision_deadline_ms": 2000.0,
            "reserve_ms": 20.0,
            "proof_budget_ms_per_child": args.proof_budget_ms,
            "diagnostic_seed_base": 916000000,
            "archive_seed_use": "join key only; never passed to any agent or solver RNG",
            "solver_randomness": "fresh disjoint nonofficial diagnostic seeds, same seed for paired control and hybrid checks",
            "terminal_outcome_exclusion": "final/terminal outcomes excluded from selection and all inputs",
        },
        "summary": summary,
        "rows": rows_out,
    }
    args.out.write_text(json.dumps(artifact, indent=2), encoding="utf-8")
    print(json.dumps({"written": str(args.out), "summary": summary}, indent=2), flush=True)


if __name__ == "__main__":
    main()
