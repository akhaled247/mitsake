#!/usr/bin/env python3
"""M-957 fresh public-state 8-trial root-value uncertainty diagnostic.

M948 helpers (restore, sample_worlds, native diagnostic call shape, reply_costs)
are reimplemented here after verifying identical call semantics. This script does
not invoke m948_shared_public_reply_ranking.py (hardcoded 9481001-9481020 and a
24/24 union ranking protocol).
"""
from __future__ import annotations

import argparse
import collections
import hashlib
import json
import math
import platform
import random
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PACKAGE = ROOT / "mitsake"
sys.path.insert(0, str(PACKAGE))

SEEDS = tuple(range(20298795, 20298815))
N_WORLDS = 48
N_BLOCKS = 6
BLOCK_SIZE = 8
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments/M-957"
PROTOCOL = ROOT / "ai-vault-scrabble/AI_Vault/experiments/M-957_root_value_uncertainty_preregistration.md"
SOURCE_FILES = (
    "mitsake/scrabble_engine/agents.py",
    "mitsake/scrabble_engine/evaluate.py",
    "mitsake/scrabble_engine/game.py",
    "mitsake/scrabble_engine/moves.py",
    "mitsake/scrabble_engine/native_bridge.py",
    "mitsake/scrabble_engine/search_sampling.py",
    "mitsake/scrabble_native/src/search.rs",
    "mitsake/scripts/m957_root_value_uncertainty.py",
    "mitsake/scripts/m957_analyze_root_value_uncertainty.py",
    "ai-vault-scrabble/AI_Vault/experiments/M-957_root_value_uncertainty_preregistration.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-957_seed_reservation.json",
    "mitsake/lexicons/nwl23.txt",
)


def sha(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as file:
        for block in iter(lambda: file.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def move_key(move) -> tuple:
    return tuple(sorted((p.row, p.col, p.letter, bool(p.is_blank)) for p in move.placements))


def root_id(move) -> str:
    parts = []
    for p in move.placements:
        parts.append(f"({p.row}, {p.col}, {LETTERS.index(p.letter)}, {str(bool(p.is_blank)).lower()})")
    return "[" + ", ".join(parts) + "]"


def write_freeze(path: Path) -> None:
    from scrabble_engine.lexicon import default_lexicon_path
    import scrabble_native

    module = getattr(scrabble_native, "scrabble_native", scrabble_native)
    extension = Path(module.__file__).resolve()
    lexicon_path = default_lexicon_path()
    payload = {
        "experiment_id": "M-957",
        "status": "FROZEN_NOT_INVOKED",
        "git_head": "e72ac1e086de7fa65fa07970a771132f2d348253",
        "search_rs_identity": "working_tree_dirty_not_HEAD",
        "protocol_sha256": sha(PROTOCOL),
        "lexicon_sha256": sha(lexicon_path),
        "extension_path": str(extension),
        "extension_sha256": sha(extension),
        "positions_sha256": None,
        "platform": platform.platform(),
        "python": sys.version,
        "machine": platform.machine(),
        "logical_cpu_count": None,
        "source_sha256": {name: sha(ROOT / name) for name in SOURCE_FILES},
        "m948_runner_not_invoked": True,
        "native_api": "diagnostic_legacy_depth2_trial_values",
        "native_call_semantics": "M948-verified pack_board_cells/_rack_counts/unseen/worlds/root_keys/rng_states/True",
    }
    try:
        import os

        payload["logical_cpu_count"] = os.cpu_count()
    except Exception:
        pass
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"freeze": str(path), "protocol_sha256": payload["protocol_sha256"], "search_rs": payload["source_sha256"]["mitsake/scrabble_native/src/search.rs"]}, sort_keys=True))


