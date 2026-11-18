"""Collect one public, multi-policy self-play root per source game for M714."""
from __future__ import annotations

import argparse
import hashlib
import json
import random
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
FREEZE = EXP / "M-714_implementation_freeze.json"
OUTS = {"development": EXP / "M-714_development_cohort.json",
        "heldout": EXP / "M-714_heldout_cohort.json"}
FRAME = {"development": (7140201, 7140500), "heldout": (7141001, 7141300)}
QUOTA = {"development": 40, "heldout": 20}


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_freeze() -> dict:
    data = json.loads(FREEZE.read_text(encoding="utf-8"))
    body = dict(data); claimed = body.pop("freeze_sha256", None)
    actual = hashlib.sha256(json.dumps(body, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    if data.get("status") != "FROZEN_PRE_COLLECTION" or claimed != actual:
        raise RuntimeError("M714 source freeze missing/checksum invalid")
    for item in data["frozen_files"]:
        path = ROOT / item["path"]
        if not path.is_file() or path.stat().st_size != item["bytes"] or sha(path) != item["sha256"]:
            raise RuntimeError(f"M714 frozen source changed: {item['path']}")
    return data


class CaptureAgent:
    def __init__(self, game, delegate, seed: int, split: str, roots: list[dict], captured: list[bool]):
        self.game, self.delegate, self.seed, self.split = game, delegate, seed, split
        self.roots, self.captured = roots, captured
        self.generator = "greedy" if delegate.__class__.__name__ == "GreedyAgent" else "random"

    def choose(self, view):
        game = self.game
        turn = len(game.history)
        if (not self.captured[0] and not game.over and 8 <= turn <= 40
                and len(view.rack) == 7 and 1 <= view.bag_count <= 80
                and view.opponent_rack_size > 0):
            from scrabble_engine.moves import generate_plays
            plays = generate_plays(view.board, view.rack, view.lexicon)
            if 12 <= len(plays) <= 40:
                game.assert_tile_invariant()
                self.roots.append({
                    "source_seed": self.seed, "turn_index": turn, "player": int(view.player),
                    "generator_profile": self.generator, "scores": list(view.scores),
                    "consecutive_zeros": int(game.consecutive_zeros),
                    "board": [[None if cell is None else cell.token() for cell in line]
                              for line in game.board.grid],
                    "rack": sorted(tile.token() for tile in view.rack),
                    "unseen": {k: int(v) for k, v in sorted(view.unseen.items()) if v},
                    "opponent_rack_size": int(view.opponent_rack_size),
                    "bag_count": int(view.bag_count), "legal_count": len(plays),
                    "public_history": [
                        {"player": int(event["player"]), "notation": event["notation"],
                         "score": int(event["score"]), "scores": list(event["scores"])}
                        for event in game.history],
                })
                self.captured[0] = True
        return self.delegate.choose(view)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--stage", choices=tuple(OUTS), required=True)
    stage = parser.parse_args().stage
    frozen = verify_freeze()
    out = OUTS[stage]
    if out.exists():
        raise FileExistsError(f"refusing to overwrite M714 {stage} cohort")
    if stage == "heldout":
        dev_analysis = EXP / "M-714_development_analysis_freeze.json"
        model_path = EXP / "M-714_model_freeze.json"
        if not dev_analysis.is_file() or not model_path.is_file():
            raise RuntimeError("M714 heldout collection requires frozen development analysis/model")
        analysis = json.loads(dev_analysis.read_text(encoding="utf-8")); body = dict(analysis)
        claimed = body.pop("freeze_sha256", None)
        if claimed != hashlib.sha256(json.dumps(body, sort_keys=True, separators=(",", ":")).encode()).hexdigest():
            raise RuntimeError("M714 development analysis freeze checksum invalid")
        model = json.loads(model_path.read_text(encoding="utf-8")); model_body = dict(model)
        model_hash = model_body.pop("model_sha256", None)
        if model_hash != hashlib.sha256(json.dumps(model_body, sort_keys=True, separators=(",", ":")).encode()).hexdigest():
            raise RuntimeError("M714 model freeze checksum invalid")
        if analysis.get("heldout_accessed") is not False:
            raise RuntimeError("M714 development analysis was not heldout blind")
    from scrabble_engine.agents import GreedyAgent, RandomAgent
    from scrabble_engine.game import Game, play_match
    from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    low, high = FRAME[stage]
    roots, games = [], []
    started = time.monotonic()
    for seed in range(low, high + 1):
        if len(roots) >= QUOTA[stage]:
            break
        game = Game.new(lexicon, seed=seed)
        captured = [False]
        delegates = [GreedyAgent(), RandomAgent(seed=seed * 2 + 1)] if seed % 2 == 0 else [RandomAgent(seed=seed * 2), GreedyAgent()]
        agents = [CaptureAgent(game, delegates[p], seed, stage, roots, captured) for p in range(2)]
        play_match(game, lambda player: agents[player], max_turns=120)
        game.assert_tile_invariant()
        if not game.over:
            raise RuntimeError(f"M714 source game incomplete at {seed}; retire this frame")
        games.append({"seed": seed, "terminal": True, "end_reason": game.end_reason,
                      "plies": len(game.history), "eligible": captured[0]})
        if len(games) % 50 == 0:
            print(f"M714 {stage}: games={len(games)} roots={len(roots)}/{QUOTA[stage]} "
                  f"elapsed={time.monotonic()-started:.1f}s", flush=True)
    payload = {"experiment": "M714", "stage": stage,
               "status": "COHORT_FROZEN" if len(roots) == QUOTA[stage] else "QUOTA_FAILURE",
               "implementation_freeze_sha256": sha(FREEZE), "seed_frame": [low, high],
               "quota": QUOTA[stage], "root_count": len(roots), "games_used": len(games),
               "elapsed_seconds": time.monotonic() - started, "games": games, "roots": roots}
    payload["cohort_sha256"] = hashlib.sha256(
        json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    tmp = out.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(payload, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    tmp.replace(out)
    print(json.dumps({"status": payload["status"], "stage": stage,
                      "games_used": len(games), "root_count": len(roots),
                      "cohort_sha256": payload["cohort_sha256"]}, indent=2))


if __name__ == "__main__":
    main()
