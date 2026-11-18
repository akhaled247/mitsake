"""Seed-free correctness and native parity gates for M717."""
from __future__ import annotations

import random
import sys
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
OUT = EXP / "M-717_tier1_validation.json"
sys.path.insert(0, str(ROOT / "mitsake")); sys.path.insert(0, str(ROOT / "mitsake" / "scripts"))

from m310_candidate_audit import _placements_key, _rank_search_candidates
from scrabble_engine.agents import GreedyAgent, RandomAgent
from scrabble_engine.benchmark_seeds import validate_panel_seeds
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.m717_box_thirding import select_box_thirding
from scrabble_engine.moves import generate_plays
from scrabble_engine.native_bridge import native_diagnostic_depth2_trial_value, native_rank_search_candidates


def main() -> None:
    if OUT.exists():
        raise FileExistsError("refusing to overwrite M717 Tier1 validation")
    # Exact deterministic fixture covers atomic promotions, deferments, and a
    # fixed budget that ends before the source arm set has been exhausted.
    rewards = {0: (0.0, 0.0), 1: (5.0, 5.0), 2: (3.0, 3.0)}
    b3 = select_box_thirding(3, 4, lambda arm, pull: rewards[arm][pull], seed=7)
    assert b3.choice == 1 and b3.evaluations == 4
    assert b3.discarded == (0,) and (0, 1, (2,)) in b3.boxes

    # Find a fresh, seed-free legal state with the registered 64-action floor.
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    game = Game.new(lexicon, seed=7170001)
    chosen = None
    rng = random.Random(7170002)
    for _ in range(100):
        if game.over:
            break
        view = game.public_view()
        legal = generate_plays(view.board, view.rack, lexicon)
        if len(legal) >= 64 and view.bag_count > 0 and view.opponent_rack_size > 0:
            chosen = view, legal
            break
        agent = GreedyAgent() if game.turn == 0 else RandomAgent(seed=rng.randrange(1 << 30))
        game.apply(agent.choose(view))
        game.assert_tile_invariant()
    if chosen is None:
        raise RuntimeError("seed-free M717 fixture did not reach 64 legal actions")
    view, legal = chosen
    py = _rank_search_candidates(legal, view, candidates=64, candidate_pool="equity_score_union")[:64]
    native = native_rank_search_candidates(view, candidates=64, candidate_pool="equity_score_union")[:64]
    keys = [_placements_key(move) for move in native]
    assert len(keys) == 64 and len(set(keys)) == 64
    assert keys == [_placements_key(move) for move in py]
    legal_keys = {_placements_key(move) for move in legal}
    assert all(key in legal_keys for key in keys)

    unseen = [token for token, count in sorted(view.unseen.items()) for _ in range(count)]
    hands = [random.Random(7170010 + i).sample(unseen, view.opponent_rack_size) for i in range(3)]
    assert all(len(hand) == view.opponent_rack_size for hand in hands)
    assert len(set(tuple(hand) for hand in hands)) == 3
    before = view.board.fingerprint()
    v1 = native_diagnostic_depth2_trial_value(view, native[0], hands[0], seed=7170101)
    v2 = native_diagnostic_depth2_trial_value(view, native[0], hands[0], seed=7170101)
    assert v1 == v2 and view.board.fingerprint() == before

    for first, count in ((7170201, 300),):
        error = validate_panel_seeds(first, count)
        if error:
            raise ValueError(error)

    report = {"experiment": "M717", "status": "PASS", "fixture_seed": 7170001,
              "b3_exact_budget_and_box_roles": True, "fixture_legal_actions": len(legal),
              "candidate_count": 64, "native_python_top64_order_parity": True,
              "support_legality_and_uniqueness": True, "fixed_world_repeatability": True,
              "board_immutability": True, "independent_physical_worlds": True,
              "seed_frame_validation": True}
    report["tier1_sha256"] = hashlib.sha256(
        json.dumps(report, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    OUT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
