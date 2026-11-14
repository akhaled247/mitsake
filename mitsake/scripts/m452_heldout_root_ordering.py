"""Frozen paired held-out confirmation for M451 actor-aware root ordering."""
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
AUDIT = VAULT / "M-450_public_audit.json"
ANALYSIS = VAULT / "M-450_heldout_complexity_analysis.json"
FREEZE = VAULT / "M-452_implementation_freeze.json"
OUTPUT = VAULT / "M-452_heldout_root_ordering_results.json"
CAP_SECONDS = 600.0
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
    if frozen.get("experiment_id") != "M-452" or frozen.get("analysis_cap_seconds") != CAP_SECONDS:
        raise RuntimeError("M452 freeze metadata mismatch")
    for item in frozen.get("files", []):
        path = REPO / item["path"]
        if not path.is_file() or path.stat().st_size != item["bytes"] or digest(path) != item["sha256"]:
            raise RuntimeError(f"M452 frozen input mismatch: {item['path']}")
    return frozen


def move_key(move) -> tuple:
    return move.kind, tuple(sorted((p.row, p.col, p.letter, bool(p.is_blank)) for p in move.placements))


def load_states() -> list[tuple[dict, PublicView]]:
    audit = json.loads(AUDIT.read_text(encoding="utf-8"))
    if (audit.get("status") != "PASS" or audit.get("experiment_id") != "M-450" or
            not audit.get("validation_gate", {}).get("open_m450_complexity_analysis")):
        raise RuntimeError("M450 public gate did not pass")
    prior = json.loads(ANALYSIS.read_text(encoding="utf-8"))
    if (prior.get("experiment_id") != "M-450" or prior.get("selected_rows") != 19 or
            prior.get("eligible_game_groups") != 13 or prior.get("status") != "COMPLETE"):
        raise RuntimeError("M452 expected the frozen M450 19-row/13-group cohort")
    row_keys = {(int(r["seed"]), int(r["turn_index"])) for r in prior["rows"]}
    all_rows = {}
    for batch in ("validation-01", "validation-02", "validation-03"):
        trace = VAULT / "traces" / f"M-450_{batch}.jsonl"
        manifest = json.loads((VAULT / f"M-450_{batch}_manifest.json").read_text(encoding="utf-8"))
        if manifest.get("status") != "complete" or digest(trace) != manifest.get("trace_sha256"):
            raise RuntimeError(f"M450 trace hash/status mismatch: {batch}")
        for line in trace.read_text(encoding="utf-8").splitlines():
            row = json.loads(line)
            key = (int(row["seed"]), int(row["turn_index"]))
            state = row["public_state"]
            if (state["bag_count"] == 0 and len(state["own_rack"]) + int(state["opponent_rack_size"]) <= 6
                    and int(row["candidate_slate_size"]) >= 16):
                all_rows[key] = row
    if set(all_rows) != row_keys:
        raise RuntimeError("M452 M450 eligibility rows differ from frozen analysis")
    lexicon = get_cached_lexicon(default_lexicon_path())
    states = []
    for key in sorted(row_keys):
        row = all_rows[key]
        s = row["public_state"]
        board = Board()
        for r, line in enumerate(s["board"]):
            for c, token in enumerate(line):
                if token != ".":
                    board.place(r, c, Tile(token.upper(), token.islower()))
        rack = tuple(Tile("?", True) if t == "?" else Tile(t.upper(), t.islower()) for t in s["own_rack"])
        unseen = Counter({str(k): int(v) for k, v in s["unseen_counts"].items() if v})
        view = PublicView(board, rack, unseen, int(s["opponent_rack_size"]), 0,
                          tuple(s["scores"]), int(s["player"]), lexicon,
                          s["endgame_mode"], int(s["consecutive_zeros"]))
        states.append((row, view))
    return states


def run(preflight: bool) -> dict:
    frozen = verify_freeze()
    states = load_states()
    if preflight:
        return {"status": "PREFLIGHT_PASS", "rows": len(states),
                "groups": len({int(r["seed"]) for r, _ in states}), "freeze_sha256": digest(FREEZE)}
    started = time.monotonic()
    results = []
    expected = {(int(r["seed"]), int(r["turn_index"])): r for r in json.loads(ANALYSIS.read_text(encoding="utf-8"))["rows"]}
    for i, (row, view) in enumerate(states, 1):
        if time.monotonic() - started > CAP_SECONDS:
            raise TimeoutError("M452 exceeded its 600-second total cap")
        game = game_from_public_view(view)
        legal = {move_key(m) for m in generate_plays(view.board, view.rack, view.lexicon)}
        legal.add(("pass", ()))
        arms = {}
        for name, mode in (("baseline", 0), ("actor_score_first", 1)):
            solve_started = time.perf_counter()
            solved = native_solve_exact(game, root_player=view.player, max_rack_tiles=6, root_order=mode)
            elapsed_ms = (time.perf_counter() - solve_started) * 1000
            key = move_key(solved.move)
            arms[name] = {"utility": int(solved.score_diff), "nodes": int(solved.nodes),
                          "elapsed_ms": round(elapsed_ms, 3),
                          "legal": key in legal}
        archived = expected[(int(row["seed"]), int(row["turn_index"]))]
        if (not arms["baseline"]["legal"] or not arms["actor_score_first"]["legal"] or
                arms["baseline"]["utility"] != arms["actor_score_first"]["utility"] or
                arms["baseline"]["nodes"] != int(archived["exact_nodes"])):
            raise RuntimeError(f"M452 correctness/baseline parity failure: {row['seed']}:{row['turn_index']}")
        results.append({"seed": int(row["seed"]), "turn_index": int(row["turn_index"]), "arms": arms})
        print(f"M452 {i}/{len(states)} seed={row['seed']} turn={row['turn_index']} "
              f"baseline={arms['baseline']['nodes']} treatment={arms['actor_score_first']['nodes']}", flush=True)
    grouped = defaultdict(list)
    ratios = []
    for r in results:
        ratio = r["arms"]["actor_score_first"]["nodes"] / max(1, r["arms"]["baseline"]["nodes"])
        ratios.append(ratio)
        grouped[r["seed"]].append(math.log(max(ratio, 1e-12)))
    macro = {str(seed): sum(values) / len(values) for seed, values in grouped.items()}
    group_wins = sum(v < 0 for v in macro.values())
    geomean = math.exp(sum(math.log(max(r, 1e-12)) for r in ratios) / len(ratios))
    result = {
        "experiment_id": "M-452", "status": "COMPLETE", "rows": len(results),
        "game_groups": len(grouped), "correctness_pass": True,
        "geometric_mean_node_ratio": geomean, "group_improvements": group_wins,
        "game_macro_log_node_ratios": macro,
        "primary_pass": geomean <= 0.85 and group_wins >= 10,
        "elapsed_seconds": round(time.monotonic() - started, 3),
        "freeze_sha256": digest(FREEZE),
        "input_sha256": {item["path"]: item["sha256"] for item in frozen["files"]},
        "results": results,
    }
    OUTPUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--preflight", action="store_true")
    args = parser.parse_args()
    print(json.dumps(run(args.preflight), indent=2))
