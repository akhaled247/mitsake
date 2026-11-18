"""Collect public legal NWL23 root streams for M655's local resource screen."""

from __future__ import annotations

import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))

from scrabble_engine.agents import GreedyAgent
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon


SEEDS = tuple(range(65520101, 65520111))
OUT = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments" / "M-655_retry1_local_root_cohort.json"


def token_matrix(game: Game) -> list[list[str | None]]:
    return [
        [None if tile is None else tile.token() for tile in row]
        for row in game.board.grid
    ]


def root_record(game: Game, seed: int) -> dict:
    view = game.public_view(0)
    return {
        "seed": seed,
        "split": "development" if seed <= 65520105 else "heldout",
        "source_ply": len(game.history),
        "player": 0,
        "board": token_matrix(game),
        "rack": [tile.token() for tile in view.rack],
        "unseen": dict(sorted((str(k), int(v)) for k, v in view.unseen.items() if v)),
        "opponent_rack_size": view.opponent_rack_size,
        "bag_count": view.bag_count,
        "scores": list(view.scores),
        "consecutive_zeros": view.consecutive_zeros,
        "endgame_mode": view.endgame_mode,
    }


def main() -> None:
    lexicon_path = Path(default_lexicon_path()).resolve()
    lexicon = get_cached_lexicon(str(lexicon_path))
    greedy = GreedyAgent()
    groups = []
    for seed in SEEDS:
        game = Game.new(lexicon, seed=seed)
        roots = []
        while len(roots) < 4 and not game.over:
            if game.turn == 0:
                if len(roots) * 2 != len(game.history):
                    raise RuntimeError(f"unexpected source ply sequence for seed {seed}")
                roots.append(root_record(game, seed))
            move = greedy.choose(game.public_view())
            game.apply(move)
        if len(roots) != 4:
            raise RuntimeError(f"seed {seed} ended before four player-0 roots")
        groups.append({"seed": seed, "split": roots[0]["split"], "roots": roots})
    payload = {
        "experiment_id": "M-655",
        "source": "Greedy-vs-Greedy deterministic local games; only public actor-0 views saved",
        "lexicon_name": lexicon.name,
        "lexicon_path": str(lexicon_path),
        "lexicon_sha256": hashlib.sha256(lexicon_path.read_bytes()).hexdigest(),
        "seeds": list(SEEDS),
        "roots_per_game": 4,
        "groups": groups,
    }
    OUT.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "output": str(OUT.relative_to(ROOT)),
        "games": len(groups),
        "roots": sum(len(group["roots"]) for group in groups),
        "development_roots": sum(len(g["roots"]) for g in groups if g["split"] == "development"),
        "heldout_roots": sum(len(g["roots"]) for g in groups if g["split"] == "heldout"),
        "lexicon": lexicon.name,
    }, indent=2))


if __name__ == "__main__":
    main()
