"""One-shot five-cluster seat-swapped local E4+S8 vs champion screen."""
from __future__ import annotations

import hashlib
import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scrabble_engine.agents import SearchAgent, rust_engine_enabled
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon

REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
FREEZE = EXP / "M-1060_source_freeze.json"
PROGRESS = EXP / "M-1060_progress.jsonl"
PROFILE = EXP / "M-1060_profile.json"
SEEDS = tuple(range(20301522, 20301527))


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_freeze() -> dict:
    freeze = json.loads(FREEZE.read_text(encoding="utf-8"))
    for row in freeze["files"]:
        path = REPO / row["path"]
        if not path.is_file() or sha(path) != row["sha256"]:
            raise RuntimeError(f"frozen file mismatch: {row['path']}")
    if freeze["seed_block"] != [SEEDS[0], SEEDS[-1]]:
        raise RuntimeError("frozen seed block mismatch")
    return freeze


def make_agent(candidate: bool, seed: int) -> SearchAgent:
    return SearchAgent(
        seed=seed,
        candidates=12 if candidate else 6,
        trials=8 if candidate else 4,
        rollout_depth=2 if candidate else 1,
        rollout_depth_ms_cap=1200.0,
        exact_endgame=True,
        exact_endgame_tile_threshold=6,
        reply_eval="max_score",
        rollout_utility="legacy",
        candidate_pool="equity4_score8_budget96" if candidate else "equity",
        reject_score_sacrifice_override=True,
    )


def one_game(seed: int, candidate_player: int, lexicon) -> dict:
    game = Game.new(lexicon, seed=seed, endgame_mode="wespa_double")
    candidate_seed = seed + 10_000
    champion_seed = seed + 20_000
    agents = [
        make_agent(player == candidate_player,
                   candidate_seed if player == candidate_player else champion_seed)
        for player in (0, 1)
    ]
    elapsed_ms = [0.0, 0.0]
    game_started = time.perf_counter()
    decisions = 0
    while not game.over:
        player = game.turn
        decision_started = time.perf_counter()
        move = agents[player].choose(game.public_view())
        elapsed_ms[player] += (time.perf_counter() - decision_started) * 1000.0
        game.apply(move)
        decisions += 1
        if decisions > 240:
            raise RuntimeError(f"turn guard exceeded for seed {seed}")
    wall_ms = (time.perf_counter() - game_started) * 1000.0
    candidate_score = game.scores[candidate_player]
    champion_score = game.scores[1 - candidate_player]
    spread = candidate_score - champion_score
    candidate = agents[candidate_player]
    return {
        "seed": seed,
        "candidate_player": candidate_player,
        "candidate_starts": candidate_player == 0,
        "end_reason": game.end_reason,
        "complete": bool(game.over and game.end_reason != "turn_limit"),
        "turns": len(game.history),
        "scores_by_player": list(game.scores),
        "candidate_score": candidate_score,
        "champion_score": champion_score,
        "candidate_spread": spread,
        "candidate_points": 1.0 if spread > 0 else 0.5 if spread == 0 else 0.0,
        "candidate_decision_wall_ms": round(elapsed_ms[candidate_player], 3),
        "champion_decision_wall_ms": round(elapsed_ms[1 - candidate_player], 3),
        "game_wall_ms": round(wall_ms, 3),
        "candidate_depth2_trials_full": candidate.cumulative_depth2_trials_full,
        "candidate_depth2_trials_fallback": candidate.cumulative_depth2_trials_fallback_depth1,
        "candidate_depth2_cap_hits": candidate.cumulative_depth2_cap_hits,
        "legal_history": len(game.history) == decisions,
    }


def main() -> None:
    if os.environ.get("SCRABBLE_ENGINE", "rust").lower() != "rust" or not rust_engine_enabled():
        raise RuntimeError("current native Rust search backend is required")
    if PROGRESS.exists() or PROFILE.exists():
        raise RuntimeError("M1059 outputs exist; one attempt only")
    freeze = verify_freeze()
    lex_path = default_lexicon_path()
    lexicon = get_cached_lexicon(str(lex_path))
    start = time.perf_counter()
    records = []
    with PROGRESS.open("x", encoding="utf-8") as stream:
        for seed in SEEDS:
            for candidate_player in (0, 1):
                row = one_game(seed, candidate_player, lexicon)
                row["git_head"] = freeze["git_head"]
                stream.write(json.dumps(row, sort_keys=True) + "\n")
                stream.flush()
                os.fsync(stream.fileno())
                records.append(row)
                print(json.dumps({"seed": seed, "candidate_player": candidate_player,
                                  "spread": row["candidate_spread"], "complete": row["complete"]}),
                      flush=True)
    profile = {
        "experiment_id": "M-1060",
        "status": "LOCAL_SCREEN_COMPLETE" if len(records) == 10 and all(x["complete"] for x in records) else "INTEGRITY_FAILURE",
        "seed_block": [SEEDS[0], SEEDS[-1]],
        "games": records,
        "candidate_wdl_points": sum(x["candidate_points"] for x in records),
        "candidate_wins": sum(x["candidate_spread"] > 0 for x in records),
        "draws": sum(x["candidate_spread"] == 0 for x in records),
        "losses": sum(x["candidate_spread"] < 0 for x in records),
        "mean_candidate_spread": sum(x["candidate_spread"] for x in records) / len(records),
        "candidate_decision_wall_ms": sum(x["candidate_decision_wall_ms"] for x in records),
        "champion_decision_wall_ms": sum(x["champion_decision_wall_ms"] for x in records),
        "game_wall_ms": sum(x["game_wall_ms"] for x in records),
        "elapsed_wall_seconds": round(time.perf_counter() - start, 3),
        "interpretation": "Five seat-swapped local clusters; descriptive only, no strength inference.",
    }
    PROFILE.write_text(json.dumps(profile, indent=2) + "\n", encoding="utf-8")
    if profile["status"] != "LOCAL_SCREEN_COMPLETE":
        raise SystemExit("M1059 integrity gate failed; no retries or replacements")


if __name__ == "__main__":
    main()
