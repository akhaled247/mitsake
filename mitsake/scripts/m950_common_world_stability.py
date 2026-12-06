#!/usr/bin/env python3
"""Collect fresh public states and compare paired vs independent rack sampling."""
from __future__ import annotations

import argparse
import collections
import hashlib
import json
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
from scrabble_engine.moves import generate_plays, notation
from scrabble_engine.native_bridge import _ensure_trie, _rack_counts, pack_board_cells
from scrabble_engine.tiles import LETTERS, Tile

SEEDS = tuple(range(9501001, 9501021))
MODES = (("independent", False), ("common_world", True))


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def root_id(move) -> str:
    parts = [f"({p.row}, {p.col}, {LETTERS.index(p.letter)}, {str(bool(p.is_blank)).lower()})" for p in move.placements]
    return "[" + ", ".join(parts) + "]"


def collect(path: Path) -> None:
    lexicon_path = default_lexicon_path()
    lexicon = get_cached_lexicon(str(lexicon_path))
    positions = []
    for seed in SEEDS:
        game = Game.new(lexicon, seed=seed)
        greedy = GreedyAgent()
        for _ in range(12):
            if game.over:
                break
            game.apply(greedy.choose(game.public_view()))
        if game.over:
            raise RuntimeError(f"seed {seed} ended before ply 12; no replacement")
        view = game.public_view()
        positions.append({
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
    path.write_text("\n".join(json.dumps(x, sort_keys=True) for x in positions) + "\n")
    meta = {
        "experiment_id": "M-950",
        "seeds": list(SEEDS),
        "position_count": len(positions),
        "positions_sha256": sha(path),
        "lexicon_sha256": sha(lexicon_path),
        "collector_sha256": sha(Path(__file__).resolve()),
    }
    path.with_suffix(".meta.json").write_text(json.dumps(meta, indent=2, sort_keys=True) + "\n")
    print(json.dumps(meta, sort_keys=True))


def restore(row: dict, lexicon) -> PublicView:
    board = Board()
    for r, line in enumerate(row["board"]):
        for c, token in enumerate(line):
            if token is not None:
                board.grid[r][c] = Tile(token.upper(), is_blank=token.islower())
                board._placed_count += 1
    rack = tuple(Tile("?" if t == "?" else t.upper(), is_blank=(t == "?" or t.islower())) for t in row["rack"])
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


def sample_holdout_worlds(view: PublicView, seed: int, count: int = 64):
    import random
    import scrabble_native

    pool = [token for token, n in sorted(view.unseen.items()) for _ in range(int(n))]
    worlds, states = [], []
    for i in range(count):
        rack_rng = random.Random(seed * 1000 + 1_000_003 + i * 2)
        worlds.append(rack_rng.sample(pool, view.opponent_rack_size))
        evaluator_rng = random.Random(seed * 1000 + 1_000_004 + i * 2)
        states.append(evaluator_rng.getstate())
    return worlds, states


def run_one(view: PublicView, seed: int, paired: bool) -> dict:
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
        pair_trial_samples=paired,
        decision_trace=True,
    )
    started = time.perf_counter_ns()
    move = agent.choose(view)
    elapsed = time.perf_counter_ns() - started
    diag = agent.last_decision_diagnostics
    if not diag or diag.get("cap_hit"):
        raise RuntimeError("search decision was incomplete or capped")
    candidates = diag["candidates"]
    if not candidates or any(int(c["observed_trials"] or 0) != 8 for c in candidates):
        raise RuntimeError("search candidate did not complete exactly eight trials")
    if sum(int(c["observed_trials"]) for c in candidates) != len(candidates) * 8:
        raise RuntimeError("per-root visits do not match fixed work")
    return {
        "selected_root_id": diag["selected_root_id"],
        "selected_notation": diag["selected_notation"] or notation(view.board, move),
        "elapsed_ns": elapsed,
        "roots": candidates,
    }


def reference_values(view: PublicView, seed: int, roots: list[dict], plays: list) -> tuple[dict[str, float], dict[str, list[float]]]:
    import scrabble_native

    _ensure_trie(view.lexicon)
    by_id = {root_id(move): move for move in plays}
    ids = [item["root_id"] for item in roots]
    if len(ids) != len(set(ids)) or any(x not in by_id for x in ids):
        raise RuntimeError("production root support failed exact legal-move mapping")
    moves = [by_id[x] for x in ids]
    root_keys = [[(p.row, p.col, LETTERS.index(p.letter), bool(p.is_blank)) for p in m.placements] for m in moves]
    worlds, rng_states = sample_holdout_worlds(view, seed)
    unseen = sorted((str(token), int(n)) for token, n in view.unseen.items() if n)
    matrix = scrabble_native.diagnostic_legacy_depth2_trial_values(
        pack_board_cells(view.board), _rack_counts(view.rack), unseen,
        worlds, root_keys, rng_states, True,
    )
    if len(matrix) != len(ids) or any(len(row) != 64 for row in matrix):
        raise RuntimeError("heldout reference matrix shape mismatch")
    values = {rid: list(map(float, row)) for rid, row in zip(ids, matrix)}
    if any(not all(__import__("math").isfinite(v) for v in row) for row in values.values()):
        raise RuntimeError("non-finite heldout reference value")
    return {rid: sum(row) / len(row) for rid, row in values.items()}, values


def evaluate(positions_path: Path, output: Path, repetitions: int = 24, expected_positions: int = 20) -> None:
    import scrabble_native

    lexicon_path = default_lexicon_path()
    lexicon = get_cached_lexicon(str(lexicon_path))
    rows = [json.loads(line) for line in positions_path.read_text().splitlines() if line]
    meta = json.loads(positions_path.with_suffix(".meta.json").read_text())
    if len(rows) != expected_positions or sha(positions_path) != meta["positions_sha256"]:
        raise RuntimeError("position panel count/hash failure")
    if meta["lexicon_sha256"] != sha(lexicon_path):
        raise RuntimeError("lexicon hash mismatch")
    module = getattr(scrabble_native, "scrabble_native", scrabble_native)
    extension = Path(module.__file__).resolve()
    out_rows = []
    started = time.perf_counter()
    for position_index, row in enumerate(rows):
        view = restore(row, lexicon)
        plays = generate_plays(view.board, view.rack, view.lexicon)
        if not plays:
            raise RuntimeError(f"seed {row['seed']} has no legal plays")
        pair_rows = []
        support_ids = None
        reference_means = reference_matrix = None
        for replicate in range(repetitions):
            rep_seed = 950300000 + position_index * 100 + replicate
            order = MODES if replicate % 2 == 0 else tuple(reversed(MODES))
            call_result = {}
            for mode, paired in order:
                result = run_one(view, rep_seed, paired)
                ids = [c["root_id"] for c in result["roots"]]
                if support_ids is None:
                    support_ids = ids
                    reference_means, reference_matrix = reference_values(view, int(row["seed"]), result["roots"], plays)
                elif ids != support_ids:
                    raise RuntimeError(f"seed {row['seed']}: root support changed across replicates")
                call_result[mode] = result
            pair_rows.append({"replicate": replicate, **call_result})
        out_rows.append({
            "seed": int(row["seed"]),
            "legal_root_count": len(plays),
            "production_root_count": len(support_ids or []),
            "reference_mean_by_root": reference_means,
            "reference_world_values_by_root": reference_matrix,
            "replicates": pair_rows,
        })
    module = getattr(scrabble_native, "scrabble_native", scrabble_native)
    result = {
        "experiment_id": "M-950",
        "repetitions_per_mode_position": repetitions,
        "positions_sha256": sha(positions_path),
        "lexicon_sha256": sha(lexicon_path),
        "extension_path": str(Path(module.__file__).resolve()),
        "extension_sha256": sha(Path(module.__file__).resolve()),
        "source_sha256": {
            name: sha(ROOT / name) for name in (
                "mitsake/scrabble_engine/agents.py",
                "mitsake/scrabble_engine/search_sampling.py",
                "mitsake/scrabble_engine/native_bridge.py",
                "mitsake/scrabble_native/src/search.rs",
            )
        },
        "platform": platform.platform(),
        "elapsed_seconds": time.perf_counter() - started,
        "positions": out_rows,
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"positions": len(out_rows), "repetitions": repetitions, "extension_sha256": result["extension_sha256"], "elapsed_seconds": result["elapsed_seconds"]}))


