"""Seed-free full-root workload feasibility probe for M717."""
from __future__ import annotations

import hashlib
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
OUT = EXP / "M-717_seedfree_runtime_probe.json"
sys.path.insert(0, str(ROOT / "mitsake")); sys.path.insert(0, str(ROOT / "mitsake" / "scripts"))

from scrabble_engine.agents import GreedyAgent, RandomAgent
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_plays
from m717_run import evaluate_root


def main() -> None:
    if OUT.exists():
        raise FileExistsError("refusing to overwrite M717 runtime probe")
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    game = Game.new(lexicon, seed=7170003)
    agents = [GreedyAgent(), RandomAgent(seed=7170004)]
    row = None
    while not game.over and len(game.history) < 120:
        view = game.public_view()
        legal = generate_plays(view.board, view.rack, lexicon)
        if (row is None and 8 <= len(game.history) <= 40 and len(view.rack) == 7
                and 1 <= view.bag_count <= 80 and view.opponent_rack_size > 0 and len(legal) >= 64):
            row = {
                "source_seed": 7170003, "turn_index": len(game.history), "player": view.player,
                "generator_profile": "seedfree_fixture", "scores": list(view.scores),
                "consecutive_zeros": game.consecutive_zeros,
                "board": [[None if cell is None else cell.token() for cell in line]
                          for line in game.board.grid],
                "rack": sorted(tile.token() for tile in view.rack),
                "unseen": {str(k): int(v) for k, v in sorted(view.unseen.items()) if v},
                "opponent_rack_size": view.opponent_rack_size, "bag_count": view.bag_count,
                "legal_count": len(legal),
            }
        game.apply(agents[game.turn].choose(view)); game.assert_tile_invariant()
        if row is not None:
            break
    if row is None:
        raise RuntimeError("seed-free M717 runtime fixture missed registered root criteria")
    started = time.perf_counter()
    result = evaluate_root(row, lexicon)
    elapsed = time.perf_counter() - started
    assert result["b3_evaluations"] == 32 and result["reference_calls"] == 2048
    assert sum(result["b3_counts"]) == 32 and elapsed <= 180
    payload = {
        "experiment": "M717", "status": "PASS", "fixture_seed": 7170003,
        "fixture_turn": row["turn_index"], "legal_count": row["legal_count"],
        "treatment_calls": result["b3_evaluations"], "uniform_control_calls": 32,
        "paired_uniform_calls": 32, "independent_reference_calls": result["reference_calls"],
        "total_calls": 2144, "elapsed_seconds": elapsed, "root_cap_seconds": 180,
        "decision_values_retained": False,
    }
    payload["probe_sha256"] = hashlib.sha256(
        json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    OUT.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(payload, indent=2))


if __name__ == "__main__":
    main()
