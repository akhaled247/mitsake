"""One-shot M730 public-root collection for a frozen local seed split."""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from pathlib import Path

ENGINE = Path(__file__).resolve().parents[1]
REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ENGINE))
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
FRAMES = {"fixture": (7300002, 7300021), "development": (73001001, 73001100),
          "heldout": (73001101, 73001200)}
OUT = {key: EXP / f"M-730_{key}_roots.json" for key in FRAMES}
QUOTA = {"fixture": 20, "development": 100, "heldout": 100}


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


class CaptureAgent:
    def __init__(self, game, delegate, seed: int, roots: list[dict], captured: list[bool]):
        self.game, self.delegate, self.seed = game, delegate, seed
        self.roots, self.captured = roots, captured

    def choose(self, view):
        if (not self.captured[0] and not self.game.over
                and 8 <= len(self.game.history) <= 40
                and len(view.rack) == 7 and 1 <= view.bag_count <= 80
                and view.opponent_rack_size > 0):
            from scrabble_engine.m692_public_data import serialize_view
            from scrabble_engine.moves import generate_plays

            plays = generate_plays(view.board, view.rack, view.lexicon)
            if 12 <= len(plays) <= 40:
                self.game.assert_tile_invariant()
                row = {
                    "source_seed": self.seed,
                    "turn_index": len(self.game.history),
                    "player": int(view.player),
                    "public_view": serialize_view(view),
                    "legal_count": len(plays),
                }
                row["root_sha256"] = hashlib.sha256(
                    json.dumps(row, sort_keys=True, separators=(",", ":")).encode()
                ).hexdigest()
                self.roots.append(row)
                self.captured[0] = True
        return self.delegate.choose(view)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--split", choices=tuple(FRAMES), required=True)
    args = parser.parse_args()
    output = OUT[args.split]
    if output.exists():
        raise FileExistsError(f"refusing to overwrite M730 {args.split} roots")

    from scrabble_engine.agents import GreedyAgent, RandomAgent
    from scrabble_engine.game import Game, play_match
    from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon

    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    low, high = FRAMES[args.split]
    roots, games = [], []
    started = time.monotonic()
    for seed in range(low, high + 1):
        game = Game.new(lexicon, seed=seed)
        captured = [False]
        delegates = [GreedyAgent(), RandomAgent(seed=seed * 2 + 1)] if seed % 2 == 0 else [RandomAgent(seed=seed * 2), GreedyAgent()]
        agents = [CaptureAgent(game, delegates[p], seed, roots, captured) for p in range(2)]
        play_match(game, lambda player: agents[player], max_turns=120)
        game.assert_tile_invariant()
        if not game.over:
            raise RuntimeError(f"M730 source game incomplete at {seed}; retire this split")
        games.append({"seed": seed, "terminal": True, "eligible": captured[0],
                      "plies": len(game.history), "end_reason": game.end_reason})
        if len(games) % 20 == 0:
            print(f"M730 {args.split}: games={len(games)} roots={len(roots)} elapsed={time.monotonic()-started:.1f}s", flush=True)

    payload = {
        "experiment": "M730", "split": args.split,
        "status": "ROOTS_COLLECTED" if len(roots) >= (5 if args.split == "fixture" else 30) else "QUOTA_FAILURE",
        "seed_frame": [low, high], "game_quota": QUOTA[args.split],
        "game_count": len(games), "root_count": len(roots),
        "elapsed_seconds": time.monotonic() - started,
        "games": games, "roots": roots,
    }
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
    payload["cohort_sha256"] = hashlib.sha256(canonical).hexdigest()
    output.parent.mkdir(parents=True, exist_ok=True)
    temporary = output.with_suffix(".json.tmp")
    temporary.write_text(json.dumps(payload, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    temporary.replace(output)
    print(json.dumps({"split": args.split, "status": payload["status"],
                      "games": len(games), "roots": len(roots),
                      "sha256": sha(output)}, sort_keys=True))
    return 0 if payload["status"] == "ROOTS_COLLECTED" else 2


if __name__ == "__main__":
    raise SystemExit(main())
