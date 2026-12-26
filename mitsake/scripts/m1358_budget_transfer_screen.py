"""M1358 bounded early/midgame depth-two cap feasibility screen."""
from __future__ import annotations

import hashlib
import json
import statistics
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble/AI_Vault/experiments"
PR = EXP / "M1358_budget_transfer_feasibility_preregistration.md"
FREEZE = EXP / "M1358_source_freeze.json"
SMOKE = EXP / "M1358_smoke.json"
OUT = EXP / "M1358_action_screen.json"
sys.path.insert(0, str(ROOT))

from scrabble_engine.agents import SearchAgent
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import pass_move, notation
from scrabble_engine.native_bridge import native_best_play


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def key(move):
    return {
        "kind": str(move.kind),
        "placements": [[int(p.row), int(p.col), str(p.letter), bool(p.is_blank)] for p in move.placements],
        "exchange": [t.token() for t in getattr(move, "exchange", ())],
    }


def view_json(view):
    return {
        "board": [[None if tile is None else tile.token() for tile in row] for row in view.board.grid],
        "rack": sorted(tile.token() for tile in view.rack),
        "unseen": dict(view.unseen),
        "opponent_rack_size": int(view.opponent_rack_size),
        "bag_count": int(view.bag_count),
        "scores": [int(x) for x in view.scores],
        "player": int(view.player),
        "endgame_mode": view.endgame_mode,
        "consecutive_zeros": int(view.consecutive_zeros),
    }


def collect(seed: int, lexicon):
    game = Game.new(lexicon, seed=seed, endgame_mode="wespa_double")
    for ply in range(120):
        if game.over:
            return None
        view = game.public_view()
        if view.player == 0 and view.bag_count >= 15 and view.board.tile_count() >= 10:
            if len(view.rack) + view.opponent_rack_size <= 6:
                move = native_best_play(game.board, game.racks[game.turn], lexicon).best
                game.apply(move if move is not None else pass_move())
                continue
            return {"seed": seed, "ply": ply, "view": view}
        move = native_best_play(game.board, game.racks[game.turn], lexicon).best
        game.apply(move if move is not None else pass_move())
    return None


def call(root, cap_ms: float):
    seed = int(hashlib.sha256(f"M1358:rng:{root['seed']}:{root['ply']}".encode()).hexdigest()[:16], 16)
    agent = SearchAgent(
        seed=seed, candidates=12, trials=8, rollout_depth=2,
        rollout_depth_ms_cap=cap_ms, candidate_pool="equity4_score8_capfill",
        reply_eval="max_score", rollout_utility="legacy", exact_endgame=True,
        exact_endgame_tile_threshold=6, reject_score_sacrifice_override=True,
        total_decision_deadline_ms=2000.0, search_cooperative_movegen_deadline=True,
        search_decision_deadline_reserve_ms=20.0, decision_trace=True,
    )
    cpu = time.process_time()
    started = time.perf_counter()
    move = agent.choose(root["view"])
    elapsed = (time.perf_counter() - started) * 1000.0
    cpu_ms = (time.process_time() - cpu) * 1000.0
    if move is None or elapsed > 2050.0:
        raise RuntimeError(f"M1358 decision missing/over clock: {elapsed:.3f}ms")
    stats = agent.last_stats
    return {
        "action": key(move), "notation": notation(root["view"].board, move),
        "elapsed_ms": elapsed, "cpu_ms": cpu_ms,
        "full": int(getattr(stats, "depth2_trials_full", 0)),
        "fallback": int(getattr(stats, "depth2_trials_fallback_depth1", 0)),
        "cap_hit": bool(getattr(stats, "depth2_cap_hit", False)),
    }