def collect(path: Path) -> None:
    from scrabble_engine.agents import GreedyAgent
    from scrabble_engine.game import Game
    from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon

    lexicon_path = default_lexicon_path()
    lexicon = get_cached_lexicon(str(lexicon_path))
    rows = []
    for seed in SEEDS:
        game = Game.new(lexicon, seed=seed)
        greedy = GreedyAgent()
        for _ in range(12):
            if game.over:
                break
            game.apply(greedy.choose(game.public_view()))
        if game.over:
            raise RuntimeError(f"seed {seed} ended before requested state; no replacement")
        view = game.public_view()
        rows.append({
            "seed": seed,
            "completed_plies": 12,
            "board": [[tile.token() if tile else None for tile in row] for row in view.board.grid],
            "rack": [tile.token() for tile in view.rack],
            "unseen": dict(sorted(view.unseen.items())),
            "opponent_rack_size": view.opponent_rack_size,
            "bag_count": view.bag_count,
            "scores": list(view.scores),
            "player": view.player,
            "endgame_mode": view.endgame_mode,
            "consecutive_zeros": view.consecutive_zeros,
        })
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(json.dumps(row, sort_keys=True) for row in rows) + "\n")
    meta = {
        "experiment_id": "M-957",
        "seeds": list(SEEDS),
        "position_count": len(rows),
        "positions_sha256": sha(path),
        "lexicon_sha256": sha(lexicon_path),
        "collector_sha256": sha(Path(__file__).resolve()),
        "actual_hidden_racks_recorded": False,
    }
    path.with_suffix(".meta.json").write_text(json.dumps(meta, indent=2, sort_keys=True) + "\n")
    print(json.dumps(meta, sort_keys=True))


def restore(row: dict, lexicon):
    from scrabble_engine.board import Board
    from scrabble_engine.game import PublicView
    from scrabble_engine.tiles import Tile

    board = Board()
    for r, line in enumerate(row["board"]):
        for c, token in enumerate(line):
            if token is not None:
                blank = token.islower()
                board.grid[r][c] = Tile(token.upper(), is_blank=blank)
                board._placed_count += 1
    rack = tuple(
        Tile(token.upper() if token != "?" else "?", is_blank=token == "?" or token.islower())
        for token in row["rack"]
    )
    return PublicView(
        board=board,
        rack=rack,
        unseen=collections.Counter(row["unseen"]),
        opponent_rack_size=int(row["opponent_rack_size"]),
        bag_count=int(row["bag_count"]),
        scores=tuple(row["scores"]),
        player=int(row["player"]),
        lexicon=lexicon,
        endgame_mode=row["endgame_mode"],
        consecutive_zeros=int(row["consecutive_zeros"]),
    )


def sample_worlds(view, seed: int, count: int = N_WORLDS):
    pool = [token for token, n in sorted(view.unseen.items()) for _ in range(int(n))]
    worlds, rng_states = [], []
    for i in range(count):
        rng = random.Random(seed * 1000 + i * 2 + 1)
        worlds.append(rng.sample(pool, view.opponent_rack_size))
        rng_states.append(random.Random(seed * 1000 + i * 2 + 2).getstate())
    return worlds, rng_states


def reply_costs(view, candidates, worlds):
    from scrabble_engine.moves import generate_plays_max_score
    from scrabble_engine.tiles import Tile

    out = [[] for _ in candidates]
    after_boards = []
    for move in candidates:
        board = view.board.copy()
        for p in move.placements:
            board.place(p.row, p.col, Tile(p.letter, p.is_blank))
        after_boards.append(board)
    for candidate_i, board in enumerate(after_boards):
        for rack_tokens in worlds:
            rack = [Tile("?", True) if t == "?" else Tile(t) for t in rack_tokens]
            reply = generate_plays_max_score(board, rack, view.lexicon)
            out[candidate_i].append(float(reply.max_score if reply.count else 0))
    return out


