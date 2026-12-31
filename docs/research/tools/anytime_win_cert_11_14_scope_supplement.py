"""Supplemental deeper child proofs for unresolved changed 11-14 scope rows.

Exploration/development only; no new seeds/games/outcomes. Uses deterministic
child outcome proofs with a bounded extra time cap.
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
from scrabble_engine.endgame import game_from_public_view  # noqa: E402
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402
from scrabble_engine.m692_public_data import deserialize_view  # noqa: E402
from scrabble_engine.moves import Move, pass_move  # noqa: E402
from scrabble_engine.native_bridge import (  # noqa: E402
    _ensure_trie,
    native_prove_endgame_outcome_bounded,
)
from scrabble_engine.rules import Placement  # noqa: E402

TURNS = (
    ROOT
    / "ai-vault-scrabble"
    / "AI_Vault"
    / "experiments"
    / "M1475_main_control_turns.jsonl"
)
BASE = (
    ROOT
    / "docs/research/discovery/ANYTIME_WIN_CERT_11_14_SCOPE_M1475_2026-12-27.json"
)
OUT = (
    ROOT
    / "docs/research/discovery/ANYTIME_WIN_CERT_11_14_SCOPE_M1475_SUPPLEMENT_2026-12-27.json"
)


def move_from_payload(payload):
    if payload is None:
        return None
    kind = payload["kind"]
    if kind == "pass":
        return pass_move()
    if kind == "exchange":
        return Move(kind="exchange", exchange=tuple(payload.get("exchange", [])))
    return Move(
        kind="play",
        placements=tuple(
            Placement(
                int(p["row"]), int(p["col"]), str(p["letter"]), bool(p.get("is_blank", False))
            )
            for p in payload["placements"]
        ),
        score=int(payload.get("score", 0)),
    )


def classify(control_proof, hybrid_proof):
    c_complete = control_proof["complete"]
    h_complete = hybrid_proof["complete"]
    c_cat = control_proof["category"]
    h_cat = hybrid_proof["category"]
    if c_complete and h_complete:
        if c_cat != 1 and h_cat == 1:
            return "proven_nonwin_to_win"
        if c_cat == -1 and h_cat == 0:
            return "proven_loss_to_draw"
        if c_cat == 1 and h_cat == 1:
            return "proven_win_to_win"
        if c_cat == 1 and h_cat != 1:
            return "proven_win_lost"
        return "proven_no_conversion"
    return "unresolved_proof"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--proof-budget-ms", type=int, default=4000)
    parser.add_argument("--proof-time-cap-s", type=float, default=80.0)
    args = parser.parse_args()
    base = json.loads(BASE.read_text(encoding="utf-8"))
    rows = [r for r in base["rows"] if r.get("changed_vs_guarded_control")]
    targets = [r for r in rows if r.get("changed_decision_conversion_status") == "unresolved_proof"]
    lex = get_cached_lexicon(default_lexicon_path())
    _ensure_trie(lex)
    all_turns = {}
    with TURNS.open(encoding="utf-8-sig") as f:
        for line in f:
            r = json.loads(line)
            if r.get("event_type") == "completed_decision":
                all_turns[(int(r["seed"]), int(r["game_index"]), int(r["turn_index"]))] = r
    started = time.perf_counter()
    proof_time = 0.0
    supplemental_rows = []
    updated = {}
    for row in targets:
        raw = all_turns[(row["seed"], row["game_index"], row["turn_index"])]
        view = deserialize_view(raw["public_view_before"], lex)
        game = game_from_public_view(view)
        root_player = int(view.player)
        old_proofs = row["changed_decision_child_proofs"]
        new_proofs = {}
        for arm, payload in (
            ("control_child", row["control_move"]),
            ("hybrid_child", row["hybrid_move"]),
        ):
            old = old_proofs[arm]
            if old.get("complete"):
                new_proofs[arm] = old
                continue
            if time.perf_counter() - started > args.proof_time_cap_s:
                new_proofs[arm] = {
                    **old,
                    "supplemental_skipped_due_to_cap": True,
                }
                continue
            move = move_from_payload(payload)
            child = copy.deepcopy(game, {id(game.lexicon): game.lexicon})
            child.apply(move)
            p_started = time.perf_counter()
            category, nodes, complete, elapsed_ms = native_prove_endgame_outcome_bounded(
                child,
                root_player=root_player,
                time_budget_ms=args.proof_budget_ms,
                max_rack_tiles=14,
            )
            proof_time += time.perf_counter() - p_started
            new_proofs[arm] = {
                "supplemental_attempt": True,
                "budget_ms": args.proof_budget_ms,
                "complete": bool(complete),
                "category": category,
                "nodes": int(nodes),
                "elapsed_ms": round(float(elapsed_ms), 1),
                "wall_ms": round((time.perf_counter() - p_started) * 1000.0, 1),
            }
        updated[(row["seed"], row["game_index"], row["turn_index"])] = new_proofs
        supplemental_rows.append(
            {
                "seed": row["seed"],
                "game_index": row["game_index"],
                "turn_index": row["turn_index"],
                "total_tiles": row["total_tiles"],
                "hybrid_decision_source": row["hybrid_decision_source"],
                "original_status": row["changed_decision_conversion_status"],
                "supplemental_proofs": new_proofs,
                "combined_conversion_status": classify(
                    new_proofs["control_child"], new_proofs["hybrid_child"]
                ),
            }
        )
        print(json.dumps(supplemental_rows[-1]), flush=True)
    # Recompute combined changed-row conversion statuses across all 18 rows.
    combined_counts = Counter()
    combined_rows = []
    for row in rows:
        key = (row["seed"], row["game_index"], row["turn_index"])
        proofs = updated.get(key, row["changed_decision_child_proofs"])
        status = classify(proofs["control_child"], proofs["hybrid_child"])
        combined_counts[status] += 1
        if key in updated:
            combined_rows.append(
                {
                    "seed": key[0],
                    "game_index": key[1],
                    "turn_index": key[2],
                    "total_tiles": row["total_tiles"],
                    "hybrid_decision_source": row["hybrid_decision_source"],
                    "original_status": row["changed_decision_conversion_status"],
                    "combined_status": status,
                    "control_child": proofs["control_child"],
                    "hybrid_child": proofs["hybrid_child"],
                }
            )
    artifact = {
        "schema": "mitsake-win-cert-11-14-scope-supplement/v1",
        "stage": "exploration_mechanism_development",
        "claim_scope": "bounded_public_archived_state_proof_supplement_no_new_games",
        "base_artifact": BASE.relative_to(ROOT).as_posix(),
        "engine_revision": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
        ).strip(),
        "config": {
            "proof_budget_ms_per_unresolved_child": args.proof_budget_ms,
            "proof_time_cap_s": args.proof_time_cap_s,
        },
        "summary": {
            "original_unresolved_changed_rows": len(targets),
            "supplemental_rows": len(supplemental_rows),
            "supplemental_proof_time_s": round(proof_time, 1),
            "supplemental_total_wall_s": round(time.perf_counter() - started, 1),
            "newly_complete_children": sum(
                1
                for r in supplemental_rows
                for arm in ("control_child", "hybrid_child")
                if r["supplemental_proofs"][arm].get("supplemental_attempt")
                and r["supplemental_proofs"][arm].get("complete")
            ),
            "combined_changed_conversion_counts": dict(combined_counts),
            "combined_unresolved_changed_rows": combined_counts.get("unresolved_proof", 0),
            "proven_conversion_rows": [
                r for r in combined_rows
                if r["combined_status"] in ("proven_nonwin_to_win", "proven_loss_to_draw")
            ],
            "note": "Child proofs are optimal-reply state guarantees, not later game execution.",
        },
        "rows": supplemental_rows,
        "combined_changed_rows": combined_rows,
    }
    OUT.write_text(json.dumps(artifact, indent=2), encoding="utf-8")
    print(json.dumps({"written": str(OUT), "summary": artifact["summary"]}, indent=2))


if __name__ == "__main__":
    main()
