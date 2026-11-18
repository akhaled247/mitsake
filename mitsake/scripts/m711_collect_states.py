"""Collect one public-only bag-1-3 root/game for M711."""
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

OUTPUT = AI_VAULT_ROOT / "experiments" / "M-711_public_cohort.json"
SEEDS = tuple(range(7110301, 7110341))


class CaptureFirstEligible:
    def __init__(self, game, delegate, seed, rows, captured_seeds):
        self.game, self.delegate, self.seed, self.rows = game, delegate, seed, rows
        self.captured_seeds = captured_seeds

    def choose(self, view):
        game = self.game
        if (self.seed not in self.captured_seeds and not game.over and 1 <= len(game.bag) <= 3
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
                        {"player": event["player"], "notation": event["notation"],
                         "score": event["score"], "scores": list(event["scores"])}
                        for event in game.history
                    ],
                })
                self.captured_seeds.add(self.seed)
        return self.delegate.choose(view)


def main():
    if OUTPUT.exists():
        raise FileExistsError(f"refusing to overwrite one-shot M711 cohort: {OUTPUT}")
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    rows = []
    started = time.monotonic()
    captured_total = 0
    for index, seed in enumerate(SEEDS, 1):
        captured = collect_game(seed, lexicon, rows)
        captured_total += captured
        if index % 10 == 0:
            print(f"M711 collection {index}/40; captured_games={captured_total}; "
                  f"elapsed={time.monotonic()-started:.1f}s", flush=True)
    payload = {
        "experiment": "M711",
        "kind": "local public-only tiny-bag roots; no hidden rack/bag order",
        "seed_range": [SEEDS[0], SEEDS[-1]],
        "development_seed_range": [SEEDS[0], SEEDS[19]],
        "heldout_seed_range": [SEEDS[20], SEEDS[-1]],
        "generator_policy": "independent deterministic RandomAgent seats",
        "lexicon_sha256": hashlib.sha256(Path(lexicon.path).read_bytes()).hexdigest(),
        "elapsed_seconds": time.monotonic() - started,
        "rows": rows,
    }
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
    payload["cohort_sha256"] = hashlib.sha256(encoded).hexdigest()
    temp = OUTPUT.with_suffix(".json.tmp")
    temp.write_text(json.dumps(payload, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    temp.replace(OUTPUT)
    print(json.dumps({key: value for key, value in payload.items() if key != "rows"}, indent=2))


def collect_game(seed, lexicon, rows):
    game = Game.new(lexicon, seed=seed)
    captured_seeds = set()
    agents = [CaptureFirstEligible(
        game, RandomAgent(seed=seed * 2 + player), seed, rows, captured_seeds
    ) for player in range(2)]
    play_match(game, lambda player: agents[player], max_turns=120)
    if not game.over or game.end_reason == "turn_limit":
        raise RuntimeError(f"M711 source game incomplete at seed {seed}")
    if len(captured_seeds) > 1:
        raise AssertionError("M711 collected more than one root from a game")
    return len(captured_seeds)


if __name__ == "__main__":
    main()
