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

import m1286_audited_game_loss_decision_diagnostic as codec
from scrabble_engine.endgame import game_from_public_view
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_plays
from scrabble_engine.native_bridge import _ensure_trie, native_solve_exact_bounded

EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
SOURCE = EXP / "M1284_panel_control_turns.jsonl"
PREREG = EXP / "M1290_bag_empty_actual_action_exact_audit_preregistration.md"
FREEZE = EXP / "M1290_bag_empty_actual_action_exact_audit_freeze.json"
OUTPUT = EXP / "M1290_bag_empty_actual_action_exact_audit.json"
PROGRESS = EXP / "M1290_bag_empty_actual_action_exact_audit_progress.jsonl"
BUDGET_MS = 1980.0


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def category(score_diff: int) -> int:
    return 1 if score_diff > 0 else 0 if score_diff == 0 else -1


def action_key(move) -> list:
    return [move.kind, sorted([[p.row, p.col, p.letter, bool(p.is_blank)] for p in move.placements]),
            list(move.exchange)]


def collect() -> list[dict]:
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    contexts = []
    with SOURCE.open(encoding="utf-8-sig") as stream:
        for line_no, line in enumerate(stream, 1):
            if not line.strip():
                continue
            row = json.loads(line)
            if (row.get("agent_id") != "search" or row.get("move_kind") != "play"
                    or int(row.get("bag_count_before", -1)) != 0):
                continue
            view = codec.codec.parse_view(row["public_view_before"], lexicon)
            combined = len(view.rack) + int(view.opponent_rack_size)
            if combined not in range(7, 11):
                continue
            contexts.append({"cluster": int(row["seed"]), "game_index": int(row["game_index"]),
                             "turn_index": int(row["turn_index"]), "source_line": line_no,
                             "combined_rack_tiles": combined,
                             "public_view": row["public_view_before"], "recorded_move": row["move_before"]})
    contexts.sort(key=lambda x: (x["cluster"], x["game_index"], x["turn_index"]))
    clusters = {x["cluster"] for x in contexts}
    if len(contexts) != 50 or len(clusters) != 35:
        raise RuntimeError(f"M1290 preregistered census mismatch: views={len(contexts)} clusters={len(clusters)}")
    return contexts


def freeze() -> int:
    if FREEZE.exists():
        raise SystemExit(f"refusing to overwrite {FREEZE}")
    lexicon_path = default_lexicon_path()
    payload = {"experiment": "M1290", "status": "FROZEN_PUBLIC_BAG_EMPTY_COHORT",
               "source_sha256": sha(SOURCE), "preregistration_sha256": sha(PREREG),
               "lexicon_path": str(lexicon_path), "lexicon_sha256": sha(lexicon_path),
               "contexts": collect(), "views": 50, "clusters": 35,
               "selection": "all eligible public search plays; sort (cluster, game, turn); no outcomes"}
    with FREEZE.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(payload, stream, indent=2, allow_nan=False)
        stream.write("\n")
    print(json.dumps({"freeze": str(FREEZE), "views": payload["views"], "clusters": payload["clusters"],
                      "source_sha256": payload["source_sha256"], "lexicon_sha256": payload["lexicon_sha256"]}, indent=2))
    return 0


def exact_call(game, root_player: int, seed: int) -> dict:
    game.rng = __import__("random").Random(seed)
    started = time.perf_counter()
    result, complete, native_ms = native_solve_exact_bounded(
        game, time_budget_ms=BUDGET_MS, root_player=root_player,
        max_rack_tiles=10, preserve_completed_root_action=False,
    )
    return {"complete": bool(complete), "score_diff": int(result.score_diff),
            "category": category(int(result.score_diff)), "nodes": int(result.nodes),
            "native_ms": float(native_ms), "host_ms": float((time.perf_counter() - started) * 1000.0),
            "move": action_key(result.move) if result.move is not None else None}