def freeze():
    import scrabble_native
    paths = [Path(__file__).resolve(), PR, ROOT / "scrabble_engine/agents.py",
             ROOT / "scrabble_engine/game.py", ROOT / "scrabble_engine/native_bridge.py",
             ROOT / "scrabble_native/src/search.rs", ROOT / "scrabble_native/src/lib.rs",
             default_lexicon_path(), Path(scrabble_native.__file__).resolve(),
             next(Path(scrabble_native.__file__).resolve().parent.glob("scrabble_native*.pyd"))]
    return {
        "experiment": "M1358", "stage": "FROZEN_BEFORE_SMOKE",
        "git_head": subprocess.run(["git", "rev-parse", "HEAD"], cwd=REPO, check=True,
                                    capture_output=True, text=True).stdout.strip(),
        "sha256": {str(path.relative_to(REPO)).replace("\\", "/"): digest(path) for path in paths},
        "smoke_seed": 13580001, "holdout_seeds": [13580101, 13580180],
    }


def main():
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    if not FREEZE.exists():
        if SMOKE.exists() or OUT.exists():
            raise RuntimeError("M1358 outputs exist before freeze")
        FREEZE.write_text(json.dumps(freeze(), indent=2) + "\n", encoding="utf-8")
    lexicon = get_cached_lexicon(default_lexicon_path())
    seeds = range(13580001, 13580009) if args.smoke else range(13580101, 13580181)
    roots = []
    for seed in seeds:
        root = collect(seed, lexicon)
        if root is not None:
            roots.append(root)
            if len(roots) == (1 if args.smoke else 20):
                break
    if len(roots) != (1 if args.smoke else 20):
        raise RuntimeError(f"expected root cohort unavailable; found {len(roots)}")
    if args.smoke:
        if SMOKE.exists():
            raise RuntimeError("refusing smoke overwrite")
        control, candidate = call(roots[0], 1200.0), call(roots[0], 1800.0)
        payload = {"experiment": "M1358", "stage": "SMOKE_PASS", "root_seed": roots[0]["seed"],
                   "ply": roots[0]["ply"], "control": control, "candidate": candidate,
                   "legal_action_present": bool(control["action"] and candidate["action"]),
                   "outcomes_read": False}
        SMOKE.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(payload, indent=2), flush=True)
        return
    if not SMOKE.exists() or json.loads(SMOKE.read_text(encoding="utf-8-sig"))["stage"] != "SMOKE_PASS":
        raise RuntimeError("M1358 smoke must pass")
    if OUT.exists():
        raise RuntimeError("refusing screen overwrite")
    rows = []
    started = time.perf_counter()
    for root in roots:
        order = (1200.0, 1800.0) if int(hashlib.sha256(f"{root['seed']}:{root['ply']}".encode()).hexdigest()[:2], 16) % 2 == 0 else (1800.0, 1200.0)
        calls = {str(cap): call(root, cap) for cap in order}
        control, candidate = calls["1200.0"], calls["1800.0"]
        rows.append({"seed": root["seed"], "ply": root["ply"], "root_hash": hashlib.sha256(f"M1358:{root['seed']}:{root['ply']}".encode()).hexdigest(),
                     "view": view_json(root["view"]), "calls": calls,
                     "changed": control["action"] != candidate["action"],
                     "additional_wall_ms": candidate["elapsed_ms"] - control["elapsed_ms"]})
    control_full = sum(row["calls"]["1200.0"]["full"] for row in rows)
    candidate_full = sum(row["calls"]["1800.0"]["full"] for row in rows)
    extra = [row["additional_wall_ms"] for row in rows]
    median_extra = statistics.median(extra)
    gate = sum(row["changed"] for row in rows) >= 4 and candidate_full >= 1.2 * control_full and 300 <= median_extra <= 700
    payload = {"experiment": "M1358", "stage": "ADVANCE_TO_FRESH_TERMINAL" if gate else "CLOSE_NO_TRANSFER_VALUE_GATE",
               "roots": len(rows), "changed_actions": sum(row["changed"] for row in rows),
               "control_full_calls": control_full, "candidate_full_calls": candidate_full,
               "full_call_ratio": candidate_full / control_full if control_full else None,
               "median_additional_wall_ms": median_extra, "max_decision_ms": max(c["elapsed_ms"] for r in rows for c in r["calls"].values()),
               "gate": gate, "outcomes_read": False, "official_seeds_used": False,
               "roots_data": rows, "elapsed_seconds": time.perf_counter() - started}
    OUT.write_text(json.dumps(payload, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in payload.items() if k != "roots_data"}, indent=2), flush=True)


if __name__ == "__main__":
    main()
