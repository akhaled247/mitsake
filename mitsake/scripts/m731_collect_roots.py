"""One-shot M731 public-only collection of reachable bag-one roots."""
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
FRAMES = {"fixture": (7310001, 7310020), "development": (73101001, 73101200),
          "heldout": (73102001, 73102200)}
MIN_ROOTS = {"fixture": 3, "development": 8, "heldout": 8}
OUT = {name: EXP / f"M-731_{name}_roots.json" for name in FRAMES}


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def verify_freeze() -> dict:
    path = EXP / "M-731_implementation_freeze.json"
    if not path.is_file():
        raise RuntimeError("M731 implementation freeze is required")
    data = json.loads(path.read_text(encoding="utf-8"))
    body = dict(data)
    claimed = body.pop("freeze_sha256", None)
    actual = digest(json.dumps(body, sort_keys=True, separators=(",", ":")).encode())
    if data.get("status") != "FROZEN_PRE_FIXTURE" or claimed != actual:
        raise RuntimeError("M731 freeze status/checksum invalid")
    for item in data["frozen_files"]:
        file_path = REPO / item["path"]
        if file_path.stat().st_size != item["bytes"] or digest(file_path.read_bytes()) != item["sha256"]:
            raise RuntimeError(f"M731 frozen file changed: {item['path']}")
    native_path = REPO / data["native_binary"]["path"]
    if digest(native_path.read_bytes()) != data["native_binary"]["sha256"]:
        raise RuntimeError("M731 native binary changed")
    lexicon_path = REPO / data["lexicon"]["path"]
    if digest(lexicon_path.read_bytes()) != data["lexicon"]["sha256"]:
        raise RuntimeError("M731 lexicon changed")
    if data.get("effective_engine") != "rust":
        raise RuntimeError("M731 freeze does not specify Rust baseline")
    lexicon_path = REPO / data["lexicon"]["path"]
    if digest(lexicon_path.read_bytes()) != data["lexicon"]["sha256"]:
        raise RuntimeError("M731 lexicon changed")
    if data.get("effective_engine") != "rust":
        raise RuntimeError("M731 freeze does not specify Rust baseline")
    return data


class CaptureAgent:
    def __init__(self, game, delegate, seed: int, roots: list[dict], captured: list[bool]):
        self.game, self.delegate, self.seed = game, delegate, seed
        self.roots, self.captured = roots, captured

    def choose(self, view):
        if (not self.captured[0] and not self.game.over
                and len(self.game.history) >= 8
                and len(view.rack) == 7 and view.opponent_rack_size == 7
                and view.bag_count == 1):
            from scrabble_engine.m692_public_data import serialize_view
            from scrabble_engine.moves import generate_plays

            plays = generate_plays(view.board, view.rack, view.lexicon)
            if 1 <= len(plays) <= 80:
                self.game.assert_tile_invariant()
                public_history = [
                    {"player": int(event["player"]), "notation": str(event["notation"]),
                     "score": int(event["score"]), "scores": [int(x) for x in event["scores"]]}
                    for event in self.game.history
                ]
                row = {
                    "source_seed": self.seed,
                    "turn_index": len(self.game.history),
                    "player": int(view.player),
                    "public_view": serialize_view(view),
                    "public_history": public_history,
                    "legal_count": len(plays),
                }
                row["root_sha256"] = digest(json.dumps(
                    row, sort_keys=True, separators=(",", ":")
                ).encode())
                self.roots.append(row)
                self.captured[0] = True
        return self.delegate.choose(view)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--split", choices=tuple(FRAMES), required=True)
    args = parser.parse_args()
    frozen = verify_freeze()
    output = OUT[args.split]
    if output.exists():
        raise FileExistsError(f"refusing to overwrite M731 {args.split} roots")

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
        play_match(game, lambda player: agents[player], max_turns=160)
        game.assert_tile_invariant()
        if not game.over:
            raise RuntimeError(f"M731 source game incomplete at {seed}; retire the split")
        games.append({"seed": seed, "terminal": True, "eligible": captured[0],
                      "plies": len(game.history), "end_reason": game.end_reason})
        if len(games) % 20 == 0:
            print(f"M731 {args.split}: games={len(games)} roots={len(roots)} elapsed={time.monotonic()-started:.1f}s", flush=True)

    minimum = MIN_ROOTS[args.split]
    payload = {"experiment": "M731", "split": args.split,
               "implementation_freeze_sha256": frozen["freeze_sha256"],
               "status": "ROOTS_COLLECTED" if len(roots) >= minimum else "QUOTA_FAILURE",
               "seed_frame": [low, high], "minimum_roots": minimum,
               "game_count": len(games), "root_count": len(roots),
               "elapsed_seconds": time.monotonic() - started,
               "games": games, "roots": roots}
    payload["cohort_sha256"] = digest(json.dumps(
        payload, sort_keys=True, separators=(",", ":")
    ).encode())
    output.parent.mkdir(parents=True, exist_ok=True)
    temporary = output.with_suffix(".json.tmp")
    temporary.write_text(json.dumps(payload, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    temporary.replace(output)
    print(json.dumps({"split": args.split, "status": payload["status"],
                      "games": len(games), "roots": len(roots),
                      "cohort_sha256": payload["cohort_sha256"],
                      "file_sha256": digest(output.read_bytes())}, sort_keys=True))
    return 0 if payload["status"] == "ROOTS_COLLECTED" else 2


if __name__ == "__main__":
    raise SystemExit(main())
