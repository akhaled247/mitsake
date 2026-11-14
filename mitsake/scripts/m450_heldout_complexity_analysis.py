"""Frozen held-out exact-complexity descriptor analysis for M450."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
VAULT = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
AUDIT = VAULT / "M-450_public_audit.json"
OUTPUT = VAULT / "M-450_heldout_complexity_analysis.json"
CAP_SECONDS = 1800.0
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scrabble_engine.board import Board
from scrabble_engine.endgame import game_from_public_view
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.native_bridge import native_list_plays, native_max_play_score, native_solve_exact
from scrabble_engine.game import PublicView
from scrabble_engine.tiles import Tile


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def selected_rows() -> list[dict]:
    audit = json.loads(AUDIT.read_text(encoding="utf-8"))
    if (audit.get("experiment_id") != "M-450" or audit.get("status") != "PASS" or
            not audit.get("validation_gate", {}).get("open_m450_complexity_analysis")):
        raise RuntimeError("M450 public audit/gate did not pass")
    aggregate = json.loads((VAULT / "M-450_collection_manifest.json").read_text(encoding="utf-8"))
    if aggregate.get("status") != "complete":
        raise RuntimeError("M450 collection incomplete")
    rows = []
    for batch in ("validation-01", "validation-02", "validation-03"):
        trace = VAULT / "traces" / f"M-450_{batch}.jsonl"
        manifest = json.loads((VAULT / f"M-450_{batch}_manifest.json").read_text(encoding="utf-8"))
        if manifest.get("status") != "complete" or sha256(trace) != manifest.get("trace_sha256"):
            raise RuntimeError(f"M450 trace integrity failed: {batch}")
        for line in trace.read_text(encoding="utf-8").splitlines():
            row = json.loads(line)
            state = row["public_state"]
            if (state["bag_count"] == 0 and
                    len(state["own_rack"]) + int(state["opponent_rack_size"]) <= 6 and
                    int(row["candidate_slate_size"]) >= 16):
                rows.append(row)
    groups = {int(row["seed"]) for row in rows}
    if len(groups) < 8:
        raise RuntimeError("M450 eight-game eligibility gate failed")
    return rows


def make_view(row: dict, lexicon) -> PublicView:
    state = row["public_state"]
    board = Board()
    for r, line in enumerate(state["board"]):
        for c, token in enumerate(line):
            if token != ".":
                board.place(r, c, Tile(token.upper(), token.islower()))
    rack = tuple(Tile("?", True) if t == "?" else Tile(t.upper(), t.islower())
                 for t in state["own_rack"])
    unseen = Counter({str(k): int(v) for k, v in state["unseen_counts"].items() if v})
    if sum(unseen.values()) != int(state["opponent_rack_size"]):
        raise ValueError("bag-empty unseen multiset does not equal opposing rack")
    return PublicView(board, rack, unseen, int(state["opponent_rack_size"]), 0,
                      tuple(state["scores"]), int(state["player"]), lexicon,
                      state["endgame_mode"], int(state["consecutive_zeros"]))


def ranks(values: list[float]) -> list[float]:
    order = sorted(range(len(values)), key=lambda i: values[i])
    out = [0.0] * len(values)
    i = 0
    while i < len(order):
        j = i + 1
        while j < len(order) and values[order[j]] == values[order[i]]:
            j += 1
        rank = (i + j - 1) / 2 + 1
        for k in order[i:j]:
            out[k] = rank
        i = j
    return out


def correlation(xs: list[float], ys: list[float]) -> float | None:
    if len(xs) < 2:
        return None
    rx, ry = ranks(xs), ranks(ys)
    mx, my = sum(rx) / len(rx), sum(ry) / len(ry)
    xx = sum((x - mx) ** 2 for x in rx)
    yy = sum((y - my) ** 2 for y in ry)
    if not xx or not yy:
        return None
    return sum((x - mx) * (y - my) for x, y in zip(rx, ry)) / math.sqrt(xx * yy)


def run(preflight: bool) -> dict:
    if not AUDIT.is_file():
        raise FileNotFoundError("M450 public audit missing")
    input_paths = [AUDIT, VAULT / "M-450_collection_manifest.json"]
    input_paths += [VAULT / "traces" / f"M-450_validation-{i:02d}.jsonl" for i in range(1, 4)]
    input_hashes = {str(p.relative_to(REPO)): sha256(p) for p in input_paths}
    rows = selected_rows()
    if not rows:
        raise RuntimeError("no eligible M450 validation states")
    if preflight:
        return {"status": "PREFLIGHT_PASS", "eligible_rows": len(rows),
                "eligible_groups": len({int(r['seed']) for r in rows}), "input_sha256": input_hashes}

    lexicon = get_cached_lexicon(default_lexicon_path())
    print(f"M450 lexicon ready; rows={len(rows)}", flush=True)
    started = time.monotonic()
    measurements = []
    for ix, row in enumerate(rows):
        if time.monotonic() - started > CAP_SECONDS:
            raise TimeoutError("M450 analysis exceeded 1800-second cap")
        print(f"M450 start row {ix+1}/{len(rows)} seed={row['seed']} turn={row['turn_index']}", flush=True)
        view = make_view(row, lexicon)
        root_moves = native_list_plays(view.board, view.rack, lexicon)
        print(f"M450 root moves={len(root_moves)}", flush=True)
        if not root_moves:
            raise RuntimeError("eligible state unexpectedly has no legal play")
        reply_counts = []
        opposing_rack = tuple(Tile("?", True) if k == "?" else Tile(k, False)
                              for k, n in view.unseen.items() for _ in range(n))
        for move in root_moves:
            if time.monotonic() - started > CAP_SECONDS:
                raise TimeoutError("M450 analysis exceeded 1800-second cap during reply enumeration")
            if len(view.rack) == len(move.placements):
                # Emptying the rack with an empty bag ends the game immediately.
                reply_counts.append(0)
                continue
            child_board = view.board.copy()
            for placement in move.placements:
                child_board.place(placement.row, placement.col,
                                  Tile(placement.letter, placement.is_blank))
            reply_counts.append(native_max_play_score(child_board, opposing_rack, lexicon).count)
        print(f"M450 reply enumeration complete; sum={sum(reply_counts)}", flush=True)
        solve_start = time.monotonic()
        game = game_from_public_view(view)
        solved = native_solve_exact(game, root_player=view.player, max_rack_tiles=6)
        solve_ms = (time.monotonic() - solve_start) * 1000
        if not getattr(solved, "completed", True):
            raise RuntimeError("native exact solver returned incomplete result")
        racks = list(view.rack) + [Tile("?", True) if k == "?" else Tile(k, False)
                                   for k, n in view.unseen.items() for _ in range(n)]
        counts = Counter("?" if t.is_blank else t.letter for t in racks)
        measurements.append({
            "seed": int(row["seed"]), "turn_index": int(row["turn_index"]),
            "candidate_slate_size": int(row["candidate_slate_size"]),
            "root_legal_moves": len(root_moves),
            "reply_count_sum": sum(reply_counts),
            "reply_count_max": max(reply_counts, default=0),
            "reply_count_median": sorted(reply_counts)[len(reply_counts) // 2],
            "rack_tiles_total": len(racks),
            "duplicate_tile_excess": sum(max(0, n - 1) for n in counts.values()),
            "blank_count": counts["?"],
            "board_tiles": view.board.tile_count(),
            "score_spread": abs(view.scores[0] - view.scores[1]),
            "exact_nodes": int(solved.nodes), "exact_ms": round(solve_ms, 3),
        })
        print(f"M450 {ix+1}/{len(rows)} seed={row['seed']} turn={row['turn_index']} nodes={solved.nodes} replies={sum(reply_counts)}", flush=True)

    target = [float(r["exact_nodes"]) for r in measurements]
    features = ["candidate_slate_size", "root_legal_moves", "reply_count_sum",
                "reply_count_max", "reply_count_median", "rack_tiles_total",
                "duplicate_tile_excess", "blank_count", "board_tiles", "score_spread"]
    correlations = {name: correlation([float(r[name]) for r in measurements], target)
                    for name in features}
    seeds = sorted({r["seed"] for r in measurements})
    leave_one_game_out = {}
    for seed in seeds:
        subset = [r for r in measurements if r["seed"] != seed]
        nodes = [float(r["exact_nodes"]) for r in subset]
        leave_one_game_out[str(seed)] = {
            "reply_count_sum": correlation([float(r["reply_count_sum"]) for r in subset], nodes),
            "candidate_slate_size": correlation([float(r["candidate_slate_size"]) for r in subset], nodes),
        }
    delta = (abs(correlations["reply_count_sum"]) - abs(correlations["candidate_slate_size"])
             if correlations["reply_count_sum"] is not None and correlations["candidate_slate_size"] is not None else None)
    result = {
        "experiment_id": "M-450", "status": "COMPLETE", "split": "fresh-validation",
        "m447_validation_reopened": False, "test_split_opened": False,
        "selected_rows": len(measurements), "eligible_game_groups": len(seeds), "input_sha256": input_hashes,
        "elapsed_seconds": round(time.monotonic() - started, 3),
        "descriptive_spearman_vs_exact_nodes": correlations,
        "primary_rho_difference": delta,
        "leave_one_game_out": leave_one_game_out,
        "primary_hypothesis_pass": (correlations["reply_count_sum"] is not None and
                                     correlations["reply_count_sum"] > 0 and delta is not None and delta >= 0.10),
        "rows": measurements,
    }
    OUTPUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--preflight", action="store_true")
    args = parser.parse_args()
    print(json.dumps(run(args.preflight), indent=2))
