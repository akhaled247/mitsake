"""Collect one-shot fresh public roots for M726 after source freeze/reservation."""
from __future__ import annotations

import hashlib
import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
FREEZE, RESERVATION = EXP / "M-726_implementation_freeze.json", EXP / "M-726_seed_reservation.json"
OUT = EXP / "M-726_target_cohort.json"
FRAME, QUOTA, MAX_GAMES = (7260201, 7260500), 20, 300
SEARCH_CONFIG = {"backend": "rust", "candidates": 6, "trials": 4, "exact_endgame": True,
    "rollout_depth": 1, "rollout_utility": "legacy", "reply_eval": "max_score",
    "reject_score_sacrifice_override": True, "candidate_pool": "equity"}
sys.path.insert(0, str(ROOT / "mitsake"))


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def canonical(value: dict) -> str:
    return sha(json.dumps(value, sort_keys=True, separators=(",", ":")).encode())


def checked(path: Path, status: str, field: str) -> dict:
    doc = json.loads(path.read_text(encoding="utf-8")); body = dict(doc)
    claim = body.pop(field, None)
    if doc.get("status") != status or claim != canonical(body):
        raise RuntimeError(f"M726 {path.name} checksum/status invalid")
    return doc


class Captured(Exception):
    pass


class CaptureAgent:
    def __init__(self, game, search, box, profile):
        self.game, self.search, self.box, self.profile = game, search, box, profile

    def choose(self, view):
        from scrabble_engine.moves import generate_plays
        turn = len(self.game.history)
        if not self.box and not self.game.over and 8 <= turn <= 40:
            legal = generate_plays(view.board, view.rack, view.lexicon)
            if (1 <= view.bag_count <= 80 and len(view.rack) == 7
                    and view.opponent_rack_size > 0 and 12 <= len(legal) <= 300):
                self.game.assert_tile_invariant()
                self.box.update({"source_seed": int(self.game.seed), "turn_index": int(turn),
                    "player": int(view.player), "search_seat": int(view.player),
                    "opponent_profile": self.profile, "scores": list(map(int, view.scores)),
                    "consecutive_zeros": int(self.game.consecutive_zeros),
                    "board": [[None if c is None else c.token() for c in row] for row in self.game.board.grid],
                    "rack": sorted(tile.token() for tile in view.rack),
                    "unseen": {str(k): int(v) for k, v in sorted(view.unseen.items()) if v},
                    "opponent_rack_size": int(view.opponent_rack_size), "bag_count": int(view.bag_count),
                    "legal_count": len(legal), "public_history": [
                        {"player": int(e["player"]), "notation": str(e["notation"]),
                         "score": int(e["score"]), "scores": list(e["scores"])} for e in self.game.history]})
                raise Captured
        return self.search.choose(view)


def main():
    if OUT.exists():
        raise FileExistsError("refusing to overwrite M726 cohort")
    freeze = checked(FREEZE, "FROZEN_PRE_COLLECTION", "freeze_sha256")
    reserve = checked(RESERVATION, "RESERVED_PRE_COLLECTION", "reservation_sha256")
    if (reserve.get("implementation_freeze_sha256") != sha(FREEZE.read_bytes())
            or reserve.get("seed_frame") != list(FRAME)
            or freeze.get("search_agent_config") != SEARCH_CONFIG):
        raise RuntimeError("M726 freeze/reservation linkage invalid")
    os.environ["SCRABBLE_ENGINE"] = "rust"
    from scrabble_engine.agents import GreedyAgent, RandomAgent, SearchAgent
    from scrabble_engine.benchmark_seeds import validate_panel_seeds
    from scrabble_engine.game import Game
    from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
    error = validate_panel_seeds(FRAME[0], FRAME[1] - FRAME[0] + 1)
    if error:
        raise RuntimeError(error)
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    roots, games, start = [], [], time.monotonic()
    for seed in range(FRAME[0], FRAME[1] + 1):
        if len(roots) >= QUOTA or len(games) >= MAX_GAMES:
            break
        ordinal, seat = seed - FRAME[0], (seed - FRAME[0]) % 2
        profile = "greedy" if ordinal // 2 % 2 == 0 else "random"
        game = Game.new(lexicon, seed=seed)
        search = SearchAgent(seed=seed, **{k: v for k, v in SEARCH_CONFIG.items() if k != "backend"})
        opponent = GreedyAgent() if profile == "greedy" else RandomAgent(seed=seed * 2 + 1)
        box, agents = {}, [None, None]
        agents[seat], agents[1-seat] = CaptureAgent(game, search, box, profile), opponent
        captured = False
        try:
            while not game.over and len(game.history) < 120:
                game.apply(agents[game.turn].choose(game.public_view()))
                game.assert_tile_invariant()
        except Captured:
            captured = True
        if not game.over and not captured:
            raise RuntimeError(f"M726 source game incomplete at fixed seed {seed}")
        games.append({"seed": seed, "search_seat": seat, "opponent_profile": profile,
            "root_captured": captured, "turns_reached": len(game.history),
            "terminal_before_capture": bool(game.over)})
        if captured:
            roots.append(box)
        if len(games) % 25 == 0:
            print(f"M726 scanned={len(games)} roots={len(roots)}/{QUOTA} elapsed={time.monotonic()-start:.1f}s", flush=True)
    payload = {"experiment": "M726", "status": "COHORT_FROZEN" if len(roots) == QUOTA else "QUOTA_FAILURE",
        "implementation_freeze_sha256": sha(FREEZE.read_bytes()), "seed_reservation_sha256": sha(RESERVATION.read_bytes()),
        "seed_frame": list(FRAME), "quota": QUOTA, "minimum_roots": 16,
        "max_source_games": MAX_GAMES, "search_agent_config": SEARCH_CONFIG,
        "root_count": len(roots), "games_used": len(games), "elapsed_seconds": time.monotonic()-start,
        "games": games, "roots": roots}
    payload["cohort_sha256"] = canonical(payload)
    temp = OUT.with_suffix(".json.tmp")
    temp.write_text(json.dumps(payload, sort_keys=True, indent=2)+"\n", encoding="utf-8")
    temp.replace(OUT)
    print(json.dumps({"status": payload["status"], "roots": len(roots), "games": len(games),
                      "cohort_sha256": payload["cohort_sha256"]}, indent=2))


if __name__ == "__main__":
    main()
