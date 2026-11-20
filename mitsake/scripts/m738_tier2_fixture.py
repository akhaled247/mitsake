"""One-shot M738 local fixture: exact feasibility and physical-index parity only."""
from __future__ import annotations

import copy
import hashlib
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
OUT = EXP / "M-738_tier2_fixture_v02.json"
RESERVATION = EXP / "M-738_tier2_reservation_v02.json"
FRAME = range(7_380_021, 7_380_041)
AGGREGATE_CAP = 900.0
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def _sha(value) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"),
                                  ensure_ascii=True).encode("ascii")).hexdigest()


def _row(game, view, seed: int, legal_count: int, world_count: int) -> dict:
    player = int(view.player)
    sizes = [0, 0]
    sizes[player] = len(view.rack)
    sizes[1 - player] = int(view.opponent_rack_size)
    return {
        "seed": seed, "game_index": 0, "turn_index": len(game.history),
        "player": player, "scores_before": list(view.scores),
        "consecutive_zeros_before": int(game.consecutive_zeros),
        "board_before": ["".join("." if tile is None else tile.token() for tile in line)
                         for line in game.board.grid],
        "acting_rack_before": sorted(tile.token() for tile in view.rack),
        "rack_sizes_before": sizes, "bag_count_before": int(view.bag_count),
        "opponent_rack_size": int(view.opponent_rack_size),
        "unseen_before": {str(k): int(v) for k, v in sorted(view.unseen.items()) if int(v)},
        "legal_play_count": legal_count, "hidden_world_count": world_count,
        "board_occupancy": int(view.board.tile_count()),
        "public_history": [
            {"player": int(h["player"]), "notation": str(h["notation"]),
             "score": int(h["score"]), "scores": list(h["scores"])}
            for h in game.history
        ],
    }


def _run_once() -> dict:
    if OUT.exists():
        raise FileExistsError("M738 Tier 2 artifact exists; fixture frame cannot be rerun")
    from scrabble_engine.agents import RandomAgent
    from scrabble_engine.game import Game, play_match
    from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
    from scrabble_engine.m675_information_set import enumerate_hidden_worlds
    from scrabble_engine.m675_exact_search import (
        SearchBudget, public_state_to_template, worlds_from_public_state,
    )
    from scrabble_engine.m738_discovery import engine_row_to_exact_row, root_seed
    from scrabble_engine.m738_exact import exact_root_regret
    from scrabble_engine.m738_oracle import fixed_first_action_physical_oracle
    from scrabble_engine.moves import generate_plays
    from scripts.m735_discovery import champion_selected_action

    lexicon = get_cached_lexicon(default_lexicon_path())
    started = time.monotonic()
    selected = None
    attempts = []
    for seed in FRAME:
        if time.monotonic() - started >= AGGREGATE_CAP:
            raise TimeoutError("M738 Tier 2 900-second aggregate cap reached")
        game = Game.new(lexicon, seed=seed)
        captured = []
        class Capture:
            def __init__(self, seat: int):
                self.delegate = RandomAgent(seed=seed * 2 + seat, mode="plays")
            def choose(self, view):
                if not captured and len(view.rack) == 7 and int(view.opponent_rack_size) == 7:
                    bag = int(view.bag_count)
                    if bag in (1, 2):
                        plays = generate_plays(view.board, view.rack, lexicon)
                        worlds = enumerate_hidden_worlds(
                            view.unseen, opponent_rack_size=view.opponent_rack_size,
                            bag_count=view.bag_count,
                        )
                        if 12 <= len(plays) <= 120 and 2 <= len(worlds) <= 32:
                            root_game = copy.deepcopy(game)
                            captured.append((_row(game, view, seed, len(plays), len(worlds)),
                                             root_game, copy.deepcopy(view)))
                return self.delegate.choose(view)
        agents = [Capture(0), Capture(1)]
        play_match(game, lambda player: agents[player], max_turns=120)
        if not game.over:
            raise RuntimeError(f"M738 Tier 2 generator game {seed} failed to terminate")
        game.assert_tile_invariant()
        attempts.append({"seed": seed, "eligible": bool(captured), "terminal": True})
        if captured:
            selected = captured[0]
            break
    if selected is None:
        raise RuntimeError("M738 Tier 2 frame had no eligible low-bag root")

    row, root_game, view = selected
    rid = (int(row["seed"]), int(row["game_index"]), int(row["turn_index"]))
    champion_action = champion_selected_action(view, root_seed(rid, "champion"))
    template = public_state_to_template(engine_row_to_exact_row(row), lexicon)
    states = worlds_from_public_state(template, root_player=int(row["player"]))
    started_exact = time.monotonic()
    budget = SearchBudget(max_expansions=250_000, max_seconds=120.0,
                          max_rss_bytes=2 * 1024**3)
    regret, best, fixed = exact_root_regret(
        states, root_player=int(row["player"]), champion_action=champion_action,
        root_decisions=2, budget=budget,
    )
    physical_fixed = fixed_first_action_physical_oracle(
        root_game, root_player=int(row["player"]), root_action=champion_action,
        budget=SearchBudget(max_expansions=250_000, max_seconds=120.0,
                            max_rss_bytes=2 * 1024**3),
    )
    if regret < 0 or fixed != physical_fixed or best < fixed:
        raise AssertionError("M738 Tier 2 exact/physical-index parity failed")
    report = {
        "experiment": "M738", "status": "TIER2_FEASIBLE_PARITY_PASS",
        "frame": [FRAME.start, FRAME.stop - 1], "attempts": attempts,
        "selected_root": {"root_id": list(rid), "descriptor_inputs": {
            "bag_count": row["bag_count_before"],
            "hidden_world_count": row["hidden_world_count"],
            "legal_play_count": row["legal_play_count"],
            "board_occupancy": row["board_occupancy"],
        }, "public_state_sha256": _sha(row)},
        "exact_seconds": time.monotonic() - started_exact,
        "expansions": budget.expansions, "hidden_worlds": len(states),
        "fixed_action_physical_parity": True,
        "regret_or_score_values_retained": False,
        "generator_tile_invariant": True,
    }
    report["artifact_sha256"] = _sha(report)
    OUT.write_text(json.dumps(report, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    RESERVATION.write_text(json.dumps({"experiment": "M738", "status": "COMPLETED",
                                       "artifact_sha256": report["artifact_sha256"]},
                                      sort_keys=True, indent=2) + "\n", encoding="utf-8")
    return report


def run() -> dict:
    if RESERVATION.exists() or OUT.exists():
        raise FileExistsError("M738 Tier 2 frame already invoked; it cannot be rerun")
    reservation = {"experiment": "M738", "status": "INVOKED",
                   "frame": [FRAME.start, FRAME.stop - 1]}
    with RESERVATION.open("x", encoding="utf-8") as stream:
        json.dump(reservation, stream, sort_keys=True, indent=2)
        stream.write("\n")
    try:
        return _run_once()
    except BaseException as exc:
        reservation.update({"status": "RETIRED", "error": f"{type(exc).__name__}: {exc}"})
        RESERVATION.write_text(json.dumps(reservation, sort_keys=True, indent=2) + "\n",
                               encoding="utf-8")
        raise


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
