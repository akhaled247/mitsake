"""Fast exact child fallback for remaining unresolved 11-14 scope children.

Exploration only; deterministic child solver, bounded time cap. No new games,
seeds, outcome selection, defaults, or strength claims.
"""
from __future__ import annotations

import argparse
import copy
import json
import os
import subprocess
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(r"C:\GitHub\scrabble")
if str(ROOT / "mitsake") not in sys.path:
    sys.path.insert(0, str(ROOT / "mitsake"))
os.environ.setdefault("SCRABBLE_ENGINE", "rust")
os.environ.setdefault("MITSAKE_SEARCH_PARALLEL_WORKERS", "4")
from scrabble_engine.endgame import game_from_public_view  # noqa: E402
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402
from scrabble_engine.m692_public_data import deserialize_view  # noqa: E402
from scrabble_engine.moves import Move, pass_move  # noqa: E402
from scrabble_engine.native_bridge import (  # noqa: E402
    _ensure_trie,
    native_solve_exact_fast_bounded,
)
from scrabble_engine.rules import Placement  # noqa: E402

TURNS = (
    ROOT
    / "ai-vault-scrabble"
    / "AI_Vault"
    / "experiments"
    / "M1475_main_control_turns.jsonl"
)
BASE = ROOT / "docs/research/discovery/ANYTIME_WIN_CERT_11_14_SCOPE_M1475_2026-12-27.json"
SUPP = ROOT / "docs/research/discovery/ANYTIME_WIN_CERT_11_14_SCOPE_M1475_SUPPLEMENT_2026-12-27.json"
OUT = ROOT / "docs/research/discovery/ANYTIME_WIN_CERT_11_14_SCOPE_M1475_FAST_SUPPLEMENT_2026-12-27.json"


def move_from_payload(payload):
    if payload is None:
        return pass_move()
    kind = payload["kind"]
    if kind == "pass":
        return pass_move()
    if kind == "exchange":
        return Move(kind="exchange", exchange=tuple(payload.get("exchange", [])))
    return Move(
        kind="play",
        placements=tuple(
            Placement(int(p["row"]), int(p["col"]), str(p["letter"]), bool(p.get("is_blank", False)))
            for p in payload["placements"]
        ),
        score=int(payload.get("score", 0)),
    )


