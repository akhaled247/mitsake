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

import m1290_bag_empty_actual_action_exact_audit as base
from scrabble_engine.endgame import game_from_public_view
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_plays
from scrabble_engine.native_bridge import _ensure_trie, native_solve_exact_bounded

EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
SOURCE = base.SOURCE
PREREG = EXP / "M1291_bag_empty_terminal_safe_exact_rerun_preregistration.md"
FREEZE = EXP / "M1291_bag_empty_terminal_safe_exact_rerun_freeze.json"
OUTPUT = EXP / "M1291_bag_empty_terminal_safe_exact_rerun.json"
PROGRESS = EXP / "M1291_bag_empty_terminal_safe_exact_rerun_progress.jsonl"
BUDGET_MS = 1980.0
SEED = 129101121


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def freeze() -> int:
    if FREEZE.exists():
        raise SystemExit(f"refusing overwrite {FREEZE}")
    lexicon_path = default_lexicon_path()
    contexts = base.collect()
    payload = {"experiment": "M1291", "status": "FROZEN_PUBLIC_BAG_EMPTY_COHORT",
               "source_sha256": sha(SOURCE), "preregistration_sha256": sha(PREREG),
               "runner_sha256": sha(Path(__file__)), "prior_invalid_result_sha256": sha(
                   EXP / "M1290_bag_empty_actual_action_exact_audit.json"),
               "lexicon_path": str(lexicon_path), "lexicon_sha256": sha(lexicon_path),
               "contexts": contexts, "views": 50, "clusters": 35,
               "selection": "all eligible public SearchAgent plays, sorted cluster/game/turn; no outcomes"}
    with FREEZE.open("x", encoding="utf-8", newline="\n") as f:
        json.dump(payload, f, indent=2, allow_nan=False); f.write("\n")
    print(json.dumps({k: payload[k] for k in ("views", "clusters", "source_sha256", "lexicon_sha256")}, indent=2))
    return 0


def category(score_diff: int) -> int:
    return 1 if score_diff > 0 else 0 if score_diff == 0 else -1


def action_key(move) -> list:
    return [move.kind, sorted([[p.row, p.col, p.letter, bool(p.is_blank)] for p in move.placements]),
            list(move.exchange)]


def exact_call(game, root_player: int, seed: int) -> dict:
    if game.over:
        score = int(game.scores[root_player] - game.scores[1 - root_player])
        return {"complete": True, "direct_terminal": True, "score_diff": score,
                "category": category(score), "nodes": 0, "native_ms": 0.0, "host_ms": 0.0, "move": None}
    game.rng = __import__("random").Random(seed)
    started = time.perf_counter()
    result, complete, native_ms = native_solve_exact_bounded(
        game, time_budget_ms=BUDGET_MS, root_player=root_player,
        max_rack_tiles=10, preserve_completed_root_action=False,
    )
    return {"complete": bool(complete), "direct_terminal": False,
            "score_diff": int(result.score_diff), "category": category(int(result.score_diff)),
            "nodes": int(result.nodes), "native_ms": float(native_ms),
            "host_ms": float((time.perf_counter() - started) * 1000),
            "move": action_key(result.move) if result.move is not None else None}


