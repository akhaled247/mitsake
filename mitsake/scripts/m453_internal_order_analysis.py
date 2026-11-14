"""Development-only exact solver internal ordering comparison (M453)."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
VAULT = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
AUDIT = VAULT / "M-453_public_audit.json"
FREEZE = VAULT / "M-453_implementation_freeze.json"
OUTPUT = VAULT / "M-453_internal_order_analysis.json"
CAP_SECONDS = 900.0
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
    if frozen.get("experiment_id") != "M-453" or frozen.get("analysis_cap_seconds") != CAP_SECONDS:
        raise RuntimeError("M453 freeze metadata mismatch")
    for item in frozen.get("files", []):
        path = REPO / item["path"]
        if not path.is_file() or path.stat().st_size != item["bytes"] or digest(path) != item["sha256"]:
            raise RuntimeError(f"M453 frozen input mismatch: {item['path']}")
    return frozen


def load_rows() -> list[dict]:
    audit = json.loads(AUDIT.read_text(encoding="utf-8"))
    if (audit.get("experiment_id") != "M-453" or audit.get("status") != "PASS" or
            not audit.get("training_gate", {}).get("open_m453_internal_order_analysis")):
        raise RuntimeError("M453 public audit/gate did not pass")
    rows = []
    for batch in ("training-01", "training-02"):
        trace = VAULT / "traces" / f"M-453_{batch}.jsonl"
        manifest = json.loads((VAULT / f"M-453_{batch}_manifest.json").read_text(encoding="utf-8"))
        if manifest.get("status") != "complete" or digest(trace) != manifest.get("trace_sha256"):
            raise RuntimeError(f"M453 trace integrity failed: {batch}")
        for line in trace.read_text(encoding="utf-8").splitlines():
            row = json.loads(line)
            state = row["public_state"]
            if (state["bag_count"] == 0 and len(state["own_rack"]) + int(state["opponent_rack_size"]) <= 6
                    and int(row["candidate_slate_size"]) >= 16):
                rows.append(row)
    return rows


def view_of(row: dict, lexicon) -> PublicView:
    s = row["public_state"]
    board = Board()
    for r, line in enumerate(s["board"]):
        for c, token in enumerate(line):
            if token != ".":
                board.place(r, c, Tile(token.upper(), token.islower()))
    rack = tuple(Tile("?", True) if t == "?" else Tile(t.upper(), t.islower()) for t in s["own_rack"])
    unseen = Counter({str(k): int(v) for k, v in s["unseen_counts"].items() if v})
    if sum(unseen.values()) != int(s["opponent_rack_size"]):
        raise RuntimeError("bag-empty opposing rack reconstruction failed")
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
        raise RuntimeError("M453 has no eligible exact positions")
    if preflight:
        return {"status": "PREFLIGHT_PASS", "rows": len(rows), "groups": len(groups),
                "freeze_sha256": digest(FREEZE)}
    started = time.monotonic()
    lexicon = get_cached_lexicon(default_lexicon_path())
    modes = {"baseline": 0, "history_then_actor_score": 1,
             "actor_score_then_history": 2, "history_then_actor_score_inverted": 3}
    measurements = []
    for i, row in enumerate(rows, 1):
        if time.monotonic() - started > CAP_SECONDS:
            raise TimeoutError("M453 analysis exceeded 900-second cap")
        view = view_of(row, lexicon)
        legal = {move_key(m) for m in generate_plays(view.board, view.rack, lexicon)}
        legal.add(("pass", ()))
        game = game_from_public_view(view)
        arms = {}
        for name, mode in modes.items():
            solve_started = time.perf_counter()
            solved = native_solve_exact(game, root_player=view.player, max_rack_tiles=6,
                                        root_order=0, internal_order=mode)
            key = move_key(solved.move)
            arms[name] = {"utility": int(solved.score_diff), "nodes": int(solved.nodes),
                          "elapsed_ms": round((time.perf_counter() - solve_started) * 1000, 3),
                          "legal": key in legal}
        baseline = arms["baseline"]
        if any(not a["legal"] or a["utility"] != baseline["utility"] for a in arms.values()):
            raise RuntimeError(f"M453 exactness/legal gate failed: {row['seed']}:{row['turn_index']}")
        measurements.append({"seed": int(row["seed"]), "turn_index": int(row["turn_index"]), "arms": arms})
        print(f"M453 {i}/{len(rows)} seed={row['seed']} turn={row['turn_index']} " +
              ",".join(f"{k}={v['nodes']}" for k, v in arms.items()), flush=True)
    summary = {}
    for name in list(modes)[1:]:
        ratios = [r["arms"][name]["nodes"] / max(1, r["arms"]["baseline"]["nodes"]) for r in measurements]
        grouped = defaultdict(list)
        for r, ratio in zip(measurements, ratios):
            grouped[r["seed"]].append(math.log(max(ratio, 1e-12)))
        macro = {str(seed): sum(values) / len(values) for seed, values in grouped.items()}
        summary[name] = {"median_node_ratio": median(ratios),
                         "geometric_mean_node_ratio": math.exp(sum(math.log(max(v, 1e-12)) for v in ratios) / len(ratios)),
                         "improving_groups": sum(v < 0 for v in macro.values()),
                         "group_log_node_ratios": macro}
    result = {"experiment_id": "M-453", "status": "COMPLETE", "split": "fresh-training-development",
              "rows": len(measurements), "game_groups": len(groups), "correctness_pass": True,
              "elapsed_seconds": round(time.monotonic() - started, 3), "modes": modes,
              "freeze_sha256": digest(FREEZE), "input_sha256": {item["path"]: item["sha256"] for item in frozen["files"]},
              "summary": summary, "measurements": measurements}
    OUTPUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--preflight", action="store_true")
    args = parser.parse_args()
    print(json.dumps(run(args.preflight), indent=2))
