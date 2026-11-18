"""Fit/freeze the preregistered M719 ranker from M714 development only."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
DEV = EXP / "M-714_development_results.json"
COHORT = EXP / "M-714_development_cohort.json"
M714_MODEL = EXP / "M-714_model_freeze.json"
OUT = EXP / "M-719_model_freeze.json"
sys.path.insert(0, str(ROOT / "mitsake"))

from scrabble_engine.m719_pairwise_ranker import fit_pairwise_ranker


def canonical_sha(data: dict) -> str:
    return hashlib.sha256(json.dumps(data, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def file_sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    if OUT.exists():
        raise FileExistsError("refusing to overwrite M719 model freeze")
    dev = json.loads(DEV.read_text(encoding="utf-8"))
    cohort = json.loads(COHORT.read_text(encoding="utf-8"))
    control = json.loads(M714_MODEL.read_text(encoding="utf-8"))
    dev_body = dict(dev); dev_hash = dev_body.pop("results_sha256", None)
    cohort_body = dict(cohort); cohort_hash = cohort_body.pop("cohort_sha256", None)
    control_body = dict(control); control_hash = control_body.pop("model_sha256", None)
    if (dev.get("status") != "COMPLETE" or dev.get("roots_complete") != 40
            or dev_hash != canonical_sha(dev_body)
            or cohort.get("status") != "COHORT_FROZEN" or cohort.get("root_count") != 40
            or cohort_hash != canonical_sha(cohort_body)
            or dev.get("cohort_sha256") != cohort_hash
            or control.get("status") != "FROZEN_BEFORE_HELDOUT_VALUES"
            or control.get("training_roots") != 40 or control.get("training_actions") != 480
            or control.get("results_sha256") != dev_hash or control.get("cohort_sha256") != cohort_hash
            or control.get("heldout_accessed") is not False
            or control_hash != canonical_sha(control_body)):
        raise RuntimeError("M714 development-only source data/model integrity check failed")

    roots = []
    for root in dev["roots"]:
        features, means = root.get("features"), root.get("target_means")
        if len(features) != 12 or len(means) != 12 or any(len(row) != 33 for row in features):
            raise ValueError("M714 development action schema mismatch")
        roots.append((features, means))
    model = fit_pairwise_ranker(roots)
    report = {
        "experiment": "M719", "status": "FROZEN_BEFORE_TARGET_COLLECTION",
        "primary_family": "Evaluation, utility, and learned value or policy models",
        "source_experiment": "M714 development split only", "training_roots": len(roots),
        "training_actions": sum(len(x) for x, _ in roots),
        "training_input_cohort_sha256": cohort_hash,
        "training_input_results_sha256": dev_hash,
        "training_input_cohort_file_sha256": file_sha(COHORT),
        "training_input_results_file_sha256": file_sha(DEV),
        "frozen_ridge_control_sha256": control_hash,
        "pair_temperature": model.temperature, "alpha": model.alpha,
        "pairwise_iterations_cap": 100,
        "model": {"mean": list(model.mean), "scale": list(model.scale),
                  "weights": list(model.weights), "temperature": model.temperature,
                  "alpha": model.alpha},
        "forbidden_inputs_accessed": [], "heldout_accessed": False,
    }
    report["model_sha256"] = canonical_sha(report)
    OUT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": report["status"], "training_roots": len(roots),
                      "training_actions": report["training_actions"],
                      "model_sha256": report["model_sha256"]}, indent=2))


if __name__ == "__main__":
    main()
