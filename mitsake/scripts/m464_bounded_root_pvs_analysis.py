"""Development comparison of bounded-prefix two-ply root ordering (M464)."""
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
FREEZE = VAULT / "M-464_implementation_freeze.json"
OUTPUT = VAULT / "M-464_bounded_root_pvs_results.json"
CAP_SECONDS = 1200.0
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scrabble_engine.board import Board
from scrabble_engine.endgame import game_from_public_view
from scrabble_engine.game import PublicView
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_plays
from scrabble_engine.native_bridge import native_solve_exact, native_solve_exact_bounded
from scrabble_engine.tiles import Tile


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_freeze() -> dict:
    frozen = json.loads(FREEZE.read_text(encoding="utf-8"))
    if frozen.get("experiment_id") != "M-464" or frozen.get("analysis_cap_seconds") != CAP_SECONDS:
        raise RuntimeError("M464 freeze metadata mismatch")
    for item in frozen.get("files", []):
        path = REPO / item["path"]
        if not path.is_file() or path.stat().st_size != item["bytes"] or digest(path) != item["sha256"]:
            raise RuntimeError(f"M464 frozen input mismatch: {item['path']}")
    return frozen


def load_rows() -> list[dict]:
    audit = json.loads(AUDIT.read_text(encoding="utf-8"))
    if (audit.get("experiment_id") != "M-458" or audit.get("status") != "PASS" or
            not audit.get("training_gate", {}).get("open_m458_bounded_two_ply_analysis")):
        raise RuntimeError("M464 public gate failed")
    rows = []
    for batch in ("training-01", "training-02", "training-03", "training-04"):
        trace = VAULT / "traces" / f"M-458_{batch}.jsonl"
        manifest = json.loads((VAULT / f"M-458_{batch}_manifest.json").read_text(encoding="utf-8"))
        if manifest.get("status") != "complete" or digest(trace) != manifest.get("trace_sha256"):
            raise RuntimeError(f"M464 trace integrity failed: {batch}")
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
        raise RuntimeError("M464 opposing rack reconstruction failed")
    return PublicView(board, rack, unseen, int(s["opponent_rack_size"]), 0,
                      tuple(s["scores"]), int(s["player"]), lexicon,
                      s["endgame_mode"], int(s["consecutive_zeros"]))


def move_key(move) -> tuple:
    return move.kind, tuple(sorted((p.row, p.col, p.letter, bool(p.is_blank)) for p in move.placements))


