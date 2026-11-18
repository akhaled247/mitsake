"""M721 frozen-model provenance and pre-call serialization schema checks."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
OUT = EXP / "M-721_tier1_validation.json"
M719 = EXP / "M-719_model_freeze.json"
M714 = EXP / "M-714_model_freeze.json"
sys.path.insert(0, str(ROOT / "mitsake"))

from scrabble_engine.m719_pairwise_ranker import PairwiseRanker
from scrabble_engine.m714_value_distillation import RidgeValueModel
from scrabble_engine.m721_transfer import make_result_shell


def canonical_sha(data: dict) -> str:
    return hashlib.sha256(json.dumps(data, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def main() -> None:
    if OUT.exists():
        raise FileExistsError("refusing to overwrite M721 Tier1 validation")
    pair_doc = json.loads(M719.read_text(encoding="utf-8")); pair_body = dict(pair_doc)
    pair_sha = pair_body.pop("model_sha256", None)
    ridge_doc = json.loads(M714.read_text(encoding="utf-8")); ridge_body = dict(ridge_doc)
    ridge_sha = ridge_body.pop("model_sha256", None)
    if (pair_sha != "864b87991c938241807b07d3bd42629c380ca930e968ad7c4ab5e3595d677d35"
            or pair_sha != canonical_sha(pair_body)
            or pair_doc.get("heldout_accessed") is not False
            or pair_doc.get("training_roots") != 40
            or pair_doc.get("training_input_results_sha256") != ridge_doc.get("results_sha256")
            or ridge_sha != canonical_sha(ridge_body)
            or ridge_doc.get("heldout_accessed") is not False):
        raise RuntimeError("M721 frozen M719/M714 model provenance check failed")
    pm, rm = pair_doc["model"], ridge_doc["model"]
    pair = PairwiseRanker(tuple(pm["mean"]), tuple(pm["scale"]), tuple(pm["weights"]))
    ridge = RidgeValueModel(tuple(rm["mean"]), tuple(rm["scale"]), tuple(rm["weights"]),
                            float(rm["intercept"]), float(rm["alpha"]))
    synthetic = [[float(i), float((i * 7) % 5), 0.0] + [0.0] * 30 for i in range(12)]
    p1, p2 = pair.scores(synthetic), pair.scores(synthetic)
    r1, r2 = [ridge.predict(x[:33]) for x in synthetic], [ridge.predict(x[:33]) for x in synthetic]
    if p1 != p2 or r1 != r2:
        raise AssertionError("M721 frozen model predictions are nondeterministic")
    root = {"source_seed": 7210001, "turn_index": 14, "player": 0,
            "search_seat": 0, "opponent_profile": "greedy"}
    keys = [[[[i, 7, chr(65 + i), False]]] for i in range(12)]
    shell = make_result_shell(root, keys, p1, r1, list(range(12)))
    assert len(json.dumps(shell, allow_nan=False)) > 0
    report = {
        "experiment": "M721", "status": "MODEL_SCHEMA_PASS_REAL_FIXTURE_PENDING", "tier": 1,
        "pairwise_model_sha256": pair_sha, "ridge_model_sha256": ridge_sha,
        "m719_training_roots": 40, "m714_heldout_accessed": False,
        "deterministic_frozen_predictions": True,
        "complete_result_schema_validated_before_calls": True,
        "native_calls_in_tier1": 0,
    }
    report["tier1_sha256"] = canonical_sha(report)
    OUT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
