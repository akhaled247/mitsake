"""One-shot M867 equal-game-count source-coverage comparison."""
from __future__ import annotations

import json
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
ENGINE = ROOT / "mitsake"
OUT = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments" / "children" / "M-867"
EVENTS = OUT / "source_events.jsonl"
RESULT = OUT / "source_result.json"
sys.path.insert(0, str(ENGINE))

from scrabble_engine.agents import GreedyAgent, HeuristicAgent  # noqa: E402
from scrabble_engine.game import Game  # noqa: E402
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402
from scrabble_engine.m675_information_set import enumerate_hidden_worlds  # noqa: E402
from scrabble_engine.m867_source_population import (  # noqa: E402
    PROFILES, SEED_START, SEED_STOP, coverage_gate, coverage_report, outputs_are_fresh,
    profile_for_seed, source_event,
)
from scrabble_engine.moves import generate_plays  # noqa: E402
from scrabble_engine.m865_qd import check_eligibility  # noqa: E402

WALL_CAP_SECONDS = 900.0


def agents_for(arm: str, profile: int | None):
    if arm == "control":
        return GreedyAgent(), GreedyAgent()
    if profile not in PROFILES:
        raise ValueError("treatment profile is outside the frozen population")
    names = PROFILES[profile]
    factory = {"greedy": GreedyAgent, "heuristic": HeuristicAgent}
    return tuple(factory[name]() for name in names)


def play_until_first_eligible(seed: int, arm: str, profile: int | None,
                              lexicon, agents, deadline: float):
    game = Game.new(lexicon, seed=seed)
    turn_index = 0
    while not game.over:
        if time.monotonic() >= deadline:
            return {
                "seed": seed, "arm": arm, "profile": profile,
                "game_complete": False, "eligible": False,
                "descriptor": None, "turn_index": turn_index,
            }
        if len(game.bag) in (1, 2) and len(game.racks[0]) == 7 and len(game.racks[1]) == 7:
            view = game.public_view(game.turn)
            worlds = enumerate_hidden_worlds(
                {str(k): int(v) for k, v in view.unseen.items() if int(v)},
                opponent_rack_size=view.opponent_rack_size,
                bag_count=view.bag_count,
            )
            plays = generate_plays(view.board, view.rack, view.lexicon)
            check = check_eligibility(
                bag_count=len(game.bag), rack_sizes=(len(game.racks[0]), len(game.racks[1])),
                hidden_world_count=len(worlds), legal_play_count=len(plays),
                board_occupancy=game.board.tile_count(),
            )
            if check.eligible:
                return {
                    "seed": seed, "arm": arm, "profile": profile,
                    "game_complete": True, "eligible": True,
                    "descriptor": list(check.descriptor), "turn_index": turn_index,
                }
        game.apply(agents[game.turn].choose(game.public_view(game.turn)))
        turn_index += 1
    return {
        "seed": seed, "arm": arm, "profile": profile,
        "game_complete": True, "eligible": False,
        "descriptor": None, "turn_index": turn_index,
    }


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    if not outputs_are_fresh(EVENTS, RESULT):
        raise SystemExit("M867 frame already invoked; no resume or replay")
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    started = time.monotonic()
    deadline = started + WALL_CAP_SECONDS
    rows = []
    status = "FRAME_EXHAUSTED"
    with EVENTS.open("x", encoding="utf-8", newline="\n") as stream:
        for seed in range(SEED_START, SEED_STOP + 1):
            for arm in ("control", "treatment"):
                if time.monotonic() >= deadline:
                    status = "WALL_CAP"
                    break
                profile = profile_for_seed(seed) if arm == "treatment" else None
                # Bind the identity before Game.new consumes the paired seed.
                expected_profile = profile_for_seed(seed) if arm == "treatment" else None
                if profile != expected_profile:
                    raise AssertionError("seed/profile binding changed")
                agents = agents_for(arm, profile)
                raw = play_until_first_eligible(seed, arm, profile, lexicon, agents, deadline)
                row = source_event(
                    seed=seed, arm=arm, profile=profile,
                    eligible=raw["eligible"], descriptor=raw["descriptor"],
                    turn_index=raw["turn_index"], game_complete=raw["game_complete"],
                )
                stream.write(json.dumps(row, sort_keys=True) + "\n")
                stream.flush()
                rows.append(row)
                if not row["game_complete"]:
                    status = "WALL_CAP"
                    break
            if status == "WALL_CAP":
                break

    gate = None
    detail = None
    if status == "FRAME_EXHAUSTED":
        try:
            gate = coverage_gate(rows)
            detail = coverage_report(rows)
            status = "PASS_SCREEN" if gate["pass"] else "COVERAGE_GATE_FAIL"
        except ValueError as error:
            status = "INTEGRITY_FAIL"
            gate = {"error": str(error)}
    treatment_eligible = sum(r["eligible"] for r in rows if r["arm"] == "treatment")
    control_eligible = sum(r["eligible"] for r in rows if r["arm"] == "control")
    result = {
        "experiment": "M867", "stage": "source_coverage_only", "status": status,
        "seed_range": [SEED_START, SEED_STOP],
        "game_invocations": len(rows),
        "treatment_games": sum(r["arm"] == "treatment" for r in rows),
        "control_games": sum(r["arm"] == "control" for r in rows),
        "treatment_eligible": treatment_eligible, "control_eligible": control_eligible,
        "treatment_eligible_rate": treatment_eligible / 128 if len(rows) == 256 else None,
        "control_eligible_rate": control_eligible / 128 if len(rows) == 256 else None,
        "gate": gate,
        "coverage_detail": detail,
        "root_states_saved": False, "values_computed": False,
        "wall_seconds": time.monotonic() - started,
    }
    with RESULT.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(result, stream, indent=2)
        stream.write("\n")
    print(json.dumps(result, indent=2))
    return 0 if status == "PASS_SCREEN" else 2


if __name__ == "__main__":
    raise SystemExit(main())