def run(preflight: bool) -> dict:
    frozen = verify_freeze()
    rows = load_rows()
    archived = json.loads((VAULT / "M-458_bounded_two_ply_results.json").read_text(encoding="utf-8"))
    exact_by_key = {(int(row["seed"]), int(row["turn_index"])): int(row["arms"]["baseline"]["utility"])
                    for row in archived["results"]}
    groups = {int(r["seed"]) for r in rows}
    if not rows:
        raise RuntimeError("M464 has no eligible training rows")
    if preflight:
        return {"status": "PREFLIGHT_PASS", "rows": len(rows), "groups": len(groups),
                "freeze_sha256": digest(FREEZE)}
    lexicon = get_cached_lexicon(default_lexicon_path())
    started = time.monotonic()
    results = []
    budgets = (100, 300, 1000)
    for i, row in enumerate(rows):
        view = to_view(row, lexicon)
        legal = {move_key(m) for m in generate_plays(view.board, view.rack, lexicon)}
        legal.add(("pass", ()))
        game = game_from_public_view(view)
        key = (int(row["seed"]), int(row["turn_index"]))
        if key not in exact_by_key:
            raise RuntimeError(f"M464 exact baseline missing: {key}")
        row_result = {"seed": key[0], "turn_index": key[1], "oracle_utility": exact_by_key[key], "budgets": {}}
        for budget_index, budget_ms in enumerate(budgets):
            if time.monotonic() - started > CAP_SECONDS:
                raise TimeoutError("M464 analysis exceeded 1200-second cap")
            arms = [("baseline", 0), ("root_pvs", 13)]
            if (i + budget_index) % 2:
                arms.reverse()
            budget_result = {}
            for name, mode in arms:
                solved, complete, elapsed_ms = native_solve_exact_bounded(
                    game, time_budget_ms=budget_ms, root_player=view.player, max_rack_tiles=6,
                    preserve_completed_root_action=True, root_order=mode)
                legal_move = move_key(solved.move) in legal
                if not legal_move:
                    raise RuntimeError(f"M464 illegal bounded move: {key}/{budget_ms}/{name}")
                if complete and int(solved.score_diff) != exact_by_key[key]:
                    raise RuntimeError(f"M464 completed utility mismatch: {key}/{budget_ms}/{name}")
                budget_result[name] = {"complete": bool(complete), "utility": int(solved.score_diff),
                    "nodes": int(solved.nodes), "wall_ms": round(float(elapsed_ms), 3), "legal": legal_move,
                    "matches_exact_if_complete": (not complete or int(solved.score_diff) == exact_by_key[key])}
            row_result["budgets"][str(budget_ms)] = budget_result
        results.append(row_result)
        print(f"M464 {i+1}/{len(rows)} seed={key[0]} turn={key[1]} " +
              "; ".join(f"{b}ms=" + ",".join(f"{n}:{int(v['complete'])}/{v['nodes']}" for n,v in row_result['budgets'][str(b)].items()) for b in budgets), flush=True)
    summaries = {}
    for budget_ms in budgets:
        pairs = [(r["budgets"][str(budget_ms)]["baseline"], r["budgets"][str(budget_ms)]["root_pvs"], r["seed"]) for r in results]
        base_complete = sum(b["complete"] for b, _, _ in pairs)
        pvs_complete = sum(p["complete"] for _, p, _ in pairs)
        improved = sum((not b["complete"]) and p["complete"] for b,p,_ in pairs)
        regressed = sum(b["complete"] and (not p["complete"]) for b,p,_ in pairs)
        paired_nodes = [(b["nodes"],p["nodes"]) for b,p,_ in pairs if b["complete"] and p["complete"]]
        ratios = [p/max(1,b) for b,p in paired_nodes]
        geometric_node_ratio = math.exp(sum(math.log(max(x,1e-12)) for x in ratios)/len(ratios)) if ratios else None
        median_base = sorted(b for b,_ in paired_nodes)[len(paired_nodes)//2] if paired_nodes else None
        median_pvs = sorted(p for _,p in paired_nodes)[len(paired_nodes)//2] if paired_nodes else None
        summaries[str(budget_ms)] = {"baseline_completions":base_complete,"pvs_completions":pvs_complete,
            "pvs_completion_gain":pvs_complete-base_complete,"pvs_only_completions":improved,
            "baseline_only_completions":regressed,"paired_completed_count":len(paired_nodes),
            "paired_completed_node_geometric_ratio":geometric_node_ratio,
            "paired_completed_node_medians":{"baseline":median_base,"root_pvs":median_pvs},
            "all_completed_utilities_exact":True}
    decision_budgets = [summaries[str(b)] for b in (300,1000)]
    gate = all(s["pvs_completions"] >= s["baseline_completions"] and
               s["pvs_only_completions"] >= 4 and s["baseline_only_completions"] <= 1 and
               s["paired_completed_node_geometric_ratio"] is not None and
               s["paired_completed_node_geometric_ratio"] < 1.0 and
               s["paired_completed_node_medians"]["root_pvs"] <= s["paired_completed_node_medians"]["baseline"]
               for s in decision_budgets)
    result = {"experiment_id":"M-464","status":"COMPLETE","split":"reused-M458-development",
        "rows":len(results),"game_groups":len(groups),"correctness_pass":True,
        "elapsed_seconds":round(time.monotonic()-started,3),"budgets_ms":list(budgets),
        "primary_development_gate":gate,"summary_by_budget":summaries,
        "freeze_sha256":digest(FREEZE),"input_sha256":{x["path"]:x["sha256"] for x in frozen["files"]},
        "results":results}
    OUTPUT.write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--preflight", action="store_true")
    args = parser.parse_args()
    print(json.dumps(run(args.preflight), indent=2))