def run() -> int:
    if not FREEZE.is_file() or OUTPUT.exists() or PROGRESS.exists():
        raise SystemExit("M1290 freeze missing or output/progress already exists")
    frozen = json.loads(FREEZE.read_text(encoding="utf-8-sig"))
    if frozen["source_sha256"] != sha(SOURCE) or frozen["preregistration_sha256"] != sha(PREREG):
        raise RuntimeError("M1290 source/preregistration hash mismatch")
    lexicon_path = default_lexicon_path()
    if frozen["lexicon_sha256"] != sha(lexicon_path):
        raise RuntimeError("M1290 lexicon hash mismatch")
    os.environ["MITSAKE_SEARCH_PARALLEL_WORKERS"] = "4"
    lexicon = get_cached_lexicon(str(lexicon_path))
    _ensure_trie(lexicon)
    rows = []
    for i, context in enumerate(frozen["contexts"]):
        view = codec.codec.parse_view(context["public_view"], lexicon)
        if view.bag_count != 0 or len(view.rack) + int(view.opponent_rack_size) != context["combined_rack_tiles"]:
            raise RuntimeError("M1290 public state/reconstructed rack census mismatch")
        legal = generate_plays(view.board, view.rack, view.lexicon)
        actual_id = codec.root_key(context["recorded_move"])
        legal_by_id = {codec.root_key(move): move for move in legal}
        if actual_id not in legal_by_id:
            raise RuntimeError(f"M1290 actual recorded play is not legal: cluster={context['cluster']}")
        game = game_from_public_view(view)
        game.assert_tile_invariant()
        root_seed = 129001121 ^ (int(context["cluster"]) << 8) ^ i
        root = exact_call(copy.deepcopy(game), view.player, root_seed)
        played = copy.deepcopy(game)
        played.apply(legal_by_id[actual_id])
        played.assert_tile_invariant()
        continuation = exact_call(played, view.player, root_seed ^ 0x1290)
        if root["complete"] and root["move"] is None:
            raise RuntimeError("M1290 completed root solve omitted its exact move")
        paired = root["complete"] and continuation["complete"]
        miss = paired and continuation["category"] < root["category"]
        record = {"index": i, "cluster": int(context["cluster"]), "game_index": int(context["game_index"]),
                  "turn_index": int(context["turn_index"]), "source_line": int(context["source_line"]),
                  "combined_rack_tiles": int(context["combined_rack_tiles"]),
                  "actual_action_id": actual_id, "exact_root": root, "actual_continuation": continuation,
                  "paired_complete": bool(paired), "confirmed_wdl_miss": bool(miss),
                  "exact_spread_loss": root["score_diff"] - continuation["score_diff"] if paired else None}
        rows.append(record)
        progress = {k: v for k, v in record.items() if k not in ("actual_action_id", "exact_root", "actual_continuation")}
        progress["root_complete"] = root["complete"]
        progress["continuation_complete"] = continuation["complete"]
        with PROGRESS.open("a", encoding="utf-8", newline="\n") as stream:
            stream.write(json.dumps(progress, sort_keys=True) + "\n")
        print(f"view={i+1}/50 cluster={context['cluster']} tiles={context['combined_rack_tiles']} "
              f"root={root['complete']} continuation={continuation['complete']} miss={bool(miss)}", flush=True)
    paired_rows = [x for x in rows if x["paired_complete"]]
    misses = sum(x["confirmed_wdl_miss"] for x in paired_rows)
    binary = Path(__import__("scrabble_native").__file__).resolve()
    payload = {"experiment": "M1290", "status": "COMPLETE_EXACT_BAG_EMPTY_ACTUAL_ACTION_DIAGNOSTIC",
               "freeze_sha256": sha(FREEZE), "source_sha256": frozen["source_sha256"],
               "preregistration_sha256": frozen["preregistration_sha256"],
               "runner_sha256": sha(Path(__file__)), "native_binary_path": str(binary),
               "native_binary_sha256": sha(binary), "views": len(rows),
               "clusters": len({x["cluster"] for x in rows}), "paired_complete": len(paired_rows),
               "root_complete": sum(x["exact_root"]["complete"] for x in rows),
               "continuation_complete": sum(x["actual_continuation"]["complete"] for x in rows),
               "confirmed_wdl_misses": misses,
               "mean_exact_spread_loss_on_paired": (statistics.fmean(float(x["exact_spread_loss"])
                                                              for x in paired_rows) if paired_rows else None),
               "followup_gate": misses >= 3 and len(paired_rows) >= 8,
               "solver_budget_ms_per_call": BUDGET_MS, "max_rack_tiles": 10, "rows": rows}
    with OUTPUT.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(payload, stream, indent=2, allow_nan=False)
        stream.write("\n")
    print(json.dumps({k: payload[k] for k in ("views", "clusters", "paired_complete", "root_complete",
                                               "continuation_complete", "confirmed_wdl_misses",
                                               "mean_exact_spread_loss_on_paired", "followup_gate")}, indent=2))
    return 0


def main() -> int:
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--freeze", action="store_true")
    parser.add_argument("--run", action="store_true")
    args = parser.parse_args()
    if args.freeze == args.run:
        raise SystemExit("choose exactly one: --freeze or --run")
    return freeze() if args.freeze else run()


if __name__ == "__main__":
    raise SystemExit(main())
