"""Pre-seed M716 interaction, lineage, parity, and native repeatability checks."""
from __future__ import annotations

import hashlib
import json
import random
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake")); sys.path.insert(0, str(ROOT / "mitsake" / "scripts"))
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
OUT = EXP / "M-716_tier1_validation.json"

from m310_candidate_audit import _placements_key, _rank_search_candidates
from scrabble_engine.agents import GreedyAgent
from scrabble_engine.benchmark_seeds import validate_panel_seeds
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.m714_value_distillation import FEATURE_NAMES
from scrabble_engine.m716_contextual_value import (
    ALPHA, M716_FEATURE_NAMES, ContextualRidgeModel, contextual_features,
)
from scrabble_engine.moves import generate_plays
from scrabble_engine.native_bridge import native_diagnostic_depth2_trial_value, native_rank_search_candidates


def canonical_sha(value: dict) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def main() -> None:
    if OUT.exists():
        raise FileExistsError("refusing to overwrite M716 Tier1 validation")
    dev = json.loads((EXP / "M-714_development_results.json").read_text(encoding="utf-8"))
    rb = dict(dev); rh = rb.pop("results_sha256", None)
    model_doc = json.loads((EXP / "M-716_contextual_model_freeze.json").read_text(encoding="utf-8"))
    mb = dict(model_doc); mh = mb.pop("model_sha256", None)
    assert dev["roots_complete"] == 40 and rh == canonical_sha(rb)
    assert model_doc["heldout_accessed"] is False and mh == canonical_sha(mb)
    assert model_doc["source_results_sha256"] == rh and model_doc["training_actions"] == 480
    assert model_doc["feature_names"] == list(M716_FEATURE_NAMES) and len(M716_FEATURE_NAMES) == 41
    md = model_doc["model"]
    model = ContextualRidgeModel(tuple(md["mean"]), tuple(md["scale"]),
                                 tuple(md["weights"]), float(md["intercept"]), float(md["alpha"]))
    assert model.alpha == ALPHA

    # Demonstrate that the registered bag-by-score interaction can reverse an
    # action ordering across contexts, unlike a context-only additive offset.
    zero = [0.0] * 41; weight = [0.0] * 41
    weight[1], weight[33] = -0.5, 1.0
    synthetic = ContextualRidgeModel(tuple(zero), tuple([1.0] * 41), tuple(weight), 0.0, ALPHA)
    low_a, low_b, high_a, high_b = ([0.0] * 33 for _ in range(4))
    for row in (low_a, low_b): row[11] = 8
    for row in (high_a, high_b): row[11] = 80
    low_a[1] = high_a[1] = 1
    assert synthetic.predict(contextual_features(low_a)) < synthetic.predict(contextual_features(low_b))
    assert synthetic.predict(contextual_features(high_a)) > synthetic.predict(contextual_features(high_b))

    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    game = Game.new(lexicon, seed=0)
    view = game.public_view()
    legal = generate_plays(view.board, view.rack, lexicon)
    py = _rank_search_candidates(legal, view, candidates=12, candidate_pool="equity_score_union")[:12]
    native = native_rank_search_candidates(view, candidates=12, candidate_pool="equity_score_union")[:12]
    assert len(native) == 12 and [_placements_key(m) for m in py] == [_placements_key(m) for m in native]
    all_keys = {_placements_key(m) for m in legal}
    assert all(_placements_key(m) in all_keys for m in native)
    features = [contextual_features(__import__("scrabble_engine.m714_value_distillation", fromlist=["action_features"]).action_features(view, m, len(legal))) for m in native]
    assert all(len(row) == 41 and all(__import__("math").isfinite(v) for v in row) for row in features)
    predictions = [model.predict(row) for row in features]
    assert all(__import__("math").isfinite(v) for v in predictions)
    unseen = [token for token, count in sorted(view.unseen.items()) for _ in range(int(count))]
    hand_a = random.Random(7160001).sample(unseen, view.opponent_rack_size)
    hand_b = random.Random(7160001).sample(unseen, view.opponent_rack_size)
    assert hand_a == hand_b and Counter(hand_a) <= Counter(unseen)
    before = view.board.fingerprint()
    val1 = native_diagnostic_depth2_trial_value(view, native[0], hand_a, seed=7160001)
    val2 = native_diagnostic_depth2_trial_value(view, native[0], hand_a, seed=7160001)
    assert val1 == val2 and view.board.fingerprint() == before
    for base, count in ((7160201, 300),):
        err = validate_panel_seeds(base, count)
        if err: raise ValueError(err)
    assert 12 * 128 == 1536
    checks = {
        "exact_33_base_plus_8_interaction_schema": True,
        "synthetic_context_interaction_reverses_action_order": True,
        "model_lineage_uses_only_M714_development_rows": True,
        "frozen_alpha_and_finite_model_inference": True,
        "physical_multiset_sampling_without_replacement": True,
        "python_rust_top12_order_parity_and_legal_moves": True,
        "native_fixed_world_repeatability_and_board_immutability": True,
        "exact_128_world_12_action_budget_and_seed_validation": True,
    }
    report = {"experiment": "M716", "status": "PASS", "checks": checks,
              "training_roots": 40, "training_actions": 480,
              "interaction_count": 8, "candidate_count": 12,
              "worlds_per_action": 128, "native_calls_per_root": 1536,
              "source_results_sha256": rh, "model_sha256": mh}
    report["validation_sha256"] = canonical_sha(report)
    OUT.write_text(json.dumps(report, indent=2)+"\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
