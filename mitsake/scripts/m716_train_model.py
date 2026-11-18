"""Fit and freeze M716 interaction ridge using only the M714 development split."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
OUT = EXP / "M-716_contextual_model_freeze.json"
DEV = EXP / "M-714_development_results.json"
COHORT = EXP / "M-714_development_cohort.json"

from scrabble_engine.m716_contextual_value import M716_FEATURE_NAMES, contextual_features, fit_contextual_ridge


def canonical_sha(value: dict) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def sha_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    if OUT.exists():
        raise FileExistsError("refusing to overwrite M716 contextual model")
    dev = json.loads(DEV.read_text(encoding="utf-8")); cohort = json.loads(COHORT.read_text(encoding="utf-8"))
    rb = dict(dev); result_hash = rb.pop("results_sha256", None)
    cb = dict(cohort); cohort_hash = cb.pop("cohort_sha256", None)
    if (dev.get("status") != "COMPLETE" or dev.get("roots_complete") != 40
            or result_hash != canonical_sha(rb) or cohort.get("status") != "COHORT_FROZEN"
            or cohort.get("root_count") != 40 or cohort_hash != canonical_sha(cb)
            or dev.get("cohort_sha256") != cohort_hash):
        raise RuntimeError("M716 M714 development inputs failed integrity/size audit")
    features, targets = [], []
    for root in dev["roots"]:
        if len(root["features"]) != 12 or len(root["target_means"]) != 12:
            raise ValueError("M716 source development root schema mismatch")
        for row, target in zip(root["features"], root["target_means"], strict=True):
            features.append(contextual_features(row)); targets.append(float(target))
    model = fit_contextual_ridge(features, targets)
    predictions = [model.predict(row) for row in features]
    residuals = [prediction - target for prediction, target in zip(predictions, targets, strict=True)]
    doc = {"experiment": "M716", "status": "FROZEN_PRE_TARGET_COLLECTION",
           "primary_family": "Evaluation, utility, and learned value/policy models",
           "source_experiment": "M714 development only",
           "training_roots": 40, "training_actions": len(targets),
           "source_cohort_sha256": cohort_hash, "source_results_sha256": result_hash,
           "source_cohort_file_sha256": sha_file(COHORT),
           "source_results_file_sha256": sha_file(DEV),
           "feature_names": list(M716_FEATURE_NAMES), "feature_width": len(M716_FEATURE_NAMES),
           "interaction_names": list(M716_FEATURE_NAMES[33:]),
           "model": model.to_dict(),
           "training_rmse_descriptive": float((sum(x*x for x in residuals)/len(residuals)) ** 0.5),
           "training_mae_descriptive": float(sum(abs(x) for x in residuals)/len(residuals)),
           "heldout_accessed": False,
           "forbidden_inputs": ["M714 heldout values", "all M715 cohort/results/transient comparisons"]}
    doc["model_sha256"] = canonical_sha(doc)
    OUT.write_text(json.dumps(doc, indent=2)+"\n", encoding="utf-8")
    print(json.dumps({"status": doc["status"], "training_roots": doc["training_roots"],
                      "training_actions": doc["training_actions"],
                      "training_rmse_descriptive": doc["training_rmse_descriptive"],
                      "model_sha256": doc["model_sha256"]}, indent=2))


if __name__ == "__main__":
    main()
