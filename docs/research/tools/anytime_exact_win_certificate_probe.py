"""Bounded win-certificate probe for the five archived bag-empty crossings.

Exploration/development only: no official seeds, new panel, default change,
or strength claim. For each crossing in the archived first-eligible diagnostic,
reconstruct the public state, reproduce the timed exact-spread result and its
action, apply that action to the actual opponent-to-move child, and verify the
child with the distinct legacy threshold/outcome proof path. Also test the
legacy outcome root solver directly at the same 1,800 ms budget and verify its
returned action with the fast exact child path.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import subprocess
import sys
import time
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
    native_prove_endgame_outcome_bounded,
    native_solve_endgame_outcome_bounded,
    native_solve_exact_fast_bounded,
)

EXPERIMENTS = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
SOURCE_ARTIFACT = (
    ROOT
    / "docs"
    / "research"
    / "discovery"
    / "ANYTIME_EXACT_WDL_FIRST_ELIGIBLE_2026-12-27.json"
)
DEFAULT_OUT = (
    ROOT
    / "docs"
    / "research"
    / "discovery"
    / "ANYTIME_EXACT_WIN_CERTIFICATE_2026-12-27.json"
)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def engine_revision() -> str:
    try:
        return subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
        ).strip()
    except Exception:
        return "unknown"


def move_key(move: Move | None):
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


def json_key(key):
    if key is None:
        return None
    return [
        list(item) if isinstance(item, tuple) else item
        for item in key
    ]


def move_payload(move: Move | None) -> dict | None:
    if move is None:
        return None
    return {
        "kind": move.kind,
        "score": int(getattr(move, "score", 0) or 0),
        "is_pass": bool(move.kind == "pass"),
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


def solve_fast(game, *, root_player, budget_ms):
    started = time.perf_counter()
    result, complete, elapsed_ms = native_solve_exact_fast_bounded(
        game,
        time_budget_ms=budget_ms,
        root_player=root_player,
        max_rack_tiles=14,
        preserve_completed_root_action=False,
        root_order=0,
    )
    return {
        "result": result,
        "complete": bool(complete),
        "elapsed_ms": round(float(elapsed_ms), 1),
        "wall_ms": round((time.perf_counter() - started) * 1000.0, 1),
    }


def apply_action_and_check(game, action, root_player, root_margin):
    child = copy.deepcopy(game, {id(game.lexicon): game.lexicon})
    actual = action if action is not None else pass_move()
    child.apply(actual)
    child_margin = int(child.scores[root_player] - child.scores[1 - root_player])
    action_score = int(getattr(actual, "score", 0) or 0)
    return {
        "child": child,
        "actual": actual,
        "payload": {
            "action_applied": True,
            "action_kind": actual.kind,
            "action_score": action_score,
            "action_is_pass": bool(actual.kind == "pass"),
            "child_turn": int(child.turn),
            "child_turn_switched": bool(child.turn != root_player),
            "child_is_opponent_to_move": bool(
                (not child.over) and child.turn != root_player
            ),
            "root_player": int(root_player),
            "root_current_margin": int(root_margin),
            "child_margin_search_perspective": child_margin,
            "margin_equals_root_plus_action_score": bool(
                child_margin == root_margin + action_score
            ),
            "action_score_accounting_delta": int(
                child_margin - (root_margin + action_score)
            ),
            "child_bag_count": len(child.bag),
            "child_over": bool(child.over),
            "child_terminal_win_sign": (
                int(child_margin > 0) - int(child_margin < 0)
                if child.over
                else None
            ),
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--candidate-budget-ms", type=int, default=1800)
    parser.add_argument("--reference-budget-ms", type=int, default=4000)
    parser.add_argument("--proof-budget-ms", type=int, default=1800)
    parser.add_argument("--proof-reference-ms", type=int, default=12000)
    parser.add_argument("--child-fast-budget-ms", type=int, default=4000)
    parser.add_argument("--child-fast-reference-ms", type=int, default=12000)
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    args = parser.parse_args()

    lex = get_cached_lexicon(default_lexicon_path())
    _ensure_trie(lex)
    art = json.loads(SOURCE_ARTIFACT.read_text(encoding="utf-8"))
    crossings = [row for row in art["rows"] if row.get("minimax_crossing")]
    if len(crossings) != 5:
        raise RuntimeError(f"expected 5 archived crossings, found {len(crossings)}")
    wanted = {
        (row["source"], int(row["seed"]), int(row["game_index"]), int(row["turn_index"]))
        for row in crossings
    }
    records = {}
    input_files = {SOURCE_ARTIFACT.relative_to(ROOT).as_posix(): sha256(SOURCE_ARTIFACT)}
    for source in sorted({row["source"] for row in crossings}):
        path = EXPERIMENTS / source
        input_files[path.relative_to(ROOT).as_posix()] = sha256(path)
        with path.open(encoding="utf-8-sig") as f:
            for line in f:
                raw = json.loads(line)
                key = (
                    source,
                    int(raw["seed"]),
                    int(raw["game_index"]),
                    int(raw["turn_index"]),
                )
                if key in wanted and raw.get("agent_id") == "search":
                    records[key] = raw

    out_rows = []
    for row in crossings:
        key = (
            row["source"],
            int(row["seed"]),
            int(row["game_index"]),
            int(row["turn_index"]),
        )
        if key not in records:
            raise RuntimeError(f"missing archived decision record {key}")
        raw = records[key]
        pv = raw["public_view_before"]
        if int(pv["bag_count"]) != 0:
            raise RuntimeError(f"non-empty bag for {key}")
        view = deserialize_view(pv, lex)
        game = game_from_public_view(view)
        root_player = int(view.player)
        root_margin = int(
            game.scores[root_player] - game.scores[1 - root_player]
        )
        if raw.get("spread_search_before") is not None:
            if int(raw["spread_search_before"]) != root_margin:
                raise RuntimeError(f"margin perspective mismatch for {key}")
        print(
            json.dumps(
                {
                    "state": key,
                    "tiles": len(pv["rack"]) + int(pv["opponent_rack_size"]),
                    "root_player": root_player,
                    "root_margin": root_margin,
                    "recorded_opt_diff": row.get("optimal_minimax_diff"),
                }
            ),
            flush=True,
        )
        record = {
            "source": row["source"],
            "seed": int(row["seed"]),
            "game_index": int(row["game_index"]),
            "turn_index": int(row["turn_index"]),
            "total_tiles": len(pv["rack"]) + int(pv["opponent_rack_size"]),
            "root_player": root_player,
            "root_turn": int(game.turn),
            "root_current_margin": root_margin,
            "recorded_spread_search_before": raw.get("spread_search_before"),
            "recorded_opt_diff": row.get("optimal_minimax_diff"),
            "recorded_champion_diff": row.get("champion_diff"),
            "recorded_champion_outcome": row.get("archived_outcome"),
        }
        if row.get("optimal_minimax_diff") != 1 and row.get("optimal_minimax_diff") is not None:
            # Still verify exact equality below for all found references.
            pass

        # Timed exact-spread run at the realistic candidate budget.
        timed = solve_fast(
            game, root_player=root_player, budget_ms=args.candidate_budget_ms
        )
        timed_move = timed["result"].move
        record["timed_exact_spread"] = {
            "budget_ms": args.candidate_budget_ms,
            "complete": timed["complete"],
            "score_diff": int(timed["result"].score_diff) if timed["complete"] else None,
            "nodes": int(timed["result"].nodes),
            "elapsed_ms": timed["elapsed_ms"],
            "wall_ms": timed["wall_ms"],
            "returned_move": move_payload(timed_move),
            "returned_move_is_pass": bool(timed_move is not None and timed_move.kind == "pass"),
            "returned_move_is_certified": bool(timed["complete"]),
            "incomplete_fallback_move_present": bool(
                (not timed["complete"]) and timed_move is not None
            ),
        }

        # Fast reference exact optimal value/action.
        reference = solve_fast(
            game, root_player=root_player, budget_ms=args.reference_budget_ms
        )
        ref_result = reference["result"]
        fast_move = ref_result.move
        if not reference["complete"]:
            record["fast_reference_unresolved"] = True
            out_rows.append(record)
            continue
        fast_diff = int(ref_result.score_diff)
        if fast_diff <= 0:
            raise RuntimeError(f"fast reference did not certify win for {key}: {fast_diff}")
        if row.get("optimal_minimax_diff") is not None and fast_diff != int(row["optimal_minimax_diff"]):
            raise RuntimeError(
                f"fast reference disagrees with archived opt_diff for {key}: "
                f"{fast_diff} vs {row['optimal_minimax_diff']}"
            )
        record["fast_reference"] = {
            "budget_ms": args.reference_budget_ms,
            "complete": True,
            "score_diff": fast_diff,
            "nodes": int(ref_result.nodes),
            "elapsed_ms": reference["elapsed_ms"],
            "wall_ms": reference["wall_ms"],
            "winning_action": move_payload(fast_move),
            "winning_action_is_pass": bool(fast_move.kind == "pass"),
            "matches_recorded_opt": bool(
                row.get("optimal_minimax_diff") is None
                or fast_diff == int(row["optimal_minimax_diff"])
            ),
        }

        # Verify the fast winning action on the actual opponent-to-move child.
        fast_child = apply_action_and_check(
            game, fast_move, root_player, root_margin
        )
        fast_child_record = fast_child["payload"]
        record["fast_child"] = fast_child_record
        if fast_child["child"].over:
            fast_child_record["win_verified"] = bool(
                fast_child_record["child_terminal_win_sign"] == 1
            )
            fast_child_record["verification_path"] = "terminal_score_after_action"
        else:
            cat, nodes, complete, elapsed_ms = native_prove_endgame_outcome_bounded(
                fast_child["child"],
                root_player=root_player,
                time_budget_ms=args.proof_budget_ms,
                max_rack_tiles=14,
            )
            proof = {
                "path": "legacy_prove_outcome_value_bounded",
                "root_player_for_proof": root_player,
                "child_turn_at_proof": int(fast_child["child"].turn),
                "budget_ms": args.proof_budget_ms,
                "category": cat,
                "complete": bool(complete),
                "nodes": int(nodes),
                "elapsed_ms": round(float(elapsed_ms), 1),
            }
            if not complete:
                cat2, nodes2, complete2, elapsed2 = native_prove_endgame_outcome_bounded(
                    fast_child["child"],
                    root_player=root_player,
                    time_budget_ms=args.proof_reference_ms,
                    max_rack_tiles=14,
                )
                proof["reference_fallback"] = {
                    "budget_ms": args.proof_reference_ms,
                    "category": cat2,
                    "complete": bool(complete2),
                    "nodes": int(nodes2),
                    "elapsed_ms": round(float(elapsed2), 1),
                }
                cat, complete = cat2, complete2
            proof["win_verified"] = bool(complete and cat == 1)
            fast_child_record["proof_by_legacy_threshold"] = proof
            fast_child_record["win_verified"] = proof["win_verified"]
            fast_child_record["verification_path"] = proof["path"]

        # Legacy threshold/outcome root solver at the same realistic budget.
        started = time.perf_counter()
        (
            legacy_category,
            legacy_move,
            legacy_complete,
            legacy_nodes,
            legacy_elapsed_ms,
        ) = native_solve_endgame_outcome_bounded(
            game,
            root_player=root_player,
            time_budget_ms=args.candidate_budget_ms,
            max_rack_tiles=14,
        )
        legacy_wall_ms = (time.perf_counter() - started) * 1000.0
        legacy_record = {
            "budget_ms": args.candidate_budget_ms,
            "category": legacy_category,
            "complete": bool(legacy_complete),
            "nodes": int(legacy_nodes),
            "elapsed_ms": round(float(legacy_elapsed_ms), 1),
            "wall_ms": round(float(legacy_wall_ms), 1),
            "move": move_payload(legacy_move),
            "move_is_pass": bool(legacy_move is not None and legacy_move.kind == "pass"),
            "matches_fast_winning_action": bool(
                move_key(legacy_move) == move_key(fast_move)
            ),
            "certifies_win": bool(legacy_complete and legacy_category == 1),
        }
        record["legacy_outcome_root"] = legacy_record
        if legacy_record["certifies_win"]:
            legacy_child = apply_action_and_check(
                game, legacy_move, root_player, root_margin
            )
            legacy_child_record = legacy_child["payload"]
            record["legacy_action_child"] = legacy_child_record
            if legacy_child["child"].over:
                legacy_child_record["win_verified"] = bool(
                    legacy_child_record["child_terminal_win_sign"] == 1
                )
                legacy_child_record["verification_path"] = "terminal_score_after_action"
            else:
                fast_check = solve_fast(
                    legacy_child["child"],
                    root_player=root_player,
                    budget_ms=args.child_fast_budget_ms,
                )
                verify = {
                    "path": "fast_exact_child_solver",
                    "budget_ms": args.child_fast_budget_ms,
                    "complete": fast_check["complete"],
                    "score_diff": (
                        int(fast_check["result"].score_diff)
                        if fast_check["complete"]
                        else None
                    ),
                    "nodes": int(fast_check["result"].nodes),
                    "elapsed_ms": fast_check["elapsed_ms"],
                    "wall_ms": fast_check["wall_ms"],
                }
                if not fast_check["complete"]:
                    ref_check = solve_fast(
                        legacy_child["child"],
                        root_player=root_player,
                        budget_ms=args.child_fast_reference_ms,
                    )
                    verify["reference_fallback"] = {
                        "budget_ms": args.child_fast_reference_ms,
                        "complete": ref_check["complete"],
                        "score_diff": (
                            int(ref_check["result"].score_diff)
                            if ref_check["complete"]
                            else None
                        ),
                        "nodes": int(ref_check["result"].nodes),
                        "elapsed_ms": ref_check["elapsed_ms"],
                        "wall_ms": ref_check["wall_ms"],
                    }
                    if ref_check["complete"]:
                        verify["complete"] = True
                        verify["score_diff"] = int(ref_check["result"].score_diff)
                verify["win_verified"] = bool(
                    verify["complete"] and (verify["score_diff"] or 0) > 0
                )
                legacy_child_record["proof_by_fast_exact"] = verify
                legacy_child_record["win_verified"] = verify["win_verified"]
                legacy_child_record["verification_path"] = verify["path"]
        out_rows.append(record)
        print(
            json.dumps(
                {
                    "done": key,
                    "fast_diff": fast_diff,
                    "fast_child_win": fast_child_record["win_verified"],
                    "legacy_complete": legacy_complete,
                    "legacy_category": legacy_category,
                    "legacy_elapsed_ms": legacy_record["elapsed_ms"],
                    "legacy_matches_action": legacy_record["matches_fast_winning_action"],
                    "legacy_child_win": (
                        record.get("legacy_action_child", {}).get("win_verified")
                    ),
                }
            ),
            flush=True,
        )

    all_rows_verified = all(
        row.get("fast_child", {}).get("win_verified")
        and row.get("legacy_outcome_root", {}).get("certifies_win")
        and row.get("legacy_action_child", {}).get("win_verified")
        for row in out_rows
    )
    summary = {
        "crossings_tested": len(out_rows),
        "fast_reference_winning_actions_verified_on_actual_child": sum(
            1 for row in out_rows if row.get("fast_child", {}).get("win_verified")
        ),
        "legacy_outcome_root_win_certificates_at_realistic_budget": sum(
            1
            for row in out_rows
            if row.get("legacy_outcome_root", {}).get("certifies_win")
        ),
        "legacy_action_verified_on_actual_child": sum(
            1 for row in out_rows if row.get("legacy_action_child", {}).get("win_verified")
        ),
        "legacy_action_matches_fast_action": sum(
            1
            for row in out_rows
            if row.get("legacy_outcome_root", {}).get("matches_fast_winning_action")
        ),
        "timed_exact_spread_complete_at_candidate_budget": sum(
            1 for row in out_rows if row.get("timed_exact_spread", {}).get("complete")
        ),
        "legacy_root_elapsed_ms": [
            row.get("legacy_outcome_root", {}).get("elapsed_ms") for row in out_rows
        ],
        "legacy_root_wall_ms": [
            row.get("legacy_outcome_root", {}).get("wall_ms") for row in out_rows
        ],
        "legacy_root_max_elapsed_ms": max(
            row.get("legacy_outcome_root", {}).get("elapsed_ms", 0.0)
            for row in out_rows
        ),
        "legacy_root_max_wall_ms": max(
            row.get("legacy_outcome_root", {}).get("wall_ms", 0.0)
            for row in out_rows
        ),
        "terminal_actions": sum(
            1 for row in out_rows if row.get("fast_child", {}).get("child_over")
        ),
        "all_winning_actions_are_plays": all(
            row.get("fast_reference", {}).get("winning_action_is_pass") is False
            and row.get("legacy_outcome_root", {}).get("move_is_pass") is False
            for row in out_rows
        ),
        "fast_child_legacy_proof_elapsed_ms": [
            row.get("fast_child", {})
            .get("proof_by_legacy_threshold", {})
            .get("elapsed_ms")
            for row in out_rows
        ],
        "all_actions_verified": bool(all_rows_verified),
        "official_seeds_used": False,
        "new_match_panel": False,
        "strength_inference_permitted": False,
    }
    artifact = {
        "schema": "mitsake-anytime-exact-win-certificate-probe/v1",
        "stage": "exploration_mechanism_development",
        "claim_scope": "bounded_local_public_archived_crossing_certificate_probe_no_official_seeds_no_panel",
        "engine_revision": engine_revision(),
        "source_artifact": SOURCE_ARTIFACT.relative_to(ROOT).as_posix(),
        "input_provenance": input_files,
        "config": {
            "candidate_budget_ms": args.candidate_budget_ms,
            "reference_budget_ms": args.reference_budget_ms,
            "proof_budget_ms": args.proof_budget_ms,
            "proof_reference_ms": args.proof_reference_ms,
            "child_fast_budget_ms": args.child_fast_budget_ms,
            "child_fast_reference_ms": args.child_fast_reference_ms,
            "max_rack_tiles": 14,
            "score_perspective": (
                "root search player; solver score_diff includes current game margin; "
                "child proofs pass root_player=root search player while child turn is opponent"
            ),
        },
        "summary": summary,
        "rows": out_rows,
    }
    args.out.write_text(json.dumps(artifact, indent=2), encoding="utf-8")
    print(json.dumps({"written": str(args.out), "summary": summary}, indent=2), flush=True)


if __name__ == "__main__":
    main()
