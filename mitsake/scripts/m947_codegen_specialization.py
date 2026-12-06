#!/usr/bin/env python3
"""Collect and time the preregistered M947 depth-two specialization panel."""
from __future__ import annotations

import argparse
import collections
import hashlib
import json
import os
import platform
import random
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PACKAGE = ROOT / "mitsake"
sys.path.insert(0, str(PACKAGE))

from scrabble_engine.agents import GreedyAgent, SearchAgent
from scrabble_engine.board import Board
from scrabble_engine.game import Game, PublicView
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import notation
from scrabble_engine.tiles import Tile

SEEDS = tuple(range(9471001, 9471021))
ARM = os.environ.get("M947_ARM", "unspecified")


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for block in iter(lambda: source.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def view_record(view: PublicView, seed: int) -> dict:
    return {
        "seed": seed,
        "ply": 12,
        "board": [[tile.token() if tile else None for tile in row] for row in view.board.grid],
        "rack": [tile.token() for tile in view.rack],
        "unseen": dict(sorted(view.unseen.items())),
        "opponent_rack_size": view.opponent_rack_size,
        "bag_count": view.bag_count,
        "scores": list(view.scores),
        "player": view.player,
        "endgame_mode": view.endgame_mode,
        "consecutive_zeros": view.consecutive_zeros,
    }


def collect(output: Path) -> None:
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
            raise RuntimeError(f"seed {seed} ended before ply 12; no replacement allowed")
        rows.append(view_record(game.public_view(), seed))
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text("\n".join(json.dumps(row, sort_keys=True) for row in rows) + "\n")
    meta = {
        "seeds": list(SEEDS),
        "position_count": len(rows),
        "lexicon_path": str(lexicon_path),
        "lexicon_sha256": sha256(lexicon_path),
        "positions_sha256": sha256(output),
        "collector_script_sha256": sha256(Path(__file__).resolve()),
    }
    output.with_suffix(".meta.json").write_text(json.dumps(meta, indent=2, sort_keys=True) + "\n")
    print(json.dumps(meta, sort_keys=True))


def restore_view(row: dict, lexicon) -> PublicView:
    board = Board()
    for r, line in enumerate(row["board"]):
        for c, token in enumerate(line):
            if token is not None:
                blank = token.islower()
                board.grid[r][c] = Tile(token.upper(), is_blank=blank)
                board._placed_count += 1
    rack = tuple(Tile(token.upper() if token != "?" else "?", is_blank=token == "?" or token.islower()) for token in row["rack"])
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


def benchmark(positions: Path, output: Path, repetitions: int, warmups: int) -> None:
    import scrabble_native

    lexicon_path = default_lexicon_path()
    lexicon = get_cached_lexicon(str(lexicon_path))
    module = getattr(scrabble_native, "scrabble_native", scrabble_native)
    extension_path = Path(module.__file__).resolve()
    rows = [json.loads(line) for line in positions.read_text().splitlines() if line]
    position_meta = json.loads(positions.with_suffix(".meta.json").read_text())
    if len(rows) != 20 or position_meta["positions_sha256"] != sha256(positions):
        raise RuntimeError("M947 position panel failed count/hash integrity")
    # Rotate the second arm's execution order by one position as preregistered.
    if ARM.lower() in ("treatment", "const_generic", "specialized"):
        rows = rows[1:] + rows[:1]
    results = []
    for row in rows:
        view = restore_view(row, lexicon)
        seed = 9473000 + int(row["seed"] - SEEDS[0])
        samples = []
        notation_values = []
        cap_hits = []
        for rep in range(warmups + repetitions):
            agent = SearchAgent(
                seed=seed,
                candidates=12,
                trials=8,
                rollout_depth=2,
                rollout_depth_ms_cap=6000.0,
                candidate_pool="equity_score_union",
                depth2_inner_eval="score",
                depth2_objective="spread",
                depth2_transition="legacy",
                search_depth2_allocator="uniform",
                decision_trace=False,
            )
            started = time.perf_counter_ns()
            move = agent.choose(view)
            elapsed = time.perf_counter_ns() - started
            if rep >= warmups:
                samples.append(elapsed)
                notation_values.append(notation(view.board, move))
                cap_hits.append(bool(agent.last_stats.depth2_cap_hit))
        results.append({
            "seed": row["seed"],
            "samples_ns": samples,
            "moves": notation_values,
            "cap_hits": cap_hits,
        })
    output.parent.mkdir(parents=True, exist_ok=True)
    result = {
        "experiment_id": "M-947",
        "arm": ARM,
        "repetitions": repetitions,
        "warmups": warmups,
        "position_panel_sha256": sha256(positions),
        "lexicon_sha256": sha256(lexicon_path),
        "script_sha256": sha256(Path(__file__).resolve()),
        "search_source_sha256": sha256(ROOT / "mitsake/scrabble_native/src/search.rs"),
        "extension_path": str(extension_path),
        "extension_sha256": sha256(extension_path),
        "python": sys.version,
        "platform": platform.platform(),
        "machine": platform.machine(),
        "logical_cpu_count": os.cpu_count(),
        "rustc_version": os.environ.get("M947_RUSTC_VERSION"),
        "positions": results,
    }
    output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"arm": ARM, "positions": len(results), "extension_sha256": result["extension_sha256"]}))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--collect", type=Path)
    parser.add_argument("--positions", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--repetitions", type=int, default=10)
    parser.add_argument("--warmups", type=int, default=2)
    args = parser.parse_args()
    if args.collect:
        collect(args.collect)
    else:
        if args.positions is None or args.output is None:
            parser.error("--positions and --output are required unless --collect is used")
        benchmark(args.positions, args.output, args.repetitions, args.warmups)


if __name__ == "__main__":
    main()
