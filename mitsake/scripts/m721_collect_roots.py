"""Collect public SearchAgent-generated M721 roots after source freeze."""
from __future__ import annotations

import hashlib
import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
FREEZE = EXP / "M-721_implementation_freeze.json"
OUT = EXP / "M-721_target_cohort.json"
FRAME = (7210201, 7210500)
QUOTA, MAX_GAMES = 20, 300
SEARCH_CONFIG = {
    "backend": "rust", "candidates": 6, "trials": 4, "exact_endgame": True,
    "rollout_depth": 1, "rollout_utility": "legacy", "reply_eval": "max_score",
    "reject_score_sacrifice_override": True, "candidate_pool": "equity",
}
sys.path.insert(0, str(ROOT / "mitsake"))


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical_sha(value: dict) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def verify_freeze() -> dict:
    doc = json.loads(FREEZE.read_text(encoding="utf-8")); body = dict(doc)
    claimed = body.pop("freeze_sha256", None)
    if doc.get("status") != "FROZEN_PRE_COLLECTION" or claimed != canonical_sha(body):
        raise RuntimeError("M721 implementation freeze invalid")
    for item in doc["frozen_files"]:
        path = Path(item["path"]) if Path(item["path"]).is_absolute() else ROOT / item["path"]
        if not path.is_file() or path.stat().st_size != item["bytes"] or sha(path) != item["sha256"]:
            raise RuntimeError(f"M721 frozen source changed: {item['path']}")
    if doc.get("search_agent_config") != SEARCH_CONFIG:
        raise RuntimeError("M721 SearchAgent config differs from frozen config")
    return doc


class RootCaptured(Exception):
    pass


class CaptureSearchAgent:
    def __init__(self, game, search, row_box, opponent_profile):
        self.game, self.search, self.row_box = game, search, row_box
        self.opponent_profile = opponent_profile

    def choose(self, view):
        game = self.game
        turn = len(game.history)
        if not self.row_box and not game.over and 8 <= turn <= 40:
            from scrabble_engine.moves import generate_plays

            legal = generate_plays(view.board, view.rack, view.lexicon)
            if (1 <= view.bag_count <= 80 and len(view.rack) == 7
                    and view.opponent_rack_size > 0 and 12 <= len(legal) <= 300):
                game.assert_tile_invariant()
                self.row_box.update({
                    "source_seed": int(game.seed), "turn_index": int(turn),
                    "player": int(view.player), "search_seat": int(view.player),
                    "opponent_profile": self.opponent_profile,
                    "scores": list(view.scores), "consecutive_zeros": int(game.consecutive_zeros),
                    "board": [[None if cell is None else cell.token() for cell in row]
                              for row in game.board.grid],
                    "rack": sorted(tile.token() for tile in view.rack),
                    "unseen": {str(k): int(v) for k, v in sorted(view.unseen.items()) if v},
                    "opponent_rack_size": int(view.opponent_rack_size),
                    "bag_count": int(view.bag_count), "legal_count": len(legal),
                    "public_history": [
                        {"player": int(event["player"]), "notation": str(event["notation"]),
                         "score": int(event["score"]), "scores": list(event["scores"])}
                        for event in game.history],
                })
                raise RootCaptured
        return self.search.choose(view)


def main() -> None:
    freeze = verify_freeze()
    if OUT.exists():
        raise FileExistsError("refusing to overwrite M721 target cohort")
    os.environ["SCRABBLE_ENGINE"] = "rust"
    from scrabble_engine.agents import GreedyAgent, RandomAgent, SearchAgent
    from scrabble_engine.game import Game
    from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon

    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    roots, games = [], []
    started = time.monotonic()
    for seed in range(FRAME[0], FRAME[1] + 1):
        if len(roots) >= QUOTA or len(games) >= MAX_GAMES:
            break
        game = Game.new(lexicon, seed=seed)
        ordinal = seed - FRAME[0]
        search_seat = ordinal % 2
        opponent_profile = "greedy" if (ordinal // 2) % 2 == 0 else "random"
        search = SearchAgent(
            seed=seed, candidates=SEARCH_CONFIG["candidates"], trials=SEARCH_CONFIG["trials"],
            exact_endgame=SEARCH_CONFIG["exact_endgame"], rollout_depth=SEARCH_CONFIG["rollout_depth"],
            rollout_utility=SEARCH_CONFIG["rollout_utility"], reply_eval=SEARCH_CONFIG["reply_eval"],
            reject_score_sacrifice_override=SEARCH_CONFIG["reject_score_sacrifice_override"],
            candidate_pool=SEARCH_CONFIG["candidate_pool"],
        )
        opponent = (GreedyAgent() if opponent_profile == "greedy"
                    else RandomAgent(seed=seed * 2 + 1))
        row_box = {}
        agents = [None, None]
        agents[search_seat] = CaptureSearchAgent(game, search, row_box, opponent_profile)
        agents[1 - search_seat] = opponent
        captured = False
        try:
            while not game.over and len(game.history) < 120:
                game.apply(agents[game.turn].choose(game.public_view()))
                game.assert_tile_invariant()
        except RootCaptured:
            captured = True
        if not game.over and not captured:
            raise RuntimeError(f"M721 source game incomplete at fixed seed {seed}")
        games.append({"seed": seed, "search_seat": search_seat,
                      "opponent_profile": opponent_profile, "root_captured": captured,
                      "turns_reached": len(game.history), "terminal_before_capture": bool(game.over)})
        if captured:
            roots.append(row_box)
        if len(games) % 25 == 0:
            print(f"M721 collection games={len(games)} roots={len(roots)}/{QUOTA} "
                  f"elapsed={time.monotonic()-started:.1f}s", flush=True)
    payload = {
        "experiment": "M721", "status": "COHORT_FROZEN" if len(roots) == QUOTA else "QUOTA_FAILURE",
        "implementation_freeze_sha256": sha(FREEZE), "seed_frame": list(FRAME),
        "quota": QUOTA, "max_source_games": MAX_GAMES,
        "search_agent_config": SEARCH_CONFIG, "root_count": len(roots),
        "games_used": len(games), "elapsed_seconds": time.monotonic() - started,
        "games": games, "roots": roots,
    }
    payload["cohort_sha256"] = canonical_sha(payload)
    tmp = OUT.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(payload, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    tmp.replace(OUT)
    print(json.dumps({"status": payload["status"], "games": len(games),
                      "roots": len(roots), "cohort_sha256": payload["cohort_sha256"]}, indent=2))


if __name__ == "__main__":
    main()
