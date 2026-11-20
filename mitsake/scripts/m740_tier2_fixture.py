"""One-shot M740 low-bag exact/physical-index feasibility fixture."""
from __future__ import annotations

import hashlib
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ENGINE = ROOT / "mitsake"
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
sys.path.insert(0, str(ENGINE))

from scrabble_engine.agents import GreedyAgent, SearchAgent
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.m675_exact_search import (
    SearchBudget, observation_consistent_value, worlds_from_public_state,
)
from scrabble_engine.m675_oracle import observation_consistent_oracle
from scrabble_engine.m738_exact import observation_consistent_fixed_first_value
from scrabble_engine.m738_oracle import fixed_first_action_physical_oracle
from scrabble_engine.moves import generate_plays
from scrabble_engine.game import Game

FIXTURE_SEED = 7400001
RESERVATION = EXP / "M-740_tier2_fixture_reservation.json"
OUT = EXP / "M-740_tier2_fixture_results.json"


def sha_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def main() -> None:
    if OUT.exists():
        raise SystemExit("M740 Tier2 fixture already invoked")
    reservation = json.loads(RESERVATION.read_text(encoding="utf-8"))
    if reservation.get("status") != "RESERVED_PRE_INVOCATION" or reservation.get("fixture_seed") != FIXTURE_SEED:
        raise SystemExit("M740 Tier2 fixture reservation mismatch")
    sources = {
        "m740_qd.py": ENGINE / "scrabble_engine" / "m740_qd.py",
        "m740_tier2_fixture.py": Path(__file__),
    }
    for name, path in sources.items():
        if sha_bytes(path.read_bytes()) != reservation.get("source_sha256", {}).get(name):
            raise SystemExit(f"M740 fixture source changed after reservation: {name}")
    started = time.perf_counter()
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    game = Game.new(lexicon, seed=FIXTURE_SEED)
    greedy = GreedyAgent()
    root = None
    root_worlds = None
    root_plays = None
    while not game.over and game.bag:
        view = game.public_view(game.turn)
        rack_sizes = [len(rack) for rack in game.racks]
        if len(game.bag) in (1, 2) and rack_sizes == [7, 7]:
            from scrabble_engine.m675_information_set import enumerate_hidden_worlds
            worlds = enumerate_hidden_worlds(
                view.unseen, opponent_rack_size=view.opponent_rack_size,
                bag_count=view.bag_count,
            )
            plays = generate_plays(view.board, view.rack, view.lexicon)
            if 2 <= len(worlds) <= 32 and 12 <= len(plays) <= 120:
                root, root_worlds, root_plays = view, worlds, plays
                break
        game.apply(greedy.choose(view))
    if root is None:
        result = {
            "experiment": "M740", "status": "FAIL_FIXTURE_INFEASIBLE",
            "fixture_seed": FIXTURE_SEED, "regret_values_retained": False,
            "strength_inference": False,
        }
        with OUT.open("x", encoding="utf-8", newline="\n") as stream:
            stream.write(json.dumps(result, indent=2) + "\n")
        raise SystemExit("registered M740 fixture did not yield an eligible root; no replacement")

    player = int(root.player)
    champ = SearchAgent(seed=0).choose(root)
    if champ.kind == "play" and not any(champ.placement_key() == m.placement_key() for m in root_plays):
        raise AssertionError("frozen champion action is absent from complete legal set")
    worlds = worlds_from_public_state(game, root_player=player)
    root_template = game
    world_root = worlds
    exact_best_budget = SearchBudget(max_expansions=250_000, max_seconds=120.0,
                                     max_rss_bytes=2 * 1024**3)
    exact_fixed_budget = SearchBudget(max_expansions=250_000, max_seconds=120.0,
                                      max_rss_bytes=2 * 1024**3)
    exact_best_start = time.perf_counter()
    best_value = observation_consistent_value(
        world_root, root_player=player, root_decisions=2, budget=exact_best_budget,
    )
    exact_best_seconds = time.perf_counter() - exact_best_start
    exact_fixed_start = time.perf_counter()
    fixed_value = observation_consistent_fixed_first_value(
        world_root, root_player=player, root_action=champ, root_decisions=2,
        budget=exact_fixed_budget,
    )
    exact_fixed_seconds = time.perf_counter() - exact_fixed_start
    if fixed_value > best_value:
        raise AssertionError("fixed champion action exceeded unrestricted exact value")

    physical_start = time.perf_counter()
    physical_best = observation_consistent_oracle(
        root_template, root_player=player,
        budget=SearchBudget(max_expansions=250_000, max_seconds=120.0,
                            max_rss_bytes=2 * 1024**3),
    )
    physical_fixed = fixed_first_action_physical_oracle(
        root_template, root_player=player, root_action=champ,
        budget=SearchBudget(max_expansions=250_000, max_seconds=120.0,
                            max_rss_bytes=2 * 1024**3),
    )
    physical_seconds = time.perf_counter() - physical_start
    parity = physical_best == best_value and physical_fixed == fixed_value
    if not parity:
        raise AssertionError("M740 exact/physical-index oracle parity failed")
    board_lines = ["".join("." if cell is None else cell.token() for cell in row)
                   for row in root.board.grid]
    root_public_digest = sha_bytes(json.dumps({
        "board": board_lines,
        "rack": sorted(tile.token() for tile in root.rack),
        "unseen": {str(k): int(v) for k, v in sorted(root.unseen.items()) if int(v)},
        "bag_count": int(root.bag_count), "player": player,
        "scores": list(root.scores), "champion_move": champ.placement_key(),
    }, sort_keys=True, separators=(",", ":")).encode())
    elapsed = time.perf_counter() - started
    if elapsed > 900:
        raise TimeoutError("M740 Tier2 aggregate 900-second cap exceeded")
    result = {
        "experiment": "M740", "status": "PASS",
        "stage": "Tier2 exact feasibility and independent physical-index parity",
        "fixture_seed": FIXTURE_SEED,
        "fixture_reservation_sha256": sha_bytes(RESERVATION.read_bytes()),
        "root_public_sha256": root_public_digest,
        "bag_count": int(root.bag_count),
        "distinct_hidden_worlds": len(root_worlds),
        "legal_play_count": len(root_plays),
        "exact_best_seconds": exact_best_seconds,
        "exact_best_expansions": exact_best_budget.expansions,
        "exact_fixed_seconds": exact_fixed_seconds,
        "exact_fixed_expansions": exact_fixed_budget.expansions,
        "physical_oracle_seconds": physical_seconds,
        "exact_physical_index_parity": parity,
        "fixed_value_not_above_unrestricted": True,
        "regret_or_score_values_retained": False,
        "aggregate_wall_seconds": elapsed,
        "aggregate_cap_seconds": 900,
        "strength_inference": False,
    }
    with OUT.open("x", encoding="utf-8", newline="\n") as stream:
        stream.write(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
