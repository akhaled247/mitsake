"""M1484: leaf-endgame enumeration feasibility diagnostic (T09)."""
from __future__ import annotations

import hashlib
import json
import os
import statistics
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "mitsake")]
os.environ.setdefault("SCRABBLE_ENGINE", "rust")
from scrabble_engine.agents import GreedyAgent  # noqa: E402
from scrabble_engine.evaluate import equity, remaining_letters  # noqa: E402
from scrabble_engine.game import Game  # noqa: E402
from scrabble_engine.lexicon import Lexicon, default_lexicon_path  # noqa: E402
from scrabble_engine.m692_public_data import serialize_view  # noqa: E402
from scrabble_engine.moves import generate_plays  # noqa: E402
from scrabble_engine.native_bridge import (  # noqa: E402
    native_solve_endgame_outcome_bounded,
)
from scrabble_engine.tiles import Tile  # noqa: E402

EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
OUT = EXP / "M1484_development_diagnostic.json"
SEED_START = 914804001
SEED_LIMIT = 914804060
TARGET = 20
ROOT_BUDGET_MS = 2000.0
SPLIT_BUDGET_MS = 200


def digest(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def token_tile(token: str) -> Tile:
    if token == "?":
        return Tile("?", True)
    return Tile(token, False)


def tiles_from_counter(counter: Counter) -> list[Tile]:
    tiles: list[Tile] = []
    for token, count in sorted(counter.items()):
        for _ in range(int(count)):
            tiles.append(token_tile(token))
    return tiles


def bag_subsets(unseen: Counter, size: int) -> list[tuple[str, ...]]:
    keys = sorted(unseen)
    counts = [int(unseen[k]) for k in keys]
    result: list[tuple[str, ...]] = []

    def walk(index: int, left: int, chosen: list[str]) -> None:
        if index == len(keys):
            if left == 0:
                result.append(tuple(sorted(chosen)))
            return
        max_take = min(counts[index], left)
        for take in range(max_take + 1):
            chosen.extend([keys[index]] * take)
            walk(index + 1, left - take, chosen)
            if take:
                del chosen[-take:]

    walk(0, size, [])
    return sorted(set(result))


def build_bag0_game(view, play, bag_tokens: tuple[str, ...]) -> Game:
    after = view.board.copy()
    for placement in play.placements:
        after.place(placement.row, placement.col,
                    Tile(placement.letter, placement.is_blank))
    kept = remaining_letters(view.rack, play.placements)
    our_counts = Counter(kept)
    our_counts.update(bag_tokens)
    unseen = Counter(view.unseen)
    opp_counts = unseen.copy()
    for token in bag_tokens:
        opp_counts[token] -= 1
    if any(count < 0 for count in opp_counts.values()):
        raise ValueError("bag subset exceeds unseen")
    if sum(opp_counts.values()) != view.opponent_rack_size:
        raise ValueError("opponent rack size mismatch")

    game = Game(view.lexicon, seed=0, endgame_mode=view.endgame_mode)
    game.board = after
    game.turn = 1 - int(view.player)
    game.scores = [int(view.scores[0]), int(view.scores[1])]
    game.scores[int(view.player)] += int(play.score)
    game.consecutive_zeros = 0
    game.over = False
    game.end_reason = None
    game.adjustment = None
    game.history = []
    game.bag = []
    actor = int(view.player)
    game.racks[actor] = tiles_from_counter(our_counts)
    game.racks[1 - actor] = tiles_from_counter(opp_counts)
    game.assert_tile_invariant()
    return game


def main() -> int:
    if OUT.exists():
        raise SystemExit(f"refusing to overwrite {OUT}")
    started = time.perf_counter()
    lex_path = default_lexicon_path()
    lex = Lexicon(lex_path.read_text(encoding="utf-8").splitlines(), name="NWL23", path=lex_path)
    greedy = GreedyAgent()
    roots = []
    for seed in range(SEED_START, SEED_LIMIT + 1):
        if len(roots) >= TARGET:
            break
        game = Game.new(lex, seed=seed)
        while not game.over:
            bag = len(game.bag)
            if 1 <= bag <= 3:
                view = game.public_view(game.turn)
                plays = generate_plays(view.board, view.rack, lex)
                eligible = [m for m in plays if m.kind == "play"
                            and len(m.placements) >= bag]
                if eligible:
                    best = max(eligible, key=lambda m: (
                        equity(view.board, view.rack, m, lexicon_name=view.lexicon.name),
                        m.score,
                        tuple((p.row, p.col, p.letter, p.is_blank) for p in m.placements),
                    ))
                    roots.append((seed, view, best))
                    break
            game.apply(greedy.choose(game.public_view()))
    if len(roots) != TARGET:
        raise SystemExit(f"expected {TARGET} roots, got {len(roots)}")

    rows = []
    complete_roots = 0
    for index, (seed, view, play) in enumerate(roots):
        subsets = bag_subsets(Counter(view.unseen), int(view.bag_count))
        processed = 0
        completed = 0
        root_elapsed = 0.0
        for bag_tokens in subsets:
            remaining = ROOT_BUDGET_MS - root_elapsed
            if remaining <= 0:
                break
            game = build_bag0_game(view, play, bag_tokens)
            budget = int(min(SPLIT_BUDGET_MS, remaining))
            if budget < 1:
                break
            _, _, complete, nodes, elapsed = native_solve_endgame_outcome_bounded(
                game,
                time_budget_ms=budget,
                root_player=1 - int(view.player),
                max_rack_tiles=14,
            )
            processed += 1
            root_elapsed += float(elapsed)
            if complete:
                completed += 1
            if root_elapsed >= ROOT_BUDGET_MS:
                break
        complete_enum = (
            processed == len(subsets)
            and completed == len(subsets)
            and root_elapsed <= ROOT_BUDGET_MS + 1e-6
        )
        complete_roots += int(complete_enum)
        public = serialize_view(view)
        rows.append({
            "index": index, "seed": seed,
            "root_sha256": digest(json.dumps(public, sort_keys=True, separators=(",", ":"))),
            "bag_count": int(view.bag_count),
            "candidate_placements": len(play.placements),
            "candidate_score": int(play.score),
            "total_splits": len(subsets),
            "processed_splits": processed,
            "completed_splits": completed,
            "root_wall_ms": round(root_elapsed, 3),
            "complete_enumeration": complete_enum,
        })
        print(json.dumps({"root": index, "seed": seed, "bag": rows[-1]["bag_count"],
                          "splits": len(subsets), "processed": processed,
                          "completed": completed,
                          "wall_ms": rows[-1]["root_wall_ms"],
                          "complete": complete_enum}), flush=True)

    result = {
        "experiment": "M1484",
        "stage": "leaf_endgame_enumeration_feasibility",
        "roots": len(rows),
        "root_budget_ms": ROOT_BUDGET_MS,
        "split_budget_ms": SPLIT_BUDGET_MS,
        "complete_roots": complete_roots,
        "complete_fraction": complete_roots / len(rows),
        "median_root_wall_ms": statistics.median(r["root_wall_ms"] for r in rows),
        "max_root_wall_ms": max(r["root_wall_ms"] for r in rows),
        "gate": {"complete_frac_at_least_0_8": complete_roots / len(rows) >= 0.8},
        "official_seeds_used": False,
        "strength_inference_permitted": False,
        "elapsed_seconds": round(time.perf_counter() - started, 2),
        "rows": rows,
    }
    result["advance_to_native_implementation_consideration"] = all(result["gate"].values())
    OUT.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "rows"}, indent=2))
    return 0 if result["advance_to_native_implementation_consideration"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
