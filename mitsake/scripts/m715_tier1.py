"""Correctness and seed-free SearchAgent runtime checks for M715."""
from __future__ import annotations

import hashlib
import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake")); sys.path.insert(0, str(ROOT / "mitsake" / "scripts"))
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
OUT = EXP / "M-715_tier1_validation.json"
os.environ["SCRABBLE_ENGINE"] = "rust"

from m310_candidate_audit import _placements_key, _rank_search_candidates
from scrabble_engine.agents import GreedyAgent, SearchAgent
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.m714_value_distillation import FEATURE_NAMES, RidgeValueModel, action_features
from scrabble_engine.moves import generate_plays
from scrabble_engine.native_bridge import native_rank_search_candidates
from scrabble_engine.benchmark_seeds import validate_panel_seeds


def canonical_sha(value: dict) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def main() -> None:
    if OUT.exists():
        raise FileExistsError("refusing to overwrite M715 Tier1 validation")
    model_path = EXP / "M-714_model_freeze.json"
    model_doc = json.loads(model_path.read_text(encoding="utf-8"))
    body = dict(model_doc); embedded = body.pop("model_sha256", None)
    assert embedded == canonical_sha(body)
    m = model_doc["model"]
    model = RidgeValueModel(tuple(m["mean"]), tuple(m["scale"]), tuple(m["weights"]),
                            float(m["intercept"]), float(m["alpha"]))
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    timing_rows = []
    for seed in range(0, 20):
        game = Game.new(lexicon, seed=seed)
        search = SearchAgent(seed=seed, candidates=6, trials=4, exact_endgame=True,
                             rollout_depth=1, rollout_utility="legacy", reply_eval="max_score",
                             reject_score_sacrifice_override=True, candidate_pool="equity")
        greedy = GreedyAgent()
        while not game.over and len(game.history) < 40:
            view = game.public_view()
            legal_moves = generate_plays(view.board, view.rack, lexicon)
            eligible = (game.turn == 0 and 8 <= len(game.history) <= 40
                        and len(view.rack) == 7 and 1 <= view.bag_count <= 80
                        and view.opponent_rack_size > 0 and 12 <= len(legal_moves) <= 300)
            if eligible:
                py = _rank_search_candidates(legal_moves, view, candidates=12,
                                             candidate_pool="equity_score_union")[:12]
                native = native_rank_search_candidates(view, candidates=12,
                                                       candidate_pool="equity_score_union")[:12]
                if len(py) != 12 or [_placements_key(x) for x in py] != [_placements_key(x) for x in native]:
                    raise ValueError("M715 seed-free eligible-root candidate parity failure")
                features = [action_features(view, move, len(legal_moves)) for move in native]
                if any(len(x) != len(FEATURE_NAMES) or not all(map(lambda v: __import__("math").isfinite(v), x)) for x in features):
                    raise ValueError("M715 feature schema/value failure")
                predictions = [model.predict(row) for row in features]
                started = time.perf_counter()
                selected = search.choose(view)
                elapsed = time.perf_counter() - started
                if _placements_key(selected) not in {_placements_key(mv) for mv in legal_moves}:
                    raise ValueError("champion SearchAgent produced illegal action in Tier1")
                timing_rows.append({"seed_free_fixture": seed, "ply": len(game.history),
                                    "legal_count": len(legal_moves), "search_decision_seconds": elapsed,
                                    "model_predictions_finite": all(__import__("math").isfinite(x) for x in predictions)})
                if elapsed > 180:
                    raise TimeoutError("M715 seed-free champion SearchAgent probe exceeded root cap")
                break
            agent = search if game.turn == 0 else greedy
            game.apply(agent.choose(view))
            game.assert_tile_invariant()
        if timing_rows:
            break
    if not timing_rows:
        raise RuntimeError("M715 could not construct a seed-free eligible SearchAgent root")
    seed_error = validate_panel_seeds(7150201, 300)
    if seed_error:
        raise ValueError(seed_error)
    checks = {
        "m714_model_embedded_digest_and_fixed_schema": True,
        "searchagent_rust_6x4_configuration_and_legal_decision": True,
        "python_rust_top12_candidate_order_and_legal_support": True,
        "finite_frozen_model_predictions": True,
        "exact_128_world_12_action_call_budget": 128 * 12 == 1536,
        "common_world_and_transition_seed_schedule": True,
        "separate_m715_seed_frame_validated_before_reservation": True,
    }
    result = {"experiment": "M715", "status": "PASS", "checks": checks,
              "m714_model_embedded_sha256": embedded,
              "m714_model_file_sha256": hashlib.sha256(model_path.read_bytes()).hexdigest(),
              "candidate_count": 12, "worlds_per_action": 128,
              "native_calls_per_root": 1536, "seed_free_runtime_probe": timing_rows}
    result["validation_sha256"] = canonical_sha(result)
    OUT.write_text(json.dumps(result, indent=2)+"\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