def run() -> int:
    if not FREEZE.is_file() or OUTPUT.exists() or PROGRESS.exists():
        raise SystemExit("M1291 freeze missing or output/progress already exists")
    frozen = json.loads(FREEZE.read_text(encoding="utf-8-sig"))
    if sha(FREEZE.parent / "M1291_bag_empty_terminal_safe_exact_rerun_preregistration.md") != frozen["preregistration_sha256"]:
        raise RuntimeError("M1291 preregistration hash mismatch")
    if sha(SOURCE) != frozen["source_sha256"] or sha(Path(__file__)) != frozen["runner_sha256"]:
        raise RuntimeError("M1291 source/runner hash mismatch")
    lexicon_path = default_lexicon_path()
    if sha(lexicon_path) != frozen["lexicon_sha256"]:
        raise RuntimeError("M1291 lexicon hash mismatch")
    os.environ["MITSAKE_SEARCH_PARALLEL_WORKERS"] = "4"
    lexicon = get_cached_lexicon(str(lexicon_path)); _ensure_trie(lexicon)
    binary = Path(__import__("scrabble_native").__file__).resolve()
    rows = []
    for i, ctx in enumerate(frozen["contexts"]):
        view = base.codec.codec.parse_view(ctx["public_view"], lexicon)
        if view.bag_count != 0 or len(view.rack) + int(view.opponent_rack_size) != ctx["combined_rack_tiles"]:
            raise RuntimeError("M1291 rack census changed")
        legal = generate_plays(view.board, view.rack, view.lexicon)
        actual_id = base.codec.root_key(ctx["recorded_move"])
        moves = {base.codec.root_key(m): m for m in legal}
        if actual_id not in moves:
            raise RuntimeError(f"M1291 recorded action illegal at index {i}")
        game = game_from_public_view(view); game.assert_tile_invariant()
        root_seed = SEED ^ (int(ctx["cluster"]) << 8) ^ i
        root = exact_call(copy.deepcopy(game), view.player, root_seed)
        actual_game = copy.deepcopy(game); actual_game.apply(moves[actual_id]); actual_game.assert_tile_invariant()
        actual = exact_call(actual_game, view.player, root_seed ^ 0x1291)
        paired = bool(root["complete"] and actual["complete"])
        miss = paired and actual["category"] < root["category"]
        record = {"index": i, "cluster": int(ctx["cluster"]), "game_index": int(ctx["game_index"]),
                  "turn_index": int(ctx["turn_index"]), "source_line": int(ctx["source_line"]),
                  "combined_rack_tiles": int(ctx["combined_rack_tiles"]), "actual_action_id": actual_id,
                  "exact_root": root, "actual_continuation": actual, "paired_complete": paired,
                  "confirmed_wdl_miss": bool(miss),
                  "exact_spread_loss": root["score_diff"] - actual["score_diff"] if paired else None}
        rows.append(record)
        progress = {k: v for k, v in record.items() if k not in ("actual_action_id", "exact_root", "actual_continuation")}
        progress.update(root_complete=root["complete"], continuation_complete=actual["complete"],
                        continuation_terminal=actual["direct_terminal"])
        with PROGRESS.open("a", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps(progress, sort_keys=True) + "\n")
        print(f"view={i+1}/50 cluster={ctx['cluster']} tiles={ctx['combined_rack_tiles']} "
              f"root={root['complete']} continuation={actual['complete']} terminal={actual['direct_terminal']} "
              f"miss={bool(miss)}", flush=True)
    paired_rows = [r for r in rows if r["paired_complete"]]
    misses = sum(r["confirmed_wdl_miss"] for r in paired_rows)
    payload = {"experiment": "M1291", "status": "COMPLETE_TERMINAL_SAFE_EXACT_RERUN",
               "freeze_sha256": sha(FREEZE), "source_sha256": frozen["source_sha256"],
               "preregistration_sha256": frozen["preregistration_sha256"],
               "runner_sha256": sha(Path(__file__)), "native_binary_path": str(binary),
               "native_binary_sha256": sha(binary), "prior_invalid_m1290_sha256": frozen["prior_invalid_result_sha256"],
               "views": len(rows), "clusters": len({r["cluster"] for r in rows}),
               "paired_complete": len(paired_rows), "root_complete": sum(r["exact_root"]["complete"] for r in rows),
               "continuation_complete": sum(r["actual_continuation"]["complete"] for r in rows),
               "direct_terminal_continuations": sum(r["actual_continuation"]["direct_terminal"] for r in rows),
               "confirmed_wdl_misses": misses,
               "mean_exact_spread_loss_on_paired": (sum(r["exact_spread_loss"] for r in paired_rows) / len(paired_rows)
                                                       if paired_rows else None),
               "followup_gate": misses >= 3 and len(paired_rows) >= 8,
               "solver_budget_ms_per_call": BUDGET_MS, "max_rack_tiles": 10, "seed_namespace": SEED,
               "rows": rows}
    with OUTPUT.open("x", encoding="utf-8", newline="\n") as f:
        json.dump(payload, f, indent=2, allow_nan=False); f.write("\n")
    print(json.dumps({k: payload[k] for k in ("views", "clusters", "paired_complete", "root_complete",
                                               "continuation_complete", "direct_terminal_continuations",
                                               "confirmed_wdl_misses", "mean_exact_spread_loss_on_paired",
                                               "followup_gate")}, indent=2))
    return 0


def main() -> int:
    import argparse
    parser = argparse.ArgumentParser(); parser.add_argument("--freeze", action="store_true"); parser.add_argument("--run", action="store_true")
    a = parser.parse_args()
    if a.freeze == a.run:
        raise SystemExit("choose exactly one of --freeze or --run")
    return freeze() if a.freeze else run()


if __name__ == "__main__":
    raise SystemExit(main())
