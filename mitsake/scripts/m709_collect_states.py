"""Collect one public-only tiny-bag root per local random self-play game."""
from __future__ import annotations

import hashlib
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))

from scrabble_engine.agents import RandomAgent
from scrabble_engine.game import Game, play_match
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_plays
from scrabble_engine.repo_layout import AI_VAULT_ROOT


OUTPUT = AI_VAULT_ROOT / "experiments" / "M-709_public_cohort.json"
SEEDS = tuple(range(7090201, 7090241))


class CaptureFirstEligible:
    def __init__(self, game: Game, delegate: RandomAgent, seed: int, rows: list[dict]):
        self.game = game
        self.delegate = delegate
        self.seed = seed
        self.rows = rows
        self.captured = False

    def choose(self, view):
        game = self.game
        if (not self.captured and not game.over and 1 <= len(game.bag) <= 3
                and game.racks[0] and game.racks[1]):
            game.assert_tile_invariant()
            plays = generate_plays(view.board, view.rack, view.lexicon)
            if len(plays) >= 2:
                self.rows.append({
                    "source_seed": self.seed,
                    "turn_index": len(game.history),
                    "player": view.player,
                    "scores": list(game.scores),
                    "consecutive_zeros": game.consecutive_zeros,
                    "board": [[None if cell is None else cell.token() for cell in line]
                              for line in game.board.grid],
                    "rack": sorted(tile.token() for tile in view.rack),
                    "unseen": {key: int(count) for key, count in sorted(view.unseen.items()) if count},
                    "opponent_rack_size": view.opponent_rack_size,
                    "bag_count": view.bag_count,
                    "legal_root_action_count": len(plays),
                    "public_history": [
                        {"player": row["player"], "notation": row["notation"],
                         "score": row["score"], "scores": list(row["scores"])}
                        for row in game.history
                    ],
                })
                self.captured = True
        return self.delegate.choose(view)


def main():
    if OUTPUT.exists():
        raise FileExistsError(f"refusing to overwrite one-shot M709 cohort: {OUTPUT}")
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    rows = []
    captured_seeds = set()
    started = time.monotonic()
    for index, seed in enumerate(SEEDS, 1):
        game = Game.new(lexicon, seed=seed)
        agents = [
            CaptureFirstEligible(
                game,
                RandomAgent(seed=seed * 2 + player),
                seed,
                rows,
            )
            for player in range(2)
        ]
        play_match(game, lambda player: agents[player], max_turns=120)
        if not game.over or game.end_reason == "turn_limit":
            raise RuntimeError(f"M709 source game incomplete at seed {seed}")
        if any(row["source_seed"] == seed for row in rows):
            captured_seeds.add(seed)
        if index % 10 == 0:
            print(f"M709 collection {index}/40; captured={len(captured_seeds)}; "
                  f"elapsed={time.monotonic()-started:.1f}s", flush=True)
    payload = {
        "experiment": "M709",
        "kind": "local public-only tiny-bag root cohort; no hidden racks or bag order",
        "seed_range": [SEEDS[0], SEEDS[-1]],
        "development_seed_range": [SEEDS[0], SEEDS[19]],
        "heldout_seed_range": [SEEDS[20], SEEDS[-1]],
        "generator_policy": "independent deterministic RandomAgent seats",
        "lexicon_name": lexicon.name,
        "lexicon_sha256": hashlib.sha256(Path(lexicon.path).read_bytes()).hexdigest(),
        "elapsed_seconds": time.monotonic() - started,
        "captured_game_count": len(captured_seeds),
        "rows": rows,
    }
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
    payload["cohort_sha256"] = hashlib.sha256(encoded).hexdigest()
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    temp = OUTPUT.with_suffix(".json.tmp")
    temp.write_text(json.dumps(payload, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    temp.replace(OUTPUT)
    print(json.dumps({key: value for key, value in payload.items() if key != "rows"}, indent=2))
    print(f"artifact={OUTPUT}")


if __name__ == "__main__":
    main()