def make_pilot(seed: int) -> tuple[PublicView, object]:
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    game = Game.new(lexicon, seed=seed)
    greedy = GreedyAgent()
    for _ in range(12):
        game.apply(greedy.choose(game.public_view()))
    return game.public_view(), lexicon


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--collect", type=Path)
    parser.add_argument("--positions", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--repetitions", type=int, default=24)
    parser.add_argument("--expected-positions", type=int, default=20)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    if args.collect:
        collect(args.collect)
    elif args.pilot:
        view, _ = make_pilot(9501099)
        # The registered pilot uses two calls per mode and is excluded from the cohort.
        by_mode = {}
        for mode, paired in MODES:
            by_mode[mode] = [run_one(view, 950800001 + i, paired) for i in range(2)]
        ids = [[x["selected_root_id"] for x in by_mode[mode]] for mode, _ in MODES]
        if len(ids[0]) != 2 or len(ids[1]) != 2 or any(not row for row in ids):
            raise RuntimeError("pilot decision checks failed")
        print(json.dumps({"pilot_seed": 9501099, "panel_seed": False, "calls_per_mode": 2, "independent_selected": [x["selected_notation"] for x in by_mode["independent"]], "common_world_selected": [x["selected_notation"] for x in by_mode["common_world"]]}))
    else:
        if args.positions is None or args.output is None:
            parser.error("--positions and --output required")
        evaluate(args.positions, args.output, repetitions=args.repetitions, expected_positions=args.expected_positions)


if __name__ == "__main__":
    main()
