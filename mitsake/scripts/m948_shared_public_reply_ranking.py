#!/usr/bin/env python3
"""Fresh public-state collector and paired-world candidate diagnostic for M948."""
from __future__ import annotations

import argparse
import collections
import hashlib
import json
import math
import random
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PACKAGE = ROOT / "mitsake"
sys.path.insert(0, str(PACKAGE))

from scrabble_engine.agents import GreedyAgent, SearchAgent
from scrabble_engine.board import Board
from scrabble_engine.evaluate import equity, tie_key
from scrabble_engine.game import Game, PublicView
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_plays, generate_plays_max_score, notation
from scrabble_engine.native_bridge import _ensure_trie, _rack_counts, pack_board_cells
from scrabble_engine.tiles import LETTERS, Tile

SEEDS = tuple(range(9481001, 9481021))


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


def collect(path: Path) -> None:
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
        "experiment_id": "M-948",
        "seeds": list(SEEDS),
        "position_count": len(rows),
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


def sample_worlds(view: PublicView, seed: int, count: int = 48) -> tuple[list[list[str]], list[tuple]]:
    pool = [token for token, n in sorted(view.unseen.items()) for _ in range(int(n))]
    worlds, rng_states = [], []
    for i in range(count):
        rng = random.Random(seed * 1000 + i * 2 + 1)
        worlds.append(rng.sample(pool, view.opponent_rack_size))
        rng_states.append(random.Random(seed * 1000 + i * 2 + 2).getstate())
    return worlds, rng_states


