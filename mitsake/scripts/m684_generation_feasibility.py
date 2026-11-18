"""One-shot M684 comparison of ordinary and rack-preserving public-root generation."""
from __future__ import annotations

import hashlib
import json
import random
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
FREEZE = EXP / "M-684_implementation_freeze.json"
OUT = EXP / "M-684_generation_cohort.json"


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_freeze() -> dict:
    data = json.loads(FREEZE.read_text(encoding="utf-8"))
    body = dict(data)
    recorded = body.pop("freeze_sha256", None)
    actual = hashlib.sha256(json.dumps(body, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    if data.get("status") != "FROZEN_PRE_COLLECTION" or recorded != actual:
        raise SystemExit("M684 implementation freeze missing or checksum-invalid")
    for item in data["frozen_files"]:
        path = ROOT / item["path"]
        if path.stat().st_size != item["bytes"] or digest(path) != item["sha256"]:
            raise SystemExit(f"M684 frozen source changed: {item['path']}")
    if digest(EXP / "M-683_public_cohort.json") != data["m683_context_sha256"]:
        raise SystemExit("M683 context artifact changed after M684 freeze")
    return data


class GeneratorAgent:
    def __init__(self, game, delegate, seed: int, mode: str, captured: list, rows: list):
        self.game, self.delegate, self.seed = game, delegate, seed
        self.mode, self.captured, self.rows = mode, captured, rows
        self.rng = random.Random(seed ^ 0x684A684A)

    def choose(self, view):
        game = self.game
        if not self.captured[0] and not game.over and len(view.rack) == 7 \
                and 1 <= view.bag_count <= 3 and view.opponent_rack_size > 0:
            game.assert_tile_invariant()
            from scrabble_engine.moves import generate_plays
            plays = generate_plays(view.board, view.rack, view.lexicon)
            if 4 <= len(plays) <= 40:
                self.rows.append({
                    "generator": self.mode, "source_seed": self.seed,
                    "turn_index": len(game.history), "player": view.player,
                    "scores": list(view.scores),
                    "consecutive_zeros": game.consecutive_zeros,
                    "board": [[None if cell is None else cell.token() for cell in line]
                              for line in game.board.grid],
                    "rack": sorted(tile.token() for tile in view.rack),
                    "unseen": {k: int(v) for k, v in sorted(view.unseen.items()) if v},
                    "opponent_rack_size": view.opponent_rack_size,
                    "bag_count": view.bag_count, "legal_play_count": len(plays),
                    "public_history": [
                        {"player": event["player"], "notation": event["notation"],
                         "score": event["score"], "scores": list(event["scores"])}
                        for event in game.history
                    ],
                })
                self.captured[0] = True
        if self.mode == "state_directed" and view.bag_count <= 3:
            from scrabble_engine.moves import generate_plays, pass_move
            plays = generate_plays(view.board, view.rack, view.lexicon)
            safe = [move for move in plays
                    if len(view.rack) - len(move.placements)
                    + min(view.bag_count, len(move.placements)) > 0]
            return self.rng.choice(safe) if safe else pass_move()
        return self.delegate.choose(view)


def collect() -> None:
    frozen = verify_freeze()
    if OUT.exists():
        raise FileExistsError(f"refusing to overwrite M684 cohort: {OUT}")
    from scrabble_engine.agents import RandomAgent
    from scrabble_engine.game import Game, play_match
    from scrabble_engine.lexicon import get_cached_lexicon
    lexicon = get_cached_lexicon(frozen["lexicon_path"])
    rows, games = [], []
    started = time.monotonic()
    blocks = (("random", range(6840201, 6840241)),
              ("state_directed", range(6840241, 6840281)))
    for mode, seeds in blocks:
        for index, seed in enumerate(seeds):
            game = Game.new(lexicon, seed=seed)
            captured = [False]
            agents = [GeneratorAgent(
                game, RandomAgent(seed=seed * 2 + player), seed, mode, captured, rows
            ) for player in range(2)]
            play_match(game, lambda player: agents[player], max_turns=120)
            game.assert_tile_invariant()
            games.append({"generator": mode, "seed": seed,
                          "terminal": bool(game.over), "end_reason": game.end_reason,
                          "plies": len(game.history), "eligible": captured[0]})
            if not game.over:
                raise RuntimeError(f"M684 source game incomplete at seed {seed}; retire all seeds")
            if (index + 1) % 10 == 0:
                count = sum(g["eligible"] for g in games if g["generator"] == mode)
                print(f"M684 {mode} {index+1}/40; eligible={count}; "
                      f"elapsed={time.monotonic()-started:.1f}s", flush=True)
    payload = {
        "experiment": "M684", "kind": "public-root generation feasibility only",
        "implementation_freeze_sha256": digest(FREEZE),
        "m683_context_sha256": frozen["m683_context_sha256"],
        "seed_blocks": {"random": [6840201, 6840240],
                        "state_directed": [6840241, 6840280]},
        "split_rule": "first 20 seeds per generator development; next 20 heldout",
        "elapsed_seconds": round(time.monotonic() - started, 6),
        "games": games, "rows": rows,
    }
    payload["eligible_counts"] = {
        mode: {"development": sum(r["generator"] == mode and r["source_seed"] <= limit
                                   for r in rows),
               "heldout": sum(r["generator"] == mode and r["source_seed"] > limit
                              for r in rows)}
        for mode, limit in (("random", 6840220), ("state_directed", 6840260))
    }
    payload["cohort_sha256"] = hashlib.sha256(
        json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    temp = OUT.with_suffix(".json.tmp")
    temp.write_text(json.dumps(payload, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    temp.replace(OUT)
    print(json.dumps({k: v for k, v in payload.items() if k not in {"rows", "games"}}, indent=2))


if __name__ == "__main__":
    collect()