def classify(control_proof, hybrid_proof):
    cc, hc = control_proof["complete"], hybrid_proof["complete"]
    c, h = control_proof["category"], hybrid_proof["category"]
    if cc and hc:
        if c != 1 and h == 1:
            return "proven_nonwin_to_win"
        if c == -1 and h == 0:
            return "proven_loss_to_draw"
        if c == 1 and h == 1:
            return "proven_win_to_win"
        if c == 1 and h != 1:
            return "proven_win_lost"
        return "proven_no_conversion"
    return "unresolved_proof"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--budget-ms", type=int, default=4000)
    parser.add_argument("--time-cap-s", type=float, default=60.0)
    args = parser.parse_args()
    base = json.loads(BASE.read_text(encoding="utf-8"))
    supp = json.loads(SUPP.read_text(encoding="utf-8"))
    supp_map = {
        (r["seed"], r["game_index"], r["turn_index"]): r for r in supp["rows"]
    }
    changed = [r for r in base["rows"] if r.get("changed_vs_guarded_control")]
    unresolved = []
    for row in changed:
        key = (row["seed"], row["game_index"], row["turn_index"])
        if key in supp_map:
            proofs = supp_map[key]["supplemental_proofs"]
        else:
            proofs = row["changed_decision_child_proofs"]
        for arm in ("control_child", "hybrid_child"):
            if not proofs[arm].get("complete"):
                unresolved.append((row, key, arm, proofs))
    lex = get_cached_lexicon(default_lexicon_path())
    _ensure_trie(lex)
    turns = {}
    with TURNS.open(encoding="utf-8-sig") as f:
        for line in f:
            r = json.loads(line)
            if r.get("event_type") == "completed_decision":
                turns[(int(r["seed"]), int(r["game_index"]), int(r["turn_index"]))] = r
    started = time.perf_counter()
    attempts = []
    resolved = {}
    for row, key, arm, proofs in unresolved:
        if time.perf_counter() - started > args.time_cap_s:
            attempts.append(
                {
                    "seed": key[0], "game_index": key[1], "turn_index": key[2],
                    "arm": arm, "skipped_due_to_cap": True,
                    "complete": False, "category": None,
                }
            )
            continue
        raw = turns[key]
        view = deserialize_view(raw["public_view_before"], lex)
        game = game_from_public_view(view)
        root_player = int(view.player)
        payload = row["control_move"] if arm == "control_child" else row["hybrid_move"]
        child = copy.deepcopy(game, {id(game.lexicon): game.lexicon})
        child.apply(move_from_payload(payload))
        p_started = time.perf_counter()
        result, complete, elapsed_ms = native_solve_exact_fast_bounded(
            child,
            time_budget_ms=args.budget_ms,
            root_player=root_player,
            max_rack_tiles=14,
            preserve_completed_root_action=False,
            root_order=0,
        )
        wall_ms = (time.perf_counter() - p_started) * 1000.0
        category = None
        if complete:
            diff = int(result.score_diff)
            category = (diff > 0) - (diff < 0)
        attempts.append(
            {
                "seed": key[0], "game_index": key[1], "turn_index": key[2],
                "arm": arm,
                "attempted": True,
                "budget_ms": args.budget_ms,
                "complete": bool(complete),
                "score_diff": int(result.score_diff) if complete else None,
                "category": category,
                "nodes": int(result.nodes),
                "elapsed_ms": round(float(elapsed_ms), 1),
                "wall_ms": round(wall_ms, 1),
            }
        )
        if complete:
            resolved[(key, arm)] = {
                "complete": True,
                "category": category,
                "terminal": False,
                "nodes": int(result.nodes),
                "elapsed_ms": round(float(elapsed_ms), 1),
                "wall_ms": round(wall_ms, 1),
                "source": "fast_exact_child_solver",
            }
        print(json.dumps(attempts[-1]), flush=True)
    # Build final proofs for all changed rows by merging original, supplement, and fast results.
    final_statuses = Counter()
    final_rows = []
    for row in changed:
        key = (row["seed"], row["game_index"], row["turn_index"])
        base_proofs = (
            supp_map[key]["supplemental_proofs"]
            if key in supp_map
            else row["changed_decision_child_proofs"]
        )
        proofs = {}
        for arm in ("control_child", "hybrid_child"):
            if (key, arm) in resolved:
                proofs[arm] = resolved[(key, arm)]
            else:
                proofs[arm] = base_proofs[arm]
        status = classify(proofs["control_child"], proofs["hybrid_child"])
        final_statuses[status] += 1
        final_rows.append(
            {
                "seed": key[0],
                "game_index": key[1],
                "turn_index": key[2],
                "total_tiles": row["total_tiles"],
                "hybrid_decision_source": row["hybrid_decision_source"],
                "control_child": proofs["control_child"],
                "hybrid_child": proofs["hybrid_child"],
                "combined_status": status,
            }
        )
    artifact = {
        "schema": "mitsake-win-cert-11-14-scope-fast-supplement/v1",
        "stage": "exploration_mechanism_development",
        "claim_scope": "bounded_child_proof_supplement_no_new_games",
        "base_artifact": BASE.relative_to(ROOT).as_posix(),
        "supplement_artifact": SUPP.relative_to(ROOT).as_posix(),
        "engine_revision": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
        ).strip(),
        "config": {"budget_ms_per_unresolved_child": args.budget_ms, "time_cap_s": args.time_cap_s},
        "summary": {
            "unresolved_child_arms_before": len(unresolved),
            "attempted": sum(1 for a in attempts if a.get("attempted")),
            "skipped_due_to_cap": sum(1 for a in attempts if a.get("skipped_due_to_cap")),
            "newly_complete_children": len(resolved),
            "supplement_wall_s": round(time.perf_counter() - started, 1),
            "final_changed_conversion_counts": dict(final_statuses),
            "final_unresolved_changed_rows": final_statuses.get("unresolved_proof", 0),
            "final_proven_conversion_rows": [
                r for r in final_rows
                if r["combined_status"] in ("proven_nonwin_to_win", "proven_loss_to_draw")
            ],
            "note": "Child proofs are optimal-reply state guarantees, not later execution.",
        },
        "attempts": attempts,
        "rows": final_rows,
    }
    OUT.write_text(json.dumps(artifact, indent=2), encoding="utf-8")
    print(json.dumps({"written": str(OUT), "summary": artifact["summary"]}, indent=2))


if __name__ == "__main__":
    main()