def reply_costs(view, candidates, worlds) -> list[list[float]]:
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
    import platform
    import scrabble_native

    from scrabble_engine.native_bridge import _ensure_trie

    lexicon_path = default_lexicon_path()
    lexicon = get_cached_lexicon(str(lexicon_path))
    pos_rows = [json.loads(line) for line in positions.read_text().splitlines() if line]
    meta_path = positions.with_suffix(".meta.json")
    meta = json.loads(meta_path.read_text())
    if len(pos_rows) != expected_count or sha(positions) != meta["positions_sha256"]:
        raise RuntimeError("position panel count/hash integrity failure")
    if meta["lexicon_sha256"] != sha(lexicon_path):
        raise RuntimeError("NWL23 lexicon hash mismatch")
    module = getattr(scrabble_native, "scrabble_native", scrabble_native)
    extension = Path(module.__file__).resolve()
    results = []
    started_panel = time.perf_counter()
    for row in pos_rows:
        view = restore(row, lexicon)
        _ensure_trie(view.lexicon)
        all_plays = generate_plays(view.board, view.rack, view.lexicon)
        if not all_plays:
            raise RuntimeError(f"seed {row['seed']} has no legal root moves")
        static_ranked = sorted(
            all_plays,
            key=lambda m: (equity(view.board, view.rack, m, lexicon_name=view.lexicon.name), m.score, tie_key(m)),
            reverse=True,
        )
        score_ranked = sorted(all_plays, key=lambda m: (m.score, tie_key(m)), reverse=True)
        agent = SearchAgent(
            seed=int(row["seed"]) + 900000,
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

        candidate_by_key = {}
        for move in static_ranked[:12] + score_ranked[:12] + production_support:
            candidate_by_key.setdefault(move_key(move), move)
        candidates = list(candidate_by_key.values())
        candidate_index = {move_key(move): i for i, move in enumerate(candidates)}
        support_ids = {move_key(move) for move in production_support}
        selected_i = candidate_index[move_key(production_move)]
        static_i = candidate_index[move_key(static_ranked[0])]
        score_i = candidate_index[move_key(score_ranked[0])]
        worlds, rng_states = sample_worlds(view, int(row["seed"]))
        root_keys = [[(p.row, p.col, LETTERS.index(p.letter), bool(p.is_blank)) for p in move.placements] for move in candidates]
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
        if len(values) != len(candidates) or any(len(row_values) != 48 for row_values in values):
            raise RuntimeError(f"seed {row['seed']} native batch shape failure")
        if any(not all(math.isfinite(float(v)) for v in row_values) for row_values in values):
            raise RuntimeError(f"seed {row['seed']} non-finite native value")
        replies = reply_costs(view, candidates, worlds)
        discovery_means = [sum(map(float, vals[:24])) / 24 for vals in values]
        reference_i = max(range(len(candidates)), key=lambda i: (discovery_means[i], -i))
        holdout_mean = lambda i: sum(map(float, values[i][24:])) / 24
        reply_holdout_mean = lambda i: sum(replies[i][24:]) / 24
        static_ranks = {move_key(move): rank + 1 for rank, move in enumerate(static_ranked)}
        row_result = {
            "seed": int(row["seed"]),
            "board_tiles": sum(token is not None for line in row["board"] for token in line),
            "bag_count": int(row["bag_count"]),
            "legal_root_count": len(all_plays),
            "production_root_count": len(production_support),
            "candidate_union_count": len(candidates),
            "production_move": notation(view.board, production_move),
            "production_static_equity_rank": static_ranks[move_key(production_move)],
            "static_equity_move": notation(view.board, static_ranked[0]),
            "score_rank_move": notation(view.board, score_ranked[0]),
            "discovery_best_union_move": notation(view.board, candidates[reference_i]),
            "discovery_best_union_static_rank": static_ranks[move_key(candidates[reference_i])],
            "discovery_best_in_production_support": move_key(candidates[reference_i]) in support_ids,
            "holdout_mean_utility": {
                "discovery_best_union": holdout_mean(reference_i),
                "production_selected": holdout_mean(selected_i),
                "static_equity_rank1": holdout_mean(static_i),
                "score_rank1": holdout_mean(score_i),
            },
            "holdout_mean_max_score_reply": {
                "discovery_best_union": reply_holdout_mean(reference_i),
                "production_selected": reply_holdout_mean(selected_i),
                "static_equity_rank1": reply_holdout_mean(static_i),
                "score_rank1": reply_holdout_mean(score_i),
            },
            "candidate_rows": [
                {
                    "root_id": root_id(move),
                    "notation": notation(view.board, move),
                    "score": move.score,
                    "static_equity_rank": static_ranks[move_key(move)],
                    "in_production_support": move_key(move) in support_ids,
                    "discovery_mean_utility": discovery_means[i],
                    "holdout_mean_utility": holdout_mean(i),
                    "holdout_mean_max_score_reply": reply_holdout_mean(i),
                    "world_values": list(map(float, values[i])),
                    "world_reply_scores": replies[i],
                }
                for i, move in enumerate(candidates)
            ],
        }
        results.append(row_result)
    out = {
        "experiment_id": "M-948",
        "scope": "preregistered_panel" if expected_count == 20 else "out_of_panel_preflight",
        "positions_sha256": sha(positions),
        "lexicon_sha256": sha(lexicon_path),
        "extension_path": str(extension),
        "extension_sha256": sha(extension),
        "source_sha256": {name: sha(ROOT / name) for name in (
            "mitsake/scrabble_engine/agents.py",
            "mitsake/scrabble_engine/evaluate.py",
            "mitsake/scrabble_engine/search_sampling.py",
            "mitsake/scrabble_native/src/search.rs",
        )},
        "platform": platform.platform(),
        "elapsed_seconds": time.perf_counter() - started_panel,
        "results": results,
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(out, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"positions": len(results), "extension_sha256": out["extension_sha256"], "elapsed_seconds": out["elapsed_seconds"]}))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--collect", type=Path)
    parser.add_argument("--positions", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--expected-count", type=int, default=20)
    args = parser.parse_args()
    if args.collect:
        collect(args.collect)
    else:
        if args.positions is None or args.output is None:
            parser.error("--positions and --output are required unless --collect is used")
        evaluate(args.positions, args.output, expected_count=args.expected_count)


if __name__ == "__main__":
    main()
