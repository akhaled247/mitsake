"""Development comparison of bounded-prefix two-ply root ordering (M459)."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
VAULT = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
AUDIT = VAULT / "M-458_public_audit.json"
FREEZE = VAULT / "M-459_implementation_freeze.json"
OUTPUT = VAULT / "M-459_bounded_two_ply_results.json"
CAP_SECONDS = 1200.0
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scrabble_engine.board import Board
from scrabble_engine.endgame import game_from_public_view
from scrabble_engine.game import PublicView
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_plays
from scrabble_engine.native_bridge import native_solve_exact
from scrabble_engine.tiles import Tile


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_freeze() -> dict:
    frozen = json.loads(FREEZE.read_text(encoding="utf-8"))
    if frozen.get("experiment_id") != "M-459" or frozen.get("analysis_cap_seconds") != CAP_SECONDS:
        raise RuntimeError("M459 freeze metadata mismatch")
    for item in frozen.get("files", []):
        path = REPO / item["path"]
        if not path.is_file() or path.stat().st_size != item["bytes"] or digest(path) != item["sha256"]:
            raise RuntimeError(f"M459 frozen input mismatch: {item['path']}")
    return frozen


def load_rows() -> list[dict]:
    audit = json.loads(AUDIT.read_text(encoding="utf-8"))
    if (audit.get("experiment_id") != "M-458" or audit.get("status") != "PASS" or
            not audit.get("training_gate", {}).get("open_m458_bounded_two_ply_analysis")):
        raise RuntimeError("M459 public gate failed")
    rows = []
    for batch in ("training-01", "training-02", "training-03", "training-04"):
        trace = VAULT / "traces" / f"M-458_{batch}.jsonl"
        manifest = json.loads((VAULT / f"M-458_{batch}_manifest.json").read_text(encoding="utf-8"))
        if manifest.get("status") != "complete" or digest(trace) != manifest.get("trace_sha256"):
            raise RuntimeError(f"M459 trace integrity failed: {batch}")
        for line in trace.read_text(encoding="utf-8").splitlines():
            row = json.loads(line)
            s = row["public_state"]
            if (s["bag_count"] == 0 and len(s["own_rack"]) + int(s["opponent_rack_size"]) <= 6
                    and int(row["candidate_slate_size"]) >= 16):
                rows.append(row)
    return rows


def to_view(row: dict, lexicon) -> PublicView:
    s = row["public_state"]
    board = Board()
    for r, line in enumerate(s["board"]):
        for c, token in enumerate(line):
            if token != ".":
                board.place(r, c, Tile(token.upper(), token.islower()))
    rack = tuple(Tile("?", True) if t == "?" else Tile(t.upper(), t.islower()) for t in s["own_rack"])
    unseen = Counter({str(k): int(v) for k, v in s["unseen_counts"].items() if v})
    if sum(unseen.values()) != int(s["opponent_rack_size"]):
        raise RuntimeError("M459 opposing rack reconstruction failed")
    return PublicView(board, rack, unseen, int(s["opponent_rack_size"]), 0,
                      tuple(s["scores"]), int(s["player"]), lexicon,
                      s["endgame_mode"], int(s["consecutive_zeros"]))


def move_key(move) -> tuple:
    return move.kind, tuple(sorted((p.row, p.col, p.letter, bool(p.is_blank)) for p in move.placements))


def run(preflight: bool) -> dict:
    frozen = verify_freeze()
    rows = load_rows()
    groups = {int(r["seed"]) for r in rows}
    if not rows:
        raise RuntimeError("M459 has no eligible training rows")
    if preflight:
        return {"status": "PREFLIGHT_PASS", "rows": len(rows), "groups": len(groups),
                "freeze_sha256": digest(FREEZE)}
    lexicon = get_cached_lexicon(default_lexicon_path())
    started = time.monotonic()
    results = []
    for i, row in enumerate(rows):
        if time.monotonic() - started > CAP_SECONDS:
            raise TimeoutError("M459 analysis exceeded 1200-second cap")
        view = to_view(row, lexicon)
        legal = {move_key(m) for m in generate_plays(view.board, view.rack, lexicon)}
        legal.add(("pass", ()))
        game = game_from_public_view(view)
        mode_list = [("baseline", 0), ("full_two_ply", 4), ("unbounded_k32", 7),
                     ("bounded_d2", 8), ("bounded_d4", 9)]
        order = mode_list if i % 2 == 0 else list(reversed(mode_list))
        arms = {}
        for name, root_order in order:
            t0 = time.perf_counter()
            solved = native_solve_exact(game, root_player=view.player, max_rack_tiles=6,
                                        root_order=root_order, internal_order=0)
            wall_ms = (time.perf_counter() - t0) * 1000
            arms[name] = {"utility": int(solved.score_diff), "nodes": int(solved.nodes),
                          "wall_ms": round(wall_ms, 3), "legal": move_key(solved.move) in legal}
        if any(not arm["legal"] or arm["utility"] != arms["baseline"]["utility"] for arm in arms.values()):
            raise RuntimeError(f"M459 exact/legal parity failed: {row['seed']}:{row['turn_index']}")
        results.append({"seed": int(row["seed"]), "turn_index": int(row["turn_index"]), "arms": arms})
        print(f"M459 {i+1}/{len(rows)} seed={row['seed']} turn={row['turn_index']} " +
              ",".join(f"{k}={v['nodes']}/{v['wall_ms']:.1f}ms" for k, v in arms.items()), flush=True)
    summaries = {}
    all_groups = {r["seed"] for r in results}
    for name in ("full_two_ply", "unbounded_k32", "bounded_d2", "bounded_d4"):
        grouped = defaultdict(list)
        time_ratios, node_ratios = [], []
        for row in results:
            b, t = row["arms"]["baseline"], row["arms"][name]
            tr = t["wall_ms"] / max(0.001, b["wall_ms"])
            nr = t["nodes"] / max(1, b["nodes"])
            grouped[row["seed"]].append(math.log(max(tr, 1e-12)))
            time_ratios.append(tr)
            node_ratios.append(nr)
        macro = {str(seed): sum(vals) / len(vals) for seed, vals in grouped.items()}
        group_ratios = {seed: math.exp(value) for seed, value in macro.items()}
        geotime = math.exp(sum(math.log(max(r, 1e-12)) for r in time_ratios) / len(time_ratios))
        wins = sum(v < 0 for v in macro.values())
        summaries[name] = {
            "geometric_mean_wall_ratio": geotime,
            "geometric_mean_node_ratio": math.exp(sum(math.log(max(r, 1e-12)) for r in node_ratios) / len(node_ratios)),
            "improving_groups": wins,
            "max_group_time_ratio": max(group_ratios.values()),
            "game_macro_log_time_ratios": macro,
            "primary_development_gate": geotime <= 0.90 and wins >= math.ceil(0.60 * len(macro)) and max(group_ratios.values()) <= 2.0,
        }
    result = {"experiment_id": "M-459", "status": "COMPLETE", "split": "fresh-training-development",
              "rows": len(results), "game_groups": len(all_groups), "correctness_pass": True,
              "elapsed_seconds": round(time.monotonic() - started, 3), "modes": {"baseline": 0,"full_two_ply": 4,"unbounded_k32": 7,"bounded_d2": 8,"bounded_d4": 9},
              "summary": summaries,
              "freeze_sha256": digest(FREEZE),
              "input_sha256": {item["path"]: item["sha256"] for item in frozen["files"]},
              "results": results}
    OUTPUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--preflight", action="store_true")
    args = parser.parse_args()
    print(json.dumps(run(args.preflight), indent=2))
