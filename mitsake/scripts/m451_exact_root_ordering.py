"""Development-only exact endgame root-ordering diagnostic (M451)."""
from __future__ import annotations

import hashlib
import json
import math
import sys
import time
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
VAULT = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
TRACE = VAULT / "traces" / "M-447_training-01.jsonl"
M449 = VAULT / "M-449_exact_complexity_discovery.json"
OUTPUT = VAULT / "M-451_root_ordering_results.json"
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
    h = hashlib.sha256(path.read_bytes()).hexdigest()
    return h


def load_views(lexicon) -> list[tuple[dict, PublicView]]:
    prior = json.loads(M449.read_text(encoding="utf-8"))
    if prior.get("experiment_id") != "M-449" or prior.get("split") != "M447-training-only":
        raise RuntimeError("M449 development row manifest mismatch")
    keys = {(int(r["seed"]), int(r["turn_index"])) for r in prior["rows"]}
    expected = {(int(r["seed"]), int(r["turn_index"])): r for r in prior["rows"]}
    rows = {}
    for line in TRACE.read_text(encoding="utf-8").splitlines():
        row = json.loads(line)
        key = (int(row["seed"]), int(row["turn_index"]))
        if key in keys:
            rows[key] = row
    if set(rows) != keys or len(keys) != 9:
        raise RuntimeError("M451 expected exactly the nine archived M447 training states")
    views = []
    for key in sorted(keys):
        row = rows[key]
        state = row["public_state"]
        if (row["data_split"] != "training" or state["bag_count"] != 0 or
                len(state["own_rack"]) + int(state["opponent_rack_size"]) > 6 or
                int(row["candidate_slate_size"]) < 16):
            raise RuntimeError(f"M451 development-state eligibility mismatch: {key}")
        board = Board()
        for r, line in enumerate(state["board"]):
            for c, token in enumerate(line):
                if token != ".":
                    board.place(r, c, Tile(token.upper(), token.islower()))
        rack = tuple(Tile("?", True) if t == "?" else Tile(t.upper(), t.islower())
                     for t in state["own_rack"])
        from collections import Counter
        unseen = Counter({str(k): int(v) for k, v in state["unseen_counts"].items() if v})
        view = PublicView(board, rack, unseen, int(state["opponent_rack_size"]), 0,
                          tuple(state["scores"]), int(state["player"]), lexicon,
                          state["endgame_mode"], int(state["consecutive_zeros"]))
        views.append((row, view))
    return views


def move_key(move) -> tuple:
    return move.kind, tuple(sorted((p.row, p.col, p.letter, bool(p.is_blank)) for p in move.placements))


def run() -> dict:
    started = time.monotonic()
    lexicon = get_cached_lexicon(default_lexicon_path())
    states = load_views(lexicon)
    archived_rows = json.loads(M449.read_text(encoding="utf-8"))["rows"]
    expected = {(int(r["seed"]), int(r["turn_index"])): r for r in archived_rows}
    if len(states) != 9:
        raise RuntimeError("M451 requires nine development positions")
    modes = {"baseline": 0, "actor_score_first": 1, "rackout_tiles_first": 2,
             "actor_score_last": 3}
    results = []
    for index, (row, view) in enumerate(states, 1):
        game = game_from_public_view(view)
        legal = {move_key(move) for move in generate_plays(view.board, view.rack, lexicon)}
        legal.add(("pass", ()))
        arms = {}
        for name, mode in modes.items():
            if time.monotonic() - started > 600:
                raise TimeoutError("M451 analysis exceeded its 600-second cap")
            solved = native_solve_exact(game, root_player=view.player, max_rack_tiles=6,
                                        root_order=mode)
            key = move_key(solved.move)
            arms[name] = {"utility": int(solved.score_diff), "nodes": int(solved.nodes),
                          "legal": key in legal, "move": key}
        baseline = arms["baseline"]
        archived = expected[(int(row["seed"]), int(row["turn_index"]))]
        if baseline["nodes"] != int(archived["exact_nodes"]) or baseline["utility"] != int(archived["exact_utility"]):
            raise RuntimeError(f"M451 baseline failed archived M449 parity at {row['seed']}:{row['turn_index']}")
        for name, arm in arms.items():
            if not arm["legal"] or arm["utility"] != baseline["utility"]:
                raise RuntimeError(f"M451 correctness gate failed at {row['seed']}:{row['turn_index']}:{name}")
        results.append({"seed": int(row["seed"]), "turn_index": int(row["turn_index"]),
                        "candidate_slate_size": int(row["candidate_slate_size"]), "arms": arms})
        print(f"M451 {index}/9 seed={row['seed']} turn={row['turn_index']} "
              f"nodes=" + ",".join(f"{k}:{v['nodes']}" for k, v in arms.items()), flush=True)
    summary = {}
    for name in modes:
        if name == "baseline":
            continue
        ratios = [r["arms"][name]["nodes"] / max(1, r["arms"]["baseline"]["nodes"]) for r in results]
        logs = [math.log(max(ratio, 1e-12)) for ratio in ratios]
        summary[name] = {
            "median_node_ratio": median(ratios),
            "geometric_mean_node_ratio": math.exp(sum(logs) / len(logs)),
            "states_with_fewer_nodes": sum(ratio < 1 for ratio in ratios),
            "ratios": ratios,
        }
    result = {
        "experiment_id": "M-451", "status": "COMPLETE", "split": "M447-training-development-only",
        "validation_or_test_opened": False, "correctness_pass": True,
        "elapsed_seconds": round(time.monotonic() - started, 3),
        "input_sha256": {str(p.relative_to(REPO)): digest(p) for p in (TRACE, M449)},
        "modes": modes, "summary": summary, "rows": results,
    }
    OUTPUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return result


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
