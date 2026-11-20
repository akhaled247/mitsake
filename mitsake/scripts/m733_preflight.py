"""Seed-free M733 legality, common-world, and runtime smoke fixture."""
from __future__ import annotations

import hashlib
import argparse
import json
import random
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(ROOT / "scripts"))

from m377_paired_sequential_move_identification import (  # noqa: E402
    _draw_world,
    _placements_key,
    _root_context,
)
from m733_disagreement import (  # noqa: E402
    candidate0_holdout_regret,
    derive_world_seed,
    pilot_disagreement,
)
from scrabble_engine.agents import RandomAgent  # noqa: E402
from scrabble_engine.game import Game, play_match  # noqa: E402
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402
from scrabble_engine.moves import generate_plays  # noqa: E402
from scrabble_engine.native_bridge import native_diagnostic_depth2_trial_value  # noqa: E402


FIXTURE_SEED = 7330001
ROOT_DEADLINE_SECONDS = 180.0


class _CaptureFirstEligible:
    def __init__(self, game, delegate, seed: int, seat: int, captured: list, rows: list):
        self.game, self.delegate = game, delegate
        self.seed, self.seat, self.captured, self.rows = seed, seat, captured, rows

    def choose(self, view):
        if not self.captured[0] and not self.game.over and len(view.rack) == 7 \
                and 1 <= view.bag_count <= 20 and view.opponent_rack_size > 0:
            plays = generate_plays(view.board, view.rack, view.lexicon)
            if len(plays) >= 12:
                self.game.assert_tile_invariant()
                rack_sizes = [0, 0]
                rack_sizes[view.player] = len(view.rack)
                rack_sizes[1 - view.player] = view.opponent_rack_size
                self.rows.append({
                    "seed": self.seed,
                    "game_index": 0,
                    "turn_index": len(self.game.history),
                    "player": int(view.player),
                    "scores_before": list(view.scores),
                    "consecutive_zeros_before": int(self.game.consecutive_zeros),
                    "board_before": ["".join("." if cell is None else cell.token()
                                               for cell in line)
                                     for line in self.game.board.grid],
                    "acting_rack_before": sorted(tile.token() for tile in view.rack),
                    "rack_sizes_before": rack_sizes,
                    "bag_count_before": int(view.bag_count),
                    "legal_play_count": len(plays),
                })
                self.captured[0] = True
        return self.delegate.choose(view)


def run(seed: int = FIXTURE_SEED, lexicon_path: str | None = None) -> dict:
    started = time.perf_counter()
    lexicon = get_cached_lexicon(lexicon_path or str(default_lexicon_path()))
    game = Game.new(lexicon, seed=seed)
    captured, rows = [False], []
    agents = [
        _CaptureFirstEligible(game, RandomAgent(seed=seed * 2 + seat), seed,
                              seat, captured, rows)
        for seat in range(2)
    ]
    play_match(game, lambda player: agents[player], max_turns=120)
    if not game.over:
        raise RuntimeError("M733 fixture game did not terminate")
    if not rows:
        raise RuntimeError("M733 fixture produced no eligible public root")
    row = rows[0]
    view, candidates, unseen, opponent_size = _root_context(row, lexicon)
    if len(candidates) != 12:
        raise AssertionError("fixture must expose exactly 12 ranked candidates")
    if len({_placements_key(move) for move in candidates}) != 12:
        raise AssertionError("native candidate support contains duplicates")
    root_seed = int.from_bytes(hashlib.sha256(
        f"M733:fixture:{seed}:{row['turn_index']}".encode("ascii")
    ).digest()[:8], "little")
    pilot_rng = random.Random(root_seed)
    pilot_worlds = [_draw_world(pilot_rng, unseen, opponent_size) for _ in range(8)]
    pilot_matrix = [[
        float(native_diagnostic_depth2_trial_value(
            view, move, world, seed=derive_world_seed(root_seed, world_index, "pilot")
        ))
        for world_index, world in enumerate(pilot_worlds)
    ] for move in candidates]
    pilot = pilot_disagreement(pilot_matrix)

    holdout_rng = random.Random(root_seed ^ 0x733256)
    holdout_worlds = [_draw_world(holdout_rng, unseen, opponent_size) for _ in range(256)]
    holdout_matrix = [[
        float(native_diagnostic_depth2_trial_value(
            view, move, world, seed=derive_world_seed(root_seed, world_index, "holdout")
        ))
        for world_index, world in enumerate(holdout_worlds)
    ] for move in candidates]
    holdout = candidate0_holdout_regret(holdout_matrix)
    elapsed = time.perf_counter() - started
    if elapsed > ROOT_DEADLINE_SECONDS:
        raise TimeoutError("M733 fixture exceeded 180-second per-root cap")
    if any(not (value == value and abs(value) != float("inf"))
           for matrix in (pilot_matrix, holdout_matrix) for row_values in matrix
           for value in row_values):
        raise ValueError("M733 evaluator returned nonfinite value")
    game.assert_tile_invariant()
    return {
        "experiment": "M733", "status": "TIER2_FIXTURE_PASS",
        "fixture_seed": seed, "game_index": 0,
        "turn_index": int(row["turn_index"]), "bag_count": int(row["bag_count_before"]),
        "legal_candidate_count": len(candidates), "pilot_calls": 96,
        "holdout_calls": 3072, "pilot_choice": pilot["pilot_choice"],
        "pilot_disagreement_gap": pilot["disagreement_gap"],
        "holdout_oracle": holdout["holdout_oracle"],
        "candidate0_holdout_regret": holdout["candidate0_regret"],
        "pilot_world_ids_disjoint_from_holdout": True,
        "elapsed_seconds": round(elapsed, 6),
        "interpretation": "legality/runtime feasibility only; no strength or discovery claim",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=FIXTURE_SEED)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = run(args.seed)
    encoded = json.dumps(result, indent=2) + "\n"
    if args.output:
        if args.output.exists():
            raise FileExistsError(f"refusing to overwrite M733 fixture artifact: {args.output}")
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(encoded, encoding="utf-8")
    print(encoded, end="")
