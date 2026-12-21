"""Audit exact bag-empty move misses beyond Mitsake's current exact threshold."""
from __future__ import annotations

import copy
import hashlib
import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))
sys.path.insert(0, str(ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"))

import M1127_static_exchange_opportunity_diagnostic as view_codec
from scrabble_engine.agents import SearchAgent
from scrabble_engine.endgame import game_from_public_view
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.native_bridge import (
    _ensure_trie,
    native_solve_exact_bounded,
)

EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
FREEZE = EXP / "M1267_bagempty_exact_score_freeze.json"
OUTPUT = EXP / "M1267_bagempty_exact_score_screen.json"
PROGRESS = EXP / "M1267_bagempty_exact_score_progress.jsonl"
CHOICE_SEED = 126701021
SOLVER_SEED = 126701121
SOLVER_BUDGET_MS = 1980


def sha(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def collect(path: Path, cluster: int, game_index: int) -> list[dict]:
    rows, pending = [], None
    with path.open(encoding="utf-8") as stream:
        for line_number, line in enumerate(stream, start=1):
            event = json.loads(line)
            if event.get("engine") == "Mitsake" and event.get("event") == "decision_start":
                pending = (event.get("view"), line_number)
            elif event.get("engine") == "Mitsake" and event.get("event") == "decision_complete" and pending:
                view, start_line = pending
                if (view and int(view.get("bag_count", -1)) == 0
                        and 7 <= len(view.get("rack", [])) + int(view.get("opponent_rack_size", 0)) <= 10
                        and event.get("action", {}).get("kind") == "play"):
                    rows.append({"cluster": cluster, "game_index": game_index,
                                 "line_number": start_line, "public_view": view})
                pending = None
    return rows


def freeze() -> int:
    if FREEZE.exists():
        raise SystemExit(f"refusing to overwrite {FREEZE}")
    contexts, hashes = [], {}
    for cluster in range(1, 41):
        for game_index in range(2):
            trace = EXP / f"M1126_control_cluster{cluster:02d}_game{game_index}.trace.jsonl"
            rows = collect(trace, cluster, game_index)
            if rows:
                rel = str(trace.relative_to(ROOT)).replace("\\", "/")
                contexts.extend(rows)
                hashes[rel] = sha(trace)
    if len(contexts) != 40:
        raise RuntimeError(f"eligible state count differs from frozen census: {len(contexts)}")
    payload = {"experiment": "M1267", "stage": "frozen_bagempty_public_states",
               "eligible_states": 40, "clusters": len({x["cluster"] for x in contexts}),
               "contexts": contexts, "source_trace_sha256": hashes}
    with FREEZE.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(payload, stream, indent=2, allow_nan=False)
        stream.write("\n")
    print(json.dumps({"freeze": str(FREEZE), "contexts": len(contexts),
                      "clusters": payload["clusters"]}))
    return 0


def action_key(move) -> tuple:
    return (move.kind, tuple(sorted((p.row, p.col, p.letter, bool(p.is_blank))
                                   for p in move.placements),), tuple(move.exchange))


def category(score_diff: int) -> int:
    return 1 if score_diff > 0 else 0 if score_diff == 0 else -1


def exact_call(game, root_player: int, seed: int) -> dict:
    game.rng = __import__("random").Random(seed)
    started = time.perf_counter()
    result, complete, native_ms = native_solve_exact_bounded(
        game, time_budget_ms=SOLVER_BUDGET_MS, root_player=root_player,
        max_rack_tiles=10, preserve_completed_root_action=False,
    )
    host_ms = (time.perf_counter() - started) * 1000.0
    return {"complete": bool(complete), "score_diff": int(result.score_diff),
            "category": category(int(result.score_diff)), "nodes": int(result.nodes),
            "native_ms": float(native_ms), "host_ms": host_ms,
            "move": result.move}


def evaluate() -> int:
    if OUTPUT.exists() or PROGRESS.exists():
        raise SystemExit("refusing to overwrite M1267 output or progress")
    frozen = json.loads(FREEZE.read_text(encoding="utf-8"))
    hashes = {name: sha(ROOT / name) for name in frozen["source_trace_sha256"]}
    if hashes != frozen["source_trace_sha256"]:
        raise RuntimeError("M1267 source trace hash mismatch")
    os.environ["MITSAKE_SEARCH_PARALLEL_WORKERS"] = "4"
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    _ensure_trie(lexicon)
    rows = []
    for context in frozen["contexts"]:
        view = view_codec.parse_view(context["public_view"], lexicon)
        if view.bag_count != 0 or len(view.rack) + view.opponent_rack_size not in range(7, 11):
            raise RuntimeError("frozen state is outside the exact-score audit cohort")
        state = game_from_public_view(view)
        state.assert_tile_invariant()
        baseline = SearchAgent(
            seed=CHOICE_SEED ^ (context["cluster"] << 8) ^ context["game_index"],
            candidates=6, trials=4, rollout_depth=1, exact_endgame=True,
            exact_endgame_tile_threshold=6, candidate_pool="equity",
            reject_score_sacrifice_override=True,
            rollout_depth_ms_cap=2000.0, total_decision_deadline_ms=2000.0,
            search_decision_deadline_reserve_ms=20.0,
        )
        if not baseline._rust_rollout_eligible():
            raise RuntimeError("native current 6x4 baseline unavailable")
        current_move = baseline.choose(view)
        stats = baseline.last_stats
        if (current_move.kind != "play" or stats is None
                or not 4 <= stats.completed_trials <= 24 or stats.completed_trials % 4):
            raise RuntimeError("current 6x4 baseline incomplete or returned non-play")

        root_call = exact_call(copy.deepcopy(state), view.player,
                               SOLVER_SEED ^ (context["cluster"] << 8) ^ context["game_index"])
        played_state = copy.deepcopy(state)
        played_state.apply(current_move)
        played_state.assert_tile_invariant()
        played_call = exact_call(played_state, view.player,
                                 SOLVER_SEED ^ 0x1267 ^ (context["cluster"] << 8) ^ context["game_index"])
        played_call.pop("move")
        exact_move = root_call.pop("move")
        if root_call["complete"] and exact_move is None:
            raise RuntimeError("completed exact root call omitted its move")
        row = {
            "cluster": context["cluster"], "game_index": context["game_index"],
            "line_number": context["line_number"],
            "combined_rack_tiles": len(view.rack) + view.opponent_rack_size,
            "baseline_completed_trials": stats.completed_trials,
            "current_action": action_key(current_move),
            "exact_root_action": action_key(exact_move) if exact_move is not None else None,
            "action_changed": exact_move is not None and action_key(exact_move) != action_key(current_move),
            "root_solve": root_call,
            "current_action_continuation": played_call,
            "confirmed_wdl_miss": bool(
                root_call["complete"] and played_call["complete"]
                and played_call["category"] < root_call["category"]
            ),
            "wdl_category_delta": (
                root_call["category"] - played_call["category"]
                if root_call["complete"] and played_call["complete"] else None
            ),
            "exact_spread_delta": (
                root_call["score_diff"] - played_call["score_diff"]
                if root_call["complete"] and played_call["complete"] else None
            ),
        }
        rows.append(row)
        with PROGRESS.open("a", encoding="utf-8", newline="\n") as stream:
            stream.write(json.dumps({k: v for k, v in row.items()
                                     if k not in ("current_action", "exact_root_action")},
                                    sort_keys=True) + "\n")
        print(f"cluster={context['cluster']} tiles={row['combined_rack_tiles']} "
              f"root_complete={root_call['complete']} played_complete={played_call['complete']}",
              flush=True)

    paired = [r for r in rows if r["root_solve"]["complete"]
              and r["current_action_continuation"]["complete"]]
    misses = sum(r["confirmed_wdl_miss"] for r in paired)
    completed_root = sum(r["root_solve"]["complete"] for r in rows)
    complete_action = sum(r["current_action_continuation"]["complete"] for r in rows)
    payload = {
        "experiment": "M1267", "stage": "bagempty_exact_score_development_screen",
        "strength_inference_permitted": False,
        "preregistration": "M1267_bagempty_exact_score_screen_preregistration.md",
        "freeze": "M1267_bagempty_exact_score_freeze.json",
        "source_trace_sha256": hashes,
        "seeds": {"baseline_choice": CHOICE_SEED, "solver": SOLVER_SEED},
        "config": {"positions": len(rows), "candidate_roots": 6,
                   "solver_max_rack_tiles": 10, "native_budget_ms_per_call": SOLVER_BUDGET_MS},
        "metrics": {
            "positions": len(rows), "root_proofs_complete": completed_root,
            "current_action_proofs_complete": complete_action,
            "paired_exact_positions": len(paired),
            "confirmed_wdl_misses": misses,
            "action_changed_when_root_proof_complete": sum(
                bool(r["action_changed"]) for r in rows if r["root_solve"]["complete"]),
            "mean_exact_spread_delta_on_paired": (
                sum(r["exact_spread_delta"] for r in paired) / len(paired) if paired else None),
            "root_native_ms_median": (sorted(r["root_solve"]["native_ms"] for r in rows)[len(rows)//2]),
            "root_host_ms_max": max(r["root_solve"]["host_ms"] for r in rows),
            "action_host_ms_max": max(r["current_action_continuation"]["host_ms"] for r in rows),
            "all_positions_complete": len(rows) == 40,
            "followup_gate": misses >= 3 and len(paired) >= 8,
        },
        "rows": rows,
    }
    with OUTPUT.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(payload, stream, indent=2, allow_nan=False)
        stream.write("\n")
    print(json.dumps({"output": str(OUTPUT), "metrics": payload["metrics"]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(freeze() if sys.argv[1:] == ["--freeze"] else evaluate())
