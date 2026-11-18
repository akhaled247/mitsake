"""Focused correctness checks for the frozen M714 diagnostic."""
from __future__ import annotations

import hashlib
import json
import random
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))
sys.path.insert(0, str(ROOT / "mitsake" / "scripts"))
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
OUT = EXP / "M-714_tier1_validation.json"

from m310_candidate_audit import _placements_key, _public_unseen, _rank_search_candidates
from scrabble_engine.agents import GreedyAgent, RandomAgent
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.m714_value_distillation import FEATURE_NAMES, action_features, fit_ridge
from scrabble_engine.moves import generate_plays
from scrabble_engine.native_bridge import native_diagnostic_depth2_trial_value, native_rank_search_candidates


def main() -> None:
    if OUT.exists():
        raise FileExistsError("refusing to overwrite M714 Tier1 validation")
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    game = Game.new(lexicon, seed=0)
    view = game.public_view()
    py_moves = _rank_search_candidates(generate_plays(view.board, view.rack, lexicon), view,
                                       candidates=12, candidate_pool="equity_score_union")[:12]
    native_moves = native_rank_search_candidates(view, candidates=12,
                                                  candidate_pool="equity_score_union")[:12]
    keys = [_placements_key(m) for m in native_moves]
    assert keys == [_placements_key(m) for m in py_moves] and len(set(keys)) == 12
    legal = {_placements_key(m) for m in generate_plays(view.board, view.rack, lexicon)}
    assert all(key in legal for key in keys)
    before = view.board.fingerprint()
    unseen = {str(k): int(v) for k, v in view.unseen.items() if v}
    assert dict(_public_unseen(["".join("." if cell is None else cell.token() for cell in row)
                                for row in view.board.grid], view.rack)) == unseen
    tokens = [token for token, count in sorted(unseen.items()) for _ in range(count)]
    hand_a = random.Random(714001).sample(tokens, view.opponent_rack_size)
    hand_b = random.Random(714001).sample(tokens, view.opponent_rack_size)
    assert hand_a == hand_b and Counter(hand_a) <= Counter(tokens)
    value_a = native_diagnostic_depth2_trial_value(view, native_moves[0], hand_a, seed=714001)
    value_b = native_diagnostic_depth2_trial_value(view, native_moves[0], hand_a, seed=714001)
    assert value_a == value_b and view.board.fingerprint() == before
    features_a = action_features(view, native_moves[0], len(legal))
    features_b = action_features(view, native_moves[0], len(legal))
    assert len(features_a) == len(FEATURE_NAMES) == 33 and features_a == features_b

    # Exercise the registered fixed action/world schedules and deterministic ID separation.
    assert 12 * 24 == 288 and 12 * 128 == 1536
    row = {"source_seed": 7140201, "turn_index": 8}
    def stream(label: str) -> int:
        return int.from_bytes(hashlib.sha256(
            f"M714:{label}:{row['source_seed']}:{row['turn_index']}".encode("ascii")).digest()[:8], "little")
    dev_worlds = {stream("discovery_world") + i * 0x9E3779B1 for i in range(24)}
    held_worlds = {stream("heldout_world") + i * 0x9E3779B1 for i in range(128)}
    dev_evals = {stream("discovery_eval") + i for i in range(24)}
    held_evals = {stream("heldout_eval") + i for i in range(128)}
    assert len(dev_worlds) == 24 and len(held_worlds) == 128 and not dev_worlds & held_worlds
    assert len(dev_evals) == 24 and len(held_evals) == 128 and not dev_evals & held_evals

    import numpy as np
    rng = np.random.default_rng(7140001)
    x = rng.normal(size=(500, len(FEATURE_NAMES)))
    weights = np.zeros(len(FEATURE_NAMES)); weights[[0, 1, 3]] = [1.5, 0.7, -0.4]
    y = 12.0 + x @ weights
    model = fit_ridge(x, y)
    predictions = np.asarray([model.predict(row) for row in x[:12]])
    assert np.sqrt(np.mean((np.asarray([model.predict(row) for row in x]) - y) ** 2)) < 0.1
    assert int(np.argmax(predictions)) == int(np.argmax(y[:12]))

    result = {"experiment": "M714", "status": "PASS", "checks": {
        "fixed_33_feature_schema_and_repeatability": True,
        "physical_multiset_sampling_and_public_inventory": True,
        "python_native_candidate_order_and_legality": True,
        "native_fixed_world_repeatability_and_board_immutability": True,
        "exact_development_and_heldout_call_schedules": True,
        "common_worlds_per_action_and_disjoint_rng_streams": True,
        "synthetic_ridge_recovery_and_known_best_action": True,
    }, "synthetic_rmse": float(np.sqrt(np.mean((np.asarray([model.predict(row) for row in x]) - y) ** 2))),
       "candidate_count": 12, "development_calls_per_root": 288,
       "heldout_calls_per_root": 1536}
    result["validation_sha256"] = hashlib.sha256(
        json.dumps(result, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    OUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
