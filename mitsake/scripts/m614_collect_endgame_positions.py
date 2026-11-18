"""Collect preregistered M614 endgame states from local greedy self-play."""
from __future__ import annotations

import hashlib
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))

from scrabble_engine.agents import GreedyAgent
from scrabble_engine.game import Game, play_match
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_plays

OUT = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments" / "M-614_position_cohort.json"
FIRST_SEED = 61410001
LAST_SEED = 61410256
SPLIT_SIZE = 8
WALL_CAP_SECONDS = 1800.0


class CapturedState(Exception):
    pass


class CaptureGreedy:
    def __init__(self, game: Game, attempt: dict, lex):
        self.game = game
        self.attempt = attempt
        self.lex = lex
        self.greedy = GreedyAgent()

    def choose(self, view):
        game = self.game
        rack_total = len(game.racks[0]) + len(game.racks[1])
        if not game.over and not game.bag and 8 <= rack_total <= 12:
            plays = generate_plays(view.board, view.rack, view.lexicon)
            check = {
                "turn": game.turn,
                "scores": list(game.scores),
                "rack_sizes": [len(rack) for rack in game.racks],
                "legal_plays": len(plays),
            }
            self.attempt["eligible_checks"].append(check)
            if len(plays) >= 20:
                data = game.to_dict()
                identity = {
                    "lexicon_name": game.lexicon.name,
                    "board": data["board"],
                    "turn": game.turn,
                    "scores": list(game.scores),
                    "consecutive_zeros": game.consecutive_zeros,
                    "racks": [sorted(rack) for rack in data["racks"]],
                }
                identity_bytes = json.dumps(
                    identity, sort_keys=True, separators=(",", ":")
                ).encode("utf-8")
                self.attempt["candidate"] = {
                    "state": data,
                    "identity_sha256": hashlib.sha256(identity_bytes).hexdigest(),
                    "legal_plays": len(plays),
                    "root_player": game.turn,
                }
                raise CapturedState
        return self.greedy.choose(view)


def persist(payload):
    OUT.parent.mkdir(parents=True, exist_ok=True)
    temp = OUT.with_suffix(".json.tmp")
    temp.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    temp.replace(OUT)


def collect():
    lex_path = Path(default_lexicon_path()).resolve()
    lex = get_cached_lexicon(str(lex_path))
    started = time.perf_counter()
    payload = {
        "experiment_id": "M-614",
        "status": "COLLECTING",
        "purpose": "position feasibility only; no exact-search arm outcomes",
        "seed_range": [FIRST_SEED, LAST_SEED],
        "seeds_are_competitive_panel_seeds": False,
        "selection": {
            "bag_empty": True,
            "rack_total_min": 8,
            "rack_total_max": 12,
            "minimum_legal_plays": 20,
            "development_states": SPLIT_SIZE,
            "heldout_states": SPLIT_SIZE,
        },
        "lexicon": {"name": lex.name, "path": str(lex_path)},
        "attempts": [],
        "development": [],
        "heldout": [],
    }
    seen = set()
    persist(payload)

    for seed in range(FIRST_SEED, LAST_SEED + 1):
        if time.perf_counter() - started >= WALL_CAP_SECONDS:
            payload["status"] = "INCOMPLETE_WALL_CAP"
            break
        game = Game.new(lex, seed=seed)
        attempt = {"seed": seed, "eligible_checks": [], "candidate": None}
        agents = [CaptureGreedy(game, attempt, lex), CaptureGreedy(game, attempt, lex)]
        try:
            play_match(game, lambda player: agents[player], max_turns=120)
            attempt["status"] = "NO_ELIGIBLE_POSITION"
            attempt["turns"] = len(game.history)
            attempt["end_reason"] = game.end_reason
        except CapturedState:
            candidate = attempt.pop("candidate")
            attempt["status"] = "ELIGIBLE_POSITION"
            attempt["turns"] = len(game.history)
            attempt["end_reason"] = "captured_before_next_move"
            identity_hash = candidate["identity_sha256"]
            if identity_hash in seen:
                attempt["status"] = "DUPLICATE_POSITION"
            else:
                seen.add(identity_hash)
                candidate["seed"] = seed
                candidate["state_id"] = f"m614-{len(seen):03d}"
                if len(payload["development"]) < SPLIT_SIZE:
                    candidate["split"] = "development"
                    payload["development"].append(candidate)
                elif len(payload["heldout"]) < SPLIT_SIZE:
                    candidate["split"] = "heldout"
                    payload["heldout"].append(candidate)
                else:
                    attempt["status"] = "ELIGIBLE_AFTER_COHORT_CLOSED"
        payload["attempts"].append(attempt)
        payload["elapsed_seconds"] = round(time.perf_counter() - started, 3)
        payload["selected_development"] = len(payload["development"])
        payload["selected_heldout"] = len(payload["heldout"])
        persist(payload)
        print(
            f"seed={seed} status={attempt['status']} "
            f"dev={len(payload['development'])}/{SPLIT_SIZE} "
            f"heldout={len(payload['heldout'])}/{SPLIT_SIZE}",
            flush=True,
        )
        if len(payload["development"]) == SPLIT_SIZE and len(payload["heldout"]) == SPLIT_SIZE:
            payload["status"] = "COHORT_COMPLETE"
            break
    else:
        payload["status"] = "SEED_RANGE_EXHAUSTED"

    if payload["status"] == "COLLECTING":
        payload["status"] = "SEED_RANGE_EXHAUSTED"
    payload["elapsed_seconds"] = round(time.perf_counter() - started, 3)
    payload["selected_development"] = len(payload["development"])
    payload["selected_heldout"] = len(payload["heldout"])
    payload["collector_sha256"] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    persist(payload)
    print(json.dumps({
        "status": payload["status"],
        "attempted_seeds": len(payload["attempts"]),
        "development": len(payload["development"]),
        "heldout": len(payload["heldout"]),
        "elapsed_seconds": payload["elapsed_seconds"],
        "output": str(OUT),
    }, indent=2))


if __name__ == "__main__":
    collect()