def evaluate(positions: Path, output: Path, expected_count: int = 20) -> None:
    import scrabble_native
    from scrabble_engine.agents import SearchAgent
    from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
    from scrabble_engine.moves import generate_plays, notation
    from scrabble_engine.native_bridge import _ensure_trie, _rack_counts, pack_board_cells
    from scrabble_engine.tiles import LETTERS as _LETTERS

    global LETTERS
    LETTERS = _LETTERS

    lexicon_path = default_lexicon_path()
    lexicon = get_cached_lexicon(str(lexicon_path))
    pos_rows = [json.loads(line) for line in positions.read_text().splitlines() if line]
    meta_path = positions.with_suffix(".meta.json")
    meta = json.loads(meta_path.read_text())
    if len(pos_rows) != expected_count or sha(positions) != meta["positions_sha256"]:
        raise RuntimeError("position panel count/hash integrity failure")
    if meta["lexicon_sha256"] != sha(lexicon_path):
        raise RuntimeError("NWL23 lexicon hash mismatch")
    if [int(r["seed"]) for r in pos_rows] != list(SEEDS)[:expected_count]:
        raise RuntimeError("seed order/panel mismatch")
    module = getattr(scrabble_native, "scrabble_native", scrabble_native)
    extension = Path(module.__file__).resolve()
    results = []
    started_panel = time.perf_counter()
    for row in pos_rows:
        t0 = time.perf_counter()
        view = restore(row, lexicon)
        _ensure_trie(view.lexicon)
        all_plays = generate_plays(view.board, view.rack, view.lexicon)
        if not all_plays:
            raise RuntimeError(f"seed {row['seed']} has no legal root moves")
        agent = SearchAgent(
            seed=int(row["seed"]) + 957000,
            candidates=12,
            trials=8,
            rollout_depth=2,
            rollout_depth_ms_cap=6000.0,
            candidate_pool="equity_score_union",
            depth2_inner_eval="score",
            depth2_objective="spread",
            depth2_transition="legacy",
            search_depth2_allocator="uniform",
            decision_trace=True,
        )
        production_move = agent.choose(view)
        diag = agent.last_decision_diagnostics
        if not diag or diag.get("cap_hit"):
            raise RuntimeError(f"seed {row['seed']} production search incomplete")
        by_root = {root_id(move): move for move in all_plays}
        production_roots = [candidate["root_id"] for candidate in diag["candidates"]]
        if any(root not in by_root for root in production_roots):
            raise RuntimeError(f"seed {row['seed']} production support identity failed to map")
        production_support = [by_root[root] for root in production_roots]
        production_selected_id = root_id(production_move)
        if production_selected_id not in by_root:
            raise RuntimeError(f"seed {row['seed']} selected action is absent from legal roots")
        if move_key(production_move) not in {move_key(m) for m in production_support}:
            raise RuntimeError(f"seed {row['seed']} selected action is absent from production support")
        worlds, rng_states = sample_worlds(view, int(row["seed"]))
        if any(len(w) != view.opponent_rack_size for w in worlds) or len(worlds) != N_WORLDS:
            raise RuntimeError(f"seed {row['seed']} world construction failure")
        root_keys = [
            [(p.row, p.col, LETTERS.index(p.letter), bool(p.is_blank)) for p in move.placements]
            for move in production_support
        ]
        unseen = sorted((str(token), int(n)) for token, n in view.unseen.items() if n)
        values = scrabble_native.diagnostic_legacy_depth2_trial_values(
            pack_board_cells(view.board),
            _rack_counts(view.rack),
            unseen,
            worlds,
            root_keys,
            rng_states,
            True,
        )
        if len(values) != len(production_support) or any(len(row_values) != N_WORLDS for row_values in values):
            raise RuntimeError(f"seed {row['seed']} native batch shape failure")
        if any(not all(math.isfinite(float(v)) for v in row_values) for row_values in values):
            raise RuntimeError(f"seed {row['seed']} non-finite native value")
        replies = reply_costs(view, production_support, worlds)
        if any(len(r) != N_WORLDS or any(not math.isfinite(x) for x in r) for r in replies):
            raise RuntimeError(f"seed {row['seed']} reply-score integrity failure")
        elapsed = time.perf_counter() - t0
        results.append({
            "seed": int(row["seed"]),
            "board_tiles": sum(token is not None for line in row["board"] for token in line),
            "bag_count": int(row["bag_count"]),
            "legal_root_count": len(all_plays),
            "production_root_count": len(production_support),
            "production_move": notation(view.board, production_move),
            "production_selected_index": next(
                i for i, move in enumerate(production_support) if move_key(move) == move_key(production_move)
            ),
            "elapsed_seconds": elapsed,
            "completed": True,
            "cap_hit": bool(diag.get("cap_hit")),
            "candidate_rows": [
                {
                    "index": i,
                    "root_id": root_id(move),
                    "notation": notation(view.board, move),
                    "score": move.score,
                    "world_values": list(map(float, values[i])),
                    "world_reply_scores": replies[i],
                }
                for i, move in enumerate(production_support)
            ],
        })
        print(json.dumps({"seed": int(row["seed"]), "elapsed_seconds": elapsed, "support": len(production_support), "legal": len(all_plays)}))
    out = {
        "experiment_id": "M-957",
        "scope": "preregistered_panel" if expected_count == 20 else "focused_validation",
        "n_worlds": N_WORLDS,
        "n_blocks": N_BLOCKS,
        "block_size": BLOCK_SIZE,
        "positions_sha256": sha(positions),
        "lexicon_sha256": sha(lexicon_path),
        "extension_path": str(extension),
        "extension_sha256": sha(extension),
        "source_sha256": {name: sha(ROOT / name) for name in SOURCE_FILES},
        "platform": platform.platform(),
        "elapsed_seconds": time.perf_counter() - started_panel,
        "results": results,
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(out, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"positions": len(results), "extension_sha256": out["extension_sha256"], "elapsed_seconds": out["elapsed_seconds"]}))


