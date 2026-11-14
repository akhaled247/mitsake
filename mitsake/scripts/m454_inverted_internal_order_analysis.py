"""Paired held-out confirmation for M453's internal ordering inversion."""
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
AUDIT = VAULT / "M-454_public_audit.json"
FREEZE = VAULT / "M-454_implementation_freeze.json"
OUTPUT = VAULT / "M-454_inverted_internal_order_results.json"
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
    if frozen.get("experiment_id") != "M-454" or frozen.get("analysis_cap_seconds") != CAP_SECONDS:
        raise RuntimeError("M454 freeze metadata mismatch")
    for item in frozen.get("files", []):
        path = REPO / item["path"]
        if not path.is_file() or path.stat().st_size != item["bytes"] or digest(path) != item["sha256"]:
            raise RuntimeError(f"M454 frozen input mismatch: {item['path']}")
    return frozen


def move_key(move) -> tuple:
    return move.kind, tuple(sorted((p.row, p.col, p.letter, bool(p.is_blank)) for p in move.placements))


def load_states() -> list[tuple[dict, PublicView]]:
    audit = json.loads(AUDIT.read_text(encoding="utf-8"))
    if (audit.get("experiment_id") != "M-454" or audit.get("status") != "PASS" or
            not audit.get("validation_gate", {}).get("open_m454_internal_order_analysis")):
        raise RuntimeError("M454 public gate did not pass")
    rows = []
    for batch in ("validation-01", "validation-02", "validation-03"):
        trace = VAULT / "traces" / f"M-454_{batch}.jsonl"
        manifest = json.loads((VAULT / f"M-454_{batch}_manifest.json").read_text(encoding="utf-8"))
        if manifest.get("status") != "complete" or digest(trace) != manifest.get("trace_sha256"):
            raise RuntimeError(f"M454 trace hash/status failure: {batch}")
        for line in trace.read_text(encoding="utf-8").splitlines():
            row = json.loads(line)
            s = row["public_state"]
            if (s["bag_count"] == 0 and len(s["own_rack"]) + int(s["opponent_rack_size"]) <= 6
                    and int(row["candidate_slate_size"]) >= 16):
                rows.append(row)
    groups = {int(r["seed"]) for r in rows}
    if len(groups) < 8:
        raise RuntimeError("M454 minimum eight eligible groups not met")
    lexicon = get_cached_lexicon(default_lexicon_path())
    states = []
    for row in rows:
        s = row["public_state"]
        board = Board()
        for rr, line in enumerate(s["board"]):
            for cc, token in enumerate(line):
                if token != ".":
                    board.place(rr, cc, Tile(token.upper(), token.islower()))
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
    for i, (row, view) in enumerate(states):
        if time.monotonic() - started > CAP_SECONDS:
            raise TimeoutError("M454 exceeded its 900-second analysis cap")
        legal = {move_key(m) for m in generate_plays(view.board, view.rack, view.lexicon)}
        legal.add(("pass", ()))
        game = game_from_public_view(view)
        order = (("baseline", 0), ("inverted_internal", 3)) if i % 2 == 0 else (("inverted_internal", 3), ("baseline", 0))
        arms = {}
        for name, mode in order:
            solve_started = time.perf_counter()
            solved = native_solve_exact(game, root_player=view.player, max_rack_tiles=6,
                                        root_order=0, internal_order=mode)
            elapsed = (time.perf_counter() - solve_started) * 1000
            arms[name] = {"utility": int(solved.score_diff), "nodes": int(solved.nodes),
                          "elapsed_ms": round(elapsed, 3), "legal": move_key(solved.move) in legal}
        repeat = native_solve_exact(game, root_player=view.player, max_rack_tiles=6,
                                    root_order=0, internal_order=0)
        if (not arms["baseline"]["legal"] or not arms["inverted_internal"]["legal"] or
                arms["baseline"]["utility"] != arms["inverted_internal"]["utility"] or
                int(repeat.nodes) != arms["baseline"]["nodes"] or
                int(repeat.score_diff) != arms["baseline"]["utility"]):
            raise RuntimeError(f"M454 exact/legal/repeat parity failure: {row['seed']}:{row['turn_index']}")
        results.append({"seed": int(row["seed"]), "turn_index": int(row["turn_index"]), "arms": arms})
        print(f"M454 {i+1}/{len(states)} seed={row['seed']} turn={row['turn_index']} "
              f"baseline={arms['baseline']['nodes']} inverted={arms['inverted_internal']['nodes']}", flush=True)
    grouped = defaultdict(list)
    ratios = []
    for row in results:
        ratio = row["arms"]["inverted_internal"]["nodes"] / max(1, row["arms"]["baseline"]["nodes"])
        ratios.append(ratio)
        grouped[row["seed"]].append(math.log(max(ratio, 1e-12)))
    macro = {str(seed): sum(values) / len(values) for seed, values in grouped.items()}
    improving = sum(v < 0 for v in macro.values())
    geomean = math.exp(sum(math.log(max(r, 1e-12)) for r in ratios) / len(ratios))
    result = {"experiment_id": "M-454", "status": "COMPLETE", "rows": len(results),
              "game_groups": len(grouped), "correctness_and_repeatability_pass": True,
              "geometric_mean_node_ratio": geomean, "improving_groups": improving,
              "game_macro_log_node_ratios": macro,
              "primary_pass": geomean <= 0.85 and improving >= 10,
              "elapsed_seconds": round(time.monotonic() - started, 3),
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
