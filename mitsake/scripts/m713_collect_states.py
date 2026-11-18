"""Collect fresh public-only low-bag roots for M713 under fixed quotas."""
from __future__ import annotations

import hashlib
import argparse
import json
import random
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))
sys.path.insert(0, str(ROOT / "mitsake" / "scripts"))
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
FREEZE = EXP / "M-713_implementation_freeze_retry2.json"
OUTS = {"development": EXP / "M-713_development_cohort.json",
        "heldout": EXP / "M-713_heldout_cohort.json"}
QUOTA = 20
FRAME = {"development": (7130201, 7130450), "heldout": (7131001, 7131250)}


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_freeze() -> dict:
    data = json.loads(FREEZE.read_text(encoding="utf-8"))
    body = dict(data)
    recorded = body.pop("freeze_sha256", None)
    actual = hashlib.sha256(json.dumps(body, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    if data.get("status") != "FROZEN_PRE_COLLECTION" or recorded != actual:
        raise SystemExit("M713 freeze missing or checksum-invalid")
    for item in data["frozen_files"]:
        path = ROOT / item["path"]
        if path.stat().st_size != item["bytes"] or digest(path) != item["sha256"]:
            raise SystemExit(f"M713 frozen source changed: {item['path']}")
    return data


class M713GeneratorAgent:
    def __init__(self, game, delegate, seed: int, captured: list[bool], rows: list[dict]):
        self.game, self.delegate, self.seed = game, delegate, seed
        self.captured, self.rows = captured, rows
        self.rng = random.Random(seed ^ 0x713A713A)

    def choose(self, view):
        game = self.game
        if not self.captured[0] and not game.over and len(view.rack) == 7 \
                and 1 <= view.bag_count <= 3 and view.opponent_rack_size > 0:
            from scrabble_engine.moves import generate_plays
            plays = generate_plays(view.board, view.rack, view.lexicon)
            if 12 <= len(plays) <= 40:
                game.assert_tile_invariant()
                self.rows.append({
                    "source_seed": self.seed, "turn_index": len(game.history),
                    "player": view.player, "scores": list(view.scores),
                    "consecutive_zeros": game.consecutive_zeros,
                    "board": [[None if cell is None else cell.token() for cell in line]
                              for line in game.board.grid],
                    "rack": sorted(tile.token() for tile in view.rack),
                    "unseen": {k: int(v) for k, v in sorted(view.unseen.items()) if v},
                    "opponent_rack_size": int(view.opponent_rack_size),
                    "bag_count": int(view.bag_count), "legal_play_count": len(plays),
                    "public_history": [
                        {"player": event["player"], "notation": event["notation"],
                         "score": event["score"], "scores": list(event["scores"])}
                        for event in game.history
                    ],
                })
                self.captured[0] = True
        if view.bag_count <= 3:
            from scrabble_engine.moves import generate_plays, pass_move
            plays = generate_plays(view.board, view.rack, view.lexicon)
            safe = [move for move in plays
                    if len(view.rack) - len(move.placements)
                    + min(view.bag_count, len(move.placements)) > 0]
            return self.rng.choice(safe) if safe else pass_move()
        return self.delegate.choose(view)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--stage", choices=tuple(OUTS), required=True)
    stage = parser.parse_args().stage
    frozen = verify_freeze()
    out = OUTS[stage]
    if out.exists():
        raise FileExistsError(f"refusing to overwrite M713 {stage} cohort: {out}")
    from scrabble_engine.agents import RandomAgent
    from scrabble_engine.game import Game, play_match
    from scrabble_engine.lexicon import get_cached_lexicon

    lexicon = get_cached_lexicon(frozen["lexicon_path"])
    roots = []
    games = []
    started = time.monotonic()
    low, high = FRAME[stage]
    if stage == "heldout":
        dev_path = OUTS["development"]
        if not dev_path.is_file():
            raise RuntimeError("M713 heldout collection requires frozen development cohort")
        dev = json.loads(dev_path.read_text(encoding="utf-8"))
        if dev.get("status") != "COHORT_FROZEN" or dev.get("root_count") != QUOTA:
            raise RuntimeError("M713 development cohort is not complete")
        analysis_path = EXP / "M-713_development_analysis_freeze.json"
        if not analysis_path.is_file():
            raise RuntimeError("M713 heldout collection requires frozen development analysis")
        analysis = json.loads(analysis_path.read_text(encoding="utf-8"))
        body = dict(analysis); recorded = body.pop("freeze_sha256", None)
        if recorded != hashlib.sha256(json.dumps(body, sort_keys=True, separators=(",", ":")).encode()).hexdigest():
            raise RuntimeError("M713 development analysis freeze checksum invalid")
    for seed in range(low, high + 1):
        if len(roots) >= QUOTA:
            break
        game = Game.new(lexicon, seed=seed)
        captured, rows = [False], []
        agents = [M713GeneratorAgent(game, RandomAgent(seed=seed * 2 + p), seed,
                                     captured, rows) for p in range(2)]
        play_match(game, lambda player: agents[player], max_turns=120)
        game.assert_tile_invariant()
        if not game.over:
            raise RuntimeError(f"M713 source game incomplete at seed {seed}; retire this frame")
        games.append({"seed": seed, "terminal": True, "end_reason": game.end_reason,
                      "plies": len(game.history), "eligible": captured[0]})
        if captured[0]:
            if len(rows) != 1:
                raise AssertionError("M713 must capture exactly one public root per source game")
            roots.append(rows[0])
        if len(games) % 25 == 0:
            print(f"M713 {stage}: games={len(games)}; roots={len(roots)}/{QUOTA}; "
                  f"elapsed={time.monotonic()-started:.1f}s", flush=True)
    if len(roots) != QUOTA:
        payload = {"experiment": "M713", "status": "QUOTA_FAILURE", "stage": stage,
                   "root_count": len(roots), "roots": roots, "games": games,
                   "implementation_freeze_sha256": digest(FREEZE),
                   "retire_full_seed_frame": True}
        out.write_text(json.dumps(payload, sort_keys=True, indent=2) + "\n", encoding="utf-8")
        print(json.dumps({"status": payload["status"], "stage": stage,
                          "root_count": len(roots)}, indent=2))
        return
    payload = {
        "experiment": "M713", "status": "COHORT_FROZEN",
        "stage": stage, "root_count": len(roots),
        "implementation_freeze_sha256": digest(FREEZE),
        "seed_frame": [low, high], "quota": QUOTA,
        "games_used": len(games),
        "elapsed_seconds": round(time.monotonic() - started, 6),
        "games": games, "roots": roots,
    }
    payload["cohort_sha256"] = hashlib.sha256(
        json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    temp = out.with_suffix(".json.tmp")
    temp.write_text(json.dumps(payload, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    temp.replace(OUT)
    print(json.dumps({"status": payload["status"], "games_used": payload["games_used"],
                      "cohort_sha256": payload["cohort_sha256"]}, indent=2))


if __name__ == "__main__":
    main()