def smoke() -> None:
    """Seedless native API smoke: tiny lexicon, no reserved seeds, no NWL23 file read for values."""
    import scrabble_native
    from collections import Counter
    from scrabble_engine.board import Board
    from scrabble_engine.game import ENDGAME_DOUBLE, PublicView
    from scrabble_engine.lexicon import Lexicon
    from scrabble_engine.moves import generate_plays
    from scrabble_engine.native_bridge import _ensure_trie, _rack_counts, pack_board_cells
    from scrabble_engine.tiles import LETTERS as _LETTERS, Tile

    lexicon = Lexicon(["AT", "TA", "ATE", "ETA", "RAT", "TAR", "ART", "AR", "ER", "RE"])
    rack = tuple(Tile(t) for t in "ATE")
    opponent = list("RAT")
    view = PublicView(
        board=Board(),
        rack=rack,
        unseen=Counter(opponent + list("ER")),
        opponent_rack_size=3,
        bag_count=2,
        scores=(0, 0),
        player=0,
        lexicon=lexicon,
        endgame_mode=ENDGAME_DOUBLE,
        consecutive_zeros=0,
    )
    plays = generate_plays(view.board, view.rack, lexicon)
    if not plays:
        raise RuntimeError("smoke: no plays")
    _ensure_trie(lexicon)
    support = plays[: min(3, len(plays))]
    worlds, rng_states = sample_worlds(view, seed=77, count=8)
    root_keys = [
        [(p.row, p.col, _LETTERS.index(p.letter), bool(p.is_blank)) for p in move.placements]
        for move in support
    ]
    unseen = sorted((str(token), int(n)) for token, n in view.unseen.items() if n)
    values = scrabble_native.diagnostic_legacy_depth2_trial_values(
        pack_board_cells(view.board),
        _rack_counts(view.rack),
        unseen,
        worlds,
        root_keys,
        rng_states,
        True,
    )
    if len(values) != len(support) or any(len(row) != 8 for row in values):
        raise RuntimeError("smoke: native shape")
    if any(not math.isfinite(float(v)) for row in values for v in row):
        raise RuntimeError("smoke: non-finite")
    print(json.dumps({"smoke": "PASS", "support": len(support), "worlds": 8}))


def record_positions_hash(freeze_path: Path, positions: Path) -> None:
    freeze = json.loads(freeze_path.read_text())
    freeze["positions_sha256"] = sha(positions)
    freeze["positions_meta_sha256"] = sha(positions.with_suffix(".meta.json"))
    freeze_path.write_text(json.dumps(freeze, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"positions_sha256": freeze["positions_sha256"]}))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--freeze", type=Path)
    parser.add_argument("--collect", type=Path)
    parser.add_argument("--record-positions-hash", action="store_true")
    parser.add_argument("--positions", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--expected-count", type=int, default=20)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    if args.smoke:
        smoke()
        return
    if args.collect:
        collect(args.collect)
        return
    if args.record_positions_hash:
        if args.positions is None:
            parser.error("--positions is required with --record-positions-hash")
        record_positions_hash(args.freeze or EXP / "source_freeze.json", args.positions)
        return
    if args.freeze:
        write_freeze(args.freeze)
        return
    if args.positions is None or args.output is None:
        parser.error("--positions and --output are required unless --freeze/--collect/--smoke")
    evaluate(args.positions, args.output, expected_count=args.expected_count)


if __name__ == "__main__":
    LETTERS = None  # filled in evaluate
    from scrabble_engine.tiles import LETTERS as _L

    LETTERS = _L
    main()
