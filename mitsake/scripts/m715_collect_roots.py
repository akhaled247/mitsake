"""Collect public legal roots reached by the pinned current SearchAgent."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
FREEZE = EXP / "M-715_implementation_freeze.json"
OUT = EXP / "M-715_target_cohort.json"
FRAME = (7150201, 7150500)
QUOTA, MAX_GAMES = 20, 300


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical_sha(value: dict) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def verify_freeze() -> dict:
    doc = json.loads(FREEZE.read_text(encoding="utf-8"))
    body = dict(doc); claimed = body.pop("freeze_sha256", None)
    if doc.get("status") != "FROZEN_PRE_COLLECTION" or claimed != canonical_sha(body):
        raise RuntimeError("M715 implementation freeze invalid")
    for item in doc["frozen_files"]:
        p = Path(item["path"]) if Path(item["path"]).is_absolute() else ROOT / item["path"]
        if not p.is_file() or p.stat().st_size != item["bytes"] or sha(p) != item["sha256"]:
            raise RuntimeError(f"M715 frozen input changed: {item['path']}")
    model_path = EXP / "M-714_model_freeze.json"
    model = json.loads(model_path.read_text(encoding="utf-8"))
    model_body = dict(model); model_hash = model_body.pop("model_sha256", None)
    if model_hash != doc["m714_model_embedded_sha256"] or model_hash != canonical_sha(model_body):
        raise RuntimeError("M715 M714 model's embedded digest mismatch")
    if sha(model_path) != doc["m714_model_file_sha256"]:
        raise RuntimeError("M715 M714 model file digest mismatch")
    return doc


class RootCaptured(Exception):
    pass


class CaptureSearch:
    def __init__(self, game, delegate, root: dict | None):
        self.game, self.delegate, self.root = game, delegate, root

    def choose(self, view):
        if self.root is not None and not self.root:
            game = self.game
            turn = len(game.history)
            if (not game.over and 8 <= turn <= 40 and len(view.rack) == 7
                    and 1 <= view.bag_count <= 80 and view.opponent_rack_size > 0):
                from scrabble_engine.moves import generate_plays
                plays = generate_plays(view.board, view.rack, view.lexicon)
                if 12 <= len(plays) <= 300:
                    game.assert_tile_invariant()
                    self.root.update({
                        "source_seed": int(game.seed), "turn_index": turn,
                        "player": int(view.player), "scores": list(view.scores),
                        "consecutive_zeros": int(game.consecutive_zeros),
                        "board": [[None if cell is None else cell.token() for cell in row]
                                  for row in game.board.grid],
                        "rack": sorted(tile.token() for tile in view.rack),
                        "unseen": {str(k): int(v) for k, v in sorted(view.unseen.items()) if v},
                        "opponent_rack_size": int(view.opponent_rack_size),
                        "bag_count": int(view.bag_count), "legal_count": len(plays),
                        "public_history": [
                            {"player": int(e["player"]), "notation": e["notation"],
                             "score": int(e["score"]), "scores": list(e["scores"])}
                            for e in game.history],
                    })
                    raise RootCaptured
        return self.delegate.choose(view)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--stage", choices=("target",), default="target")
    stage = parser.parse_args().stage
    freeze = verify_freeze()
    if OUT.exists():
        raise FileExistsError("refusing to overwrite M715 target cohort")
    os.environ["SCRABBLE_ENGINE"] = "rust"
    from scrabble_engine.agents import GreedyAgent, RandomAgent, SearchAgent
    from scrabble_engine.game import Game
    from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon

    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    roots, games = [], []
    started = time.monotonic()
    low, high = FRAME
    for seed in range(low, high + 1):
        if len(roots) >= QUOTA or len(games) >= MAX_GAMES:
            break
        game = Game.new(lexicon, seed=seed)
        search_player = 0 if (seed - low) % 2 == 0 else 1
        opponent_kind = "greedy" if ((seed - low) // 2) % 2 == 0 else "random"
        search_agent = SearchAgent(seed=seed, candidates=6, trials=4, exact_endgame=True,
                                   rollout_depth=1, reply_eval="max_score", rollout_utility="legacy",
                                   reject_score_sacrifice_override=True, candidate_pool="equity")
        opponent = GreedyAgent() if opponent_kind == "greedy" else RandomAgent(seed=seed * 2 + 1)
        agents = [None, None]
        agents[search_player] = CaptureSearch(game, search_agent, {})
        agents[1 - search_player] = opponent
        root_box = agents[search_player].root
        reached = False
        try:
            while not game.over and len(game.history) < 120:
                player = game.turn
                agent = agents[player]
                # CaptureSearch owns an empty dictionary until the first qualifying
                # SearchAgent turn, then raises before any hidden data or action values.
                if player == search_player:
                    agent.root = root_box
                game.apply(agent.choose(game.public_view()))
                game.assert_tile_invariant()
        except RootCaptured:
            reached = True
        games.append({"seed": seed, "search_seat": search_player,
                      "opponent_profile": opponent_kind, "root_captured": reached,
                      "turns_reached": len(game.history),
                      "terminal_before_capture": bool(game.over)})
        if reached:
            roots.append(root_box)
        if len(games) % 25 == 0:
            print(f"M715 target: games={len(games)} roots={len(roots)}/{QUOTA} "
                  f"elapsed={time.monotonic()-started:.1f}s", flush=True)
    payload = {"experiment": "M715", "stage": stage,
               "status": "COHORT_FROZEN" if len(roots) == QUOTA else "QUOTA_FAILURE",
               "implementation_freeze_sha256": sha(FREEZE), "seed_frame": [low, high],
               "quota": QUOTA, "max_games": MAX_GAMES, "root_count": len(roots),
               "games_used": len(games), "elapsed_seconds": time.monotonic()-started,
               "games": games, "roots": roots}
    payload["cohort_sha256"] = canonical_sha(payload)
    tmp = OUT.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(payload, sort_keys=True, indent=2)+"\n", encoding="utf-8")
    tmp.replace(OUT)
    print(json.dumps({"status": payload["status"], "games_used": len(games),
                      "root_count": len(roots), "cohort_sha256": payload["cohort_sha256"]}, indent=2))


if __name__ == "__main__":
    main()
