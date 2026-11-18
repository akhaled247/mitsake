"""One-shot M675 public-state cohort generator; no hidden labels are written."""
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

EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
OUT = EXP / "M-675_public_cohort.json"
SEEDS = tuple(range(6750201, 6750241))


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


class CaptureRandom:
    def __init__(self, game: Game, delegate: RandomAgent, seed: int, rows: list[dict]):
        self.game = game
        self.delegate = delegate
        self.seed = seed
        self.rows = rows

    def choose(self, view):
        game = self.game
        if not game.over and 1 <= len(game.bag) <= 3 and game.racks[0] and game.racks[1]:
            game.assert_tile_invariant()
            plays = generate_plays(view.board, view.rack, view.lexicon)
            rows = self.rows
            rows.append({
                "source_seed": self.seed,
                "turn_index": len(game.history),
                "player": view.player,
                "scores": list(game.scores),
                "consecutive_zeros": game.consecutive_zeros,
                "board": [
                    [None if cell is None else cell.token() for cell in line]
                    for line in game.board.grid
                ],
                "rack": sorted(tile.token() for tile in view.rack),
                "unseen": {k: int(v) for k, v in sorted(view.unseen.items()) if v},
                "opponent_rack_size": view.opponent_rack_size,
                "bag_count": view.bag_count,
                "legal_play_count": len(plays),
                "public_history": [
                    {"player": e["player"], "notation": e["notation"],
                     "score": e["score"], "scores": list(e["scores"])}
                    for e in game.history
                ],
            })
        return self.delegate.choose(view)


def collect() -> None:
    if OUT.exists():
        raise FileExistsError(f"refusing to overwrite M675 cohort: {OUT}")
    lex_path = Path(default_lexicon_path()).resolve()
    lex = get_cached_lexicon(str(lex_path))
    rows: list[dict] = []
    started = time.monotonic()
    for index, seed in enumerate(SEEDS, start=1):
        game = Game.new(lex, seed=seed)
        agents = [
            CaptureRandom(game, RandomAgent(seed=seed * 2 + player), seed, rows)
            for player in range(2)
        ]
        play_match(game, lambda player: agents[player], max_turns=120)
        if not game.over or game.end_reason == "turn_limit":
            raise RuntimeError(f"M675 state-source game incomplete at seed {seed}")
        if index % 10 == 0:
            print(f"M675 state collection {index}/40; rows={len(rows)}; {time.monotonic()-started:.1f}s", flush=True)

    split = {
        "development": [r for r in rows if 6750201 <= r["source_seed"] <= 6750220],
        "heldout": [r for r in rows if 6750221 <= r["source_seed"] <= 6750240],
    }
    lex_hash = sha256(Path(lex.path))
    payload = {
        "experiment": "M675",
        "kind": "public reachable state cohort; no hidden racks/bag order stored",
        "seed_range": [SEEDS[0], SEEDS[-1]],
        "development_seed_range": [SEEDS[0], SEEDS[19]],
        "heldout_seed_range": [SEEDS[20], SEEDS[-1]],
        "generator_policy": "independent deterministic RandomAgent seats",
        "lexicon_name": lex.name,
        "lexicon_sha256": lex_hash,
        "elapsed_seconds": round(time.monotonic() - started, 6),
        "rows": rows,
        "split_counts": {key: len(value) for key, value in split.items()},
        "split_seed_counts": {
            key: len({r["source_seed"] for r in value}) for key, value in split.items()
        },
    }
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
    payload["cohort_sha256"] = hashlib.sha256(encoded).hexdigest()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    temp = OUT.with_suffix(".json.tmp")
    temp.write_text(json.dumps(payload, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    temp.replace(OUT)
    print(json.dumps({k: v for k, v in payload.items() if k != "rows"}, indent=2))


if __name__ == "__main__":
    collect()
