"""Collect fresh RandomAgent-vs-GreedyAgent M716 target roots."""
from __future__ import annotations

import hashlib
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
FREEZE = EXP / "M-716_implementation_freeze.json"
OUT = EXP / "M-716_target_cohort.json"
FRAME, QUOTA, MAX_GAMES = (7160201, 7160500), 20, 300


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical_sha(value: dict) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def verify_freeze():
    doc = json.loads(FREEZE.read_text(encoding="utf-8")); body = dict(doc)
    claimed = body.pop("freeze_sha256", None)
    if doc.get("status") != "FROZEN_PRE_COLLECTION" or claimed != canonical_sha(body):
        raise RuntimeError("M716 source freeze checksum invalid")
    for item in doc["frozen_files"]:
        p = Path(item["path"]) if Path(item["path"]).is_absolute() else ROOT / item["path"]
        if not p.is_file() or p.stat().st_size != item["bytes"] or sha(p) != item["sha256"]:
            raise RuntimeError(f"M716 source changed after freeze: {item['path']}")
    return doc


class CaptureAgent:
    def __init__(self, game, delegate, seed, roots, captured):
        self.game, self.delegate, self.seed = game, delegate, seed
        self.roots, self.captured = roots, captured
        self.profile = "greedy" if delegate.__class__.__name__ == "GreedyAgent" else "random"

    def choose(self, view):
        game = self.game; turn = len(game.history)
        if not self.captured[0] and not game.over and 8 <= turn <= 40 and len(view.rack) == 7 and 1 <= view.bag_count <= 80 and view.opponent_rack_size > 0:
            from scrabble_engine.moves import generate_plays
            plays = generate_plays(view.board, view.rack, view.lexicon)
            if 12 <= len(plays) <= 40:
                game.assert_tile_invariant()
                self.roots.append({
                    "source_seed": int(self.seed), "turn_index": turn, "player": int(view.player),
                    "generator_profile": self.profile, "scores": list(view.scores),
                    "consecutive_zeros": int(game.consecutive_zeros),
                    "board": [[None if cell is None else cell.token() for cell in row] for row in game.board.grid],
                    "rack": sorted(tile.token() for tile in view.rack),
                    "unseen": {str(k): int(v) for k, v in sorted(view.unseen.items()) if v},
                    "opponent_rack_size": int(view.opponent_rack_size), "bag_count": int(view.bag_count),
                    "legal_count": len(plays),
                    "public_history": [{"player": int(e["player"]), "notation": e["notation"],
                                        "score": int(e["score"]), "scores": list(e["scores"])}
                                       for e in game.history],
                })
                self.captured[0] = True
        return self.delegate.choose(view)


def main():
    freeze = verify_freeze()
    if OUT.exists():
        raise FileExistsError("refusing to overwrite M716 target cohort")
    from scrabble_engine.agents import GreedyAgent, RandomAgent
    from scrabble_engine.game import Game
    from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    low, high = FRAME; roots, games = [], []; started = time.monotonic()
    for seed in range(low, high + 1):
        if len(roots) >= QUOTA or len(games) >= MAX_GAMES:
            break
        game = Game.new(lexicon, seed=seed); captured = [False]
        delegates = ([GreedyAgent(), RandomAgent(seed=seed*2+1)] if seed % 2 == 0
                     else [RandomAgent(seed=seed*2), GreedyAgent()])
        agents = [CaptureAgent(game, delegates[p], seed, roots, captured) for p in range(2)]
        while not game.over and len(game.history) < 120:
            game.apply(agents[game.turn].choose(game.public_view()))
            game.assert_tile_invariant()
        if not game.over:
            raise RuntimeError(f"M716 source game incomplete at seed {seed}; retire fixed frame")
        games.append({"seed": seed, "terminal": True, "end_reason": game.end_reason,
                      "plies": len(game.history), "eligible": captured[0]})
        if len(games) % 50 == 0:
            print(f"M716 target: games={len(games)} roots={len(roots)}/{QUOTA} elapsed={time.monotonic()-started:.1f}s", flush=True)
    payload = {"experiment": "M716", "stage": "target",
               "status": "COHORT_FROZEN" if len(roots) == QUOTA else "QUOTA_FAILURE",
               "implementation_freeze_sha256": sha(FREEZE), "seed_frame": [low, high],
               "quota": QUOTA, "max_games": MAX_GAMES, "root_count": len(roots),
               "games_used": len(games), "elapsed_seconds": time.monotonic()-started,
               "games": games, "roots": roots}
    payload["cohort_sha256"] = canonical_sha(payload)
    tmp = OUT.with_suffix(".json.tmp"); tmp.write_text(json.dumps(payload, sort_keys=True, indent=2)+"\n", encoding="utf-8"); tmp.replace(OUT)
    print(json.dumps({"status": payload["status"], "games_used": len(games),
                      "roots": len(roots), "cohort_sha256": payload["cohort_sha256"]}, indent=2))


if __name__ == "__main__":
    main()
