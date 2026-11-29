"""One-shot M865 feasibility frame; persists descriptors only, never root states."""
from __future__ import annotations

import json
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
ENGINE = ROOT / "mitsake"
OUT = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments" / "children" / "M-865"
EVENTS = OUT / "feasibility_events.jsonl"
RESULT = OUT / "feasibility_result.json"
sys.path.insert(0, str(ENGINE))

from scrabble_engine.agents import GreedyAgent  # noqa: E402
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402
from scrabble_engine.m865_qd import (  # noqa: E402
    check_eligibility, event_record, feasibility_reached,
)
from scrabble_engine.game import Game  # noqa: E402
from scrabble_engine.moves import generate_plays  # noqa: E402
from scrabble_engine.m675_information_set import enumerate_hidden_worlds  # noqa: E402

SEEDS = range(8651001, 8651265)
WALL_CAP_SECONDS = 900.0


def inspect_seed(seed: int, game_index: int, lexicon, agent, deadline: float):
    game = Game.new(lexicon, seed=seed)
    turn_index = 0
    while not game.over:
        if time.monotonic() >= deadline:
            return event_record(seed, game_index, turn_index,
                                check_eligibility(bag_count=0, rack_sizes=(0, 0),
                                                  hidden_world_count=0, legal_play_count=0,
                                                  board_occupancy=game.board.tile_count())) | {
                                    "reason": "wall_cap"
                                }
        if len(game.bag) in (1, 2) and len(game.racks[0]) == 7 and len(game.racks[1]) == 7:
            view = game.public_view(game.turn)
            worlds = enumerate_hidden_worlds(
                {str(k): int(v) for k, v in view.unseen.items() if int(v)},
                opponent_rack_size=view.opponent_rack_size,
                bag_count=view.bag_count,
            )
            plays = generate_plays(view.board, view.rack, view.lexicon)
            result = check_eligibility(
                bag_count=len(game.bag), rack_sizes=(len(game.racks[0]), len(game.racks[1])),
                hidden_world_count=len(worlds), legal_play_count=len(plays),
                board_occupancy=game.board.tile_count(),
            )
            if result.eligible:
                return event_record(seed, game_index, turn_index, result)
        game.apply(agent.choose(game.public_view(game.turn)))
        turn_index += 1
    return event_record(seed, game_index, turn_index,
                        check_eligibility(bag_count=len(game.bag), rack_sizes=(0, 0),
                                          hidden_world_count=0, legal_play_count=0,
                                          board_occupancy=game.board.tile_count()))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    if EVENTS.exists() or RESULT.exists():
        raise SystemExit("M865 feasibility frame already invoked; no resume/replay")
    lexicon_path = default_lexicon_path()
    lexicon = get_cached_lexicon(str(lexicon_path))
    agent = GreedyAgent()
    cells = {0: set(), 1: set()}
    started = time.monotonic()
    deadline = started + WALL_CAP_SECONDS
    status = "FRAME_EXHAUSTED"
    with EVENTS.open("x", encoding="utf-8", newline="\n") as stream:
        for game_index, seed in enumerate(SEEDS):
            if time.monotonic() >= deadline:
                status = "WALL_CAP"
                break
            row = inspect_seed(seed, game_index, lexicon, agent, deadline)
            stream.write(json.dumps(row, sort_keys=True) + "\n")
            stream.flush()
            if row["reason"] == "wall_cap":
                status = "WALL_CAP"
                break
            if row["eligible"]:
                cells[seed & 1].add(tuple(row["descriptor"]))
            if feasibility_reached(cells):
                status = "PASS"
                break
    common = sorted(list(cell) for cell in cells[0] & cells[1])
    result = {
        "experiment": "M865", "stage": "feasibility_only",
        "status": status,
        "seed_range": [SEEDS.start, SEEDS.stop - 1],
        "games_invoked": sum(1 for _ in EVENTS.open("r", encoding="utf-8")),
        "eligible_cells_even": len(cells[0]),
        "eligible_cells_odd": len(cells[1]),
        "common_descriptor_cells": common,
        "criterion_cells": 16,
        "root_states_saved": False,
        "values_computed": False,
        "wall_seconds": time.monotonic() - started,
    }
    with RESULT.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(result, stream, indent=2)
        stream.write("\n")
    print(json.dumps(result, indent=2))
    return 0 if status == "PASS" else 2


if __name__ == "__main__":
    raise SystemExit(main())
