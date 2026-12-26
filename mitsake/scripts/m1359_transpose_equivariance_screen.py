"""M1359 action-level main-diagonal transpose equivariance screen."""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble/AI_Vault/experiments"
PR = EXP / "M1359_transpose_equivariance_preregistration.md"
FREEZE = EXP / "M1359_source_freeze.json"
SMOKE = EXP / "M1359_smoke.json"
OUT = EXP / "M1359_action_screen.json"
sys.path.insert(0, str(ROOT))

from scrabble_engine.agents import SearchAgent
from scrabble_engine.board import Board
from scrabble_engine.game import Game, PublicView
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_plays, pass_move
from scrabble_engine.native_bridge import native_best_play


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def move_key(move):
    return (move.kind, tuple(sorted((int(p.row), int(p.col), str(p.letter), bool(p.is_blank)) for p in move.placements)), tuple(move.exchange))


def transposed_key(key):
    kind, placements, exchange = key
    return (kind, tuple(sorted((col, row, letter, blank) for row, col, letter, blank in placements)), exchange)


def transpose_view(view):
    board = Board()
    for row in range(15):
        for col in range(15):
            tile = view.board.grid[row][col]
            if tile is not None:
                board.grid[col][row] = tile
    board.sync_placed_count()
    return PublicView(board=board, rack=view.rack, unseen=view.unseen.copy(),
                      opponent_rack_size=view.opponent_rack_size, bag_count=view.bag_count,
                      scores=view.scores, player=view.player, lexicon=view.lexicon,
                      endgame_mode=view.endgame_mode, consecutive_zeros=view.consecutive_zeros)


def collect(seed, lexicon):
    game = Game.new(lexicon, seed=seed, endgame_mode="wespa_double")
    for ply in range(120):
        if game.over:
            return None
        view = game.public_view()
        if view.player == 0 and view.bag_count >= 15 and view.board.tile_count() >= 10 and len(view.rack) + view.opponent_rack_size > 6:
            return {"seed": seed, "ply": ply, "view": view}
        move = native_best_play(game.board, game.racks[game.turn], lexicon).best
        game.apply(move if move is not None else pass_move())
    return None


def choose(view, root_seed):
    agent = SearchAgent(seed=root_seed, candidates=6, trials=4, rollout_depth=1,
                        rollout_depth_ms_cap=2000.0, candidate_pool="equity",
                        reply_eval="max_score", rollout_utility="legacy", exact_endgame=True,
                        exact_endgame_tile_threshold=6, reject_score_sacrifice_override=True,
                        total_decision_deadline_ms=2000.0, search_cooperative_movegen_deadline=True,
                        search_decision_deadline_reserve_ms=20.0, decision_trace=True)
    started = time.perf_counter()
    move = agent.choose(view)
    elapsed = (time.perf_counter() - started) * 1000.0
    if move is None or elapsed > 2050:
        raise RuntimeError(f"M1359 missing/over-clock decision ({elapsed:.3f}ms)")
    stats = agent.last_stats
    return {"key": move_key(move), "score": int(move.score), "elapsed_ms": elapsed,
            "full": int(getattr(stats, "depth2_trials_full", 0)),
            "simulations": int(getattr(stats, "simulations", 0))}


def main():
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    lexicon = get_cached_lexicon(default_lexicon_path())
    if not FREEZE.exists():
        if SMOKE.exists() or OUT.exists():
            raise RuntimeError("M1359 outputs exist before freeze")
        import scrabble_native
        paths = [Path(__file__).resolve(), PR, ROOT / "scripts/m1358_budget_transfer_screen.py",
                 ROOT / "scrabble_engine/agents.py", ROOT / "scrabble_engine/game.py",
                 ROOT / "scrabble_engine/board.py", ROOT / "scrabble_engine/moves.py",
                 ROOT / "scrabble_native/src/search.rs", ROOT / "scrabble_native/src/lib.rs",
                 default_lexicon_path(), Path(scrabble_native.__file__).resolve()]
        FREEZE.write_text(json.dumps({"experiment": "M1359", "git_head": subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=REPO, check=True, capture_output=True, text=True).stdout.strip(),
            "sha256": {str(p.relative_to(REPO)).replace("\\", "/"): sha(p) for p in paths},
            "smoke_seed_range": [13590001, 13590008], "holdout_seed_range": [13590101, 13590180]}, indent=2) + "\n", encoding="utf-8")
    seed_range = range(13590001, 13590009) if args.smoke else range(13590101, 13590181)
    target = 1 if args.smoke else 20
    roots = []
    for seed in seed_range:
        root = collect(seed, lexicon)
        if root is not None:
            roots.append(root)
            if len(roots) >= target:
                break
    if len(roots) != target:
        raise RuntimeError(f"M1359 expected {target} fresh roots, found {len(roots)}")
    if (args.smoke and SMOKE.exists()) or (not args.smoke and OUT.exists()):
        raise RuntimeError("refusing M1359 overwrite")
    rows = []
    for root in roots:
        view, transposed = root["view"], transpose_view(root["view"])
        base_plays = generate_plays(view.board, view.rack, lexicon)
        trans_plays = generate_plays(transposed.board, transposed.rack, lexicon)
        base_set = {(move_key(move), int(move.score)) for move in base_plays}
        trans_back = {(transposed_key(move_key(move)), int(move.score)) for move in trans_plays}
        parity = base_set == trans_back
        seed = int(hashlib.sha256(f"M1359:rng:{root['seed']}:{root['ply']}".encode()).hexdigest()[:16], 16)
        base = choose(view, seed)
        other = choose(transposed, seed)
        mapped = transposed_key(other["key"])
        row = {"seed": root["seed"], "ply": root["ply"], "move_set_parity": parity,
               "base": base, "transposed": other, "mapped_action_equal": base["key"] == mapped,
               "mapped_score_delta": base["score"] - other["score"],
               "different_unequal_score": base["key"] != mapped and base["score"] != other["score"]}
        rows.append(row)
    if args.smoke:
        payload = {"experiment": "M1359", "stage": "SMOKE_PASS" if rows[0]["move_set_parity"] else "SMOKE_FAIL",
                   "root": {k: v for k, v in rows[0].items() if k not in ("base", "transposed")},
                   "outcomes_read": False}
        SMOKE.write_text(json.dumps(payload, indent=2, allow_nan=False) + "\n", encoding="utf-8")
        print(json.dumps(payload, indent=2), flush=True)
        if payload["stage"] != "SMOKE_PASS":
            raise SystemExit(1)
        return
    if not SMOKE.exists() or json.loads(SMOKE.read_text(encoding="utf-8-sig"))["stage"] != "SMOKE_PASS":
        raise RuntimeError("M1359 smoke must pass")
    mismatches = sum(not row["move_set_parity"] for row in rows)
    changed = sum(not row["mapped_action_equal"] for row in rows)
    unequal = sum(row["different_unequal_score"] for row in rows)
    advance = changed >= 4 and unequal >= 2
    payload = {"experiment": "M1359", "stage": "ADVANCE_TO_TERMINAL" if advance else "CLOSE_ACTION_SCREEN",
               "roots": len(rows), "move_set_mismatches": mismatches,
               "mapped_choice_differences": changed, "unequal_score_differences": unequal,
               "max_decision_ms": max(max(r["base"]["elapsed_ms"], r["transposed"]["elapsed_ms"]) for r in rows),
               "outcomes_read": False, "official_seeds_used": False, "rows": rows}
    OUT.write_text(json.dumps(payload, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in payload.items() if k != "rows"}, indent=2), flush=True)


if __name__ == "__main__":
    main()
