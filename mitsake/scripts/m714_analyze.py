"""Integrity audit, fit/freeze M714 development model, and one-shot heldout analysis."""
from __future__ import annotations

import argparse
import hashlib
import json
import statistics
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
DEV_ROOTS, HELDOUT_ROOTS, ACTIONS = 40, 20, 12


def canonical_sha(value: dict) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def audit(stage: str):
    cohort = json.loads((EXP / f"M-714_{stage}_cohort.json").read_text(encoding="utf-8"))
    result = json.loads((EXP / f"M-714_{stage}_results.json").read_text(encoding="utf-8"))
    quota = DEV_ROOTS if stage == "development" else HELDOUT_ROOTS
    if cohort.get("status") != "COHORT_FROZEN" or cohort.get("root_count") != quota:
        raise ValueError(f"M714 {stage} cohort incomplete")
    cb = dict(cohort); cohort_hash = cb.pop("cohort_sha256", None)
    if cohort_hash != canonical_sha(cb):
        raise ValueError(f"M714 {stage} cohort checksum mismatch")
    rb = dict(result); result_hash = rb.pop("results_sha256", None)
    if result.get("status") != "COMPLETE" or result.get("roots_complete") != quota or result_hash != canonical_sha(rb):
        raise ValueError(f"M714 {stage} results incomplete/checksum mismatch")
    if result.get("cohort_sha256") != cohort_hash or len(result["roots"]) != quota:
        raise ValueError(f"M714 {stage} cohort/result linkage mismatch")
    for index, (root, source) in enumerate(zip(result["roots"], cohort["roots"], strict=True)):
        if (root["source_seed"], root["turn_index"]) != (source["source_seed"], source["turn_index"]):
            raise ValueError(f"M714 {stage} root source/order mismatch at {index}")
        expected_calls = ACTIONS * (24 if stage == "development" else 128)
        if root["evaluations"] != expected_calls or root["per_action_counts"] != [expected_calls // ACTIONS] * ACTIONS:
            raise ValueError(f"M714 {stage} unequal/incomplete native call budget at root {index}")
        if len(root["world_ids"]) != expected_calls // ACTIONS or len(set(root["world_ids"])) != len(root["world_ids"]):
            raise ValueError(f"M714 {stage} world IDs incomplete or repeated")
        if len(root["evaluator_ids"]) != expected_calls // ACTIONS or len(set(root["evaluator_ids"])) != len(root["evaluator_ids"]):
            raise ValueError(f"M714 {stage} evaluator IDs incomplete or repeated")
        if len(root["world_digests"]) != expected_calls // ACTIONS:
            raise ValueError(f"M714 {stage} sampled-world digest coverage incomplete")
        if stage == "development":
            if len(root["features"]) != ACTIONS or any(len(x) != 33 for x in root["features"]):
                raise ValueError("M714 development feature schema mismatch")
            if (len(root["target_means"]) != ACTIONS or not np.isfinite(root["target_means"]).all()
                    or not np.isfinite(root["features"]).all()):
                raise ValueError("M714 development target values invalid")
        else:
            if (root["evaluations"] != 1536 or len(root["predictions"]) != ACTIONS
                    or not np.isfinite(root["predictions"]).all()
                    or len(root["reference_candidate_means"]) != ACTIONS
                    or not np.isfinite(root["reference_candidate_means"]).all()
                    or not np.isfinite([root["model_regret"], root["equity_regret"], root["inference_ms"]]).all()):
                raise ValueError("M714 heldout predictions/reference incomplete")
    if stage == "heldout":
        dev = json.loads((EXP / "M-714_development_results.json").read_text(encoding="utf-8"))
        dev_worlds = {item for root in dev["roots"] for item in root["world_ids"]}
        dev_evals = {item for root in dev["roots"] for item in root["evaluator_ids"]}
        held_worlds = {item for root in result["roots"] for item in root["world_ids"]}
        held_evals = {item for root in result["roots"] for item in root["evaluator_ids"]}
        if dev_worlds & held_worlds or dev_evals & held_evals:
            raise ValueError("M714 discovery and heldout RNG identifiers overlap")
        model_doc = json.loads((EXP / "M-714_model_freeze.json").read_text(encoding="utf-8"))
        mb = dict(model_doc); mhash = mb.pop("model_sha256", None)
        model_file_sha = hashlib.sha256((EXP / "M-714_model_freeze.json").read_bytes()).hexdigest()
        if mhash != canonical_sha(mb) or model_file_sha != result.get("model_sha256"):
            raise ValueError("M714 heldout model freeze/results linkage invalid")
        if model_doc["cohort_sha256"] != dev["cohort_sha256"] or model_doc["results_sha256"] != dev["results_sha256"]:
            raise ValueError("M714 model was not fit from the frozen development data")
    return cohort, result


def fit_development(cohort: dict, result: dict) -> dict:
    from scrabble_engine.m714_value_distillation import FEATURE_NAMES, fit_ridge
    x = [features for root in result["roots"] for features in root["features"]]
    y = [target for root in result["roots"] for target in root["target_means"]]
    model = fit_ridge(x, y, alpha=10.0)
    predictions = np.asarray([model.predict(row) for row in x])
    residual = predictions - np.asarray(y)
    doc = {"experiment": "M714", "status": "FROZEN_BEFORE_HELDOUT_VALUES",
           "training_roots": len(result["roots"]), "training_actions": len(y),
           "cohort_sha256": cohort["cohort_sha256"], "results_sha256": result["results_sha256"],
           "feature_names": list(FEATURE_NAMES), "model": model.to_dict(),
           "training_rmse_descriptive": float(np.sqrt(np.mean(residual ** 2))),
           "training_mae_descriptive": float(np.mean(np.abs(residual))),
           "heldout_accessed": False}
    doc["model_sha256"] = canonical_sha(doc)
    model_path = EXP / "M-714_model_freeze.json"
    if model_path.exists():
        raise FileExistsError("refusing to overwrite M714 frozen model")
    model_path.write_text(json.dumps(doc, indent=2)+"\n", encoding="utf-8")
    return doc


def bootstrap(values: list[float]) -> list[float]:
    rng = np.random.default_rng(7140001)
    data = np.asarray(values, dtype=np.float64)
    samples = np.mean(rng.choice(data, size=(10_000, len(data)), replace=True), axis=1)
    return [float(np.quantile(samples, .025)), float(np.quantile(samples, .975))]


def main():
    parser = argparse.ArgumentParser(); parser.add_argument("--stage", choices=("development", "heldout"), required=True)
    stage = parser.parse_args().stage
    if stage == "heldout" and not (EXP / "M-714_development_analysis_freeze.json").is_file():
        raise RuntimeError("M714 heldout analysis requires frozen development analysis")
    cohort, result = audit(stage)
    analysis_path = EXP / f"M-714_{stage}_analysis.json"
    if analysis_path.exists():
        raise FileExistsError(f"refusing to overwrite M714 {stage} analysis")
    if stage == "development":
        model = fit_development(cohort, result)
        report = {"experiment": "M714", "stage": stage, "integrity": "PASS",
                  "complete_roots": len(result["roots"]),
                  "training_actions": model["training_actions"],
                  "training_rmse_descriptive": model["training_rmse_descriptive"],
                  "training_mae_descriptive": model["training_mae_descriptive"],
                  "model_sha256": model["model_sha256"], "heldout_accessed": False}
        freeze = {**report, "cohort_sha256": cohort["cohort_sha256"],
                  "results_sha256": result["results_sha256"]}
        freeze["freeze_sha256"] = canonical_sha(freeze)
        freeze_path = EXP / "M-714_development_analysis_freeze.json"
        if freeze_path.exists():
            raise FileExistsError("refusing to overwrite M714 development analysis freeze")
        freeze_path.write_text(json.dumps(freeze, indent=2)+"\n", encoding="utf-8")
    else:
        freeze = json.loads((EXP / "M-714_development_analysis_freeze.json").read_text(encoding="utf-8"))
        fb = dict(freeze); claimed = fb.pop("freeze_sha256", None)
        if claimed != canonical_sha(fb) or freeze.get("heldout_accessed") is not False:
            raise RuntimeError("M714 development analysis freeze invalid or heldout-accessed")
        if freeze.get("model_sha256") != json.loads((EXP / "M-714_model_freeze.json").read_text(encoding="utf-8")).get("model_sha256"):
            raise RuntimeError("M714 development analysis/model freeze linkage mismatch")
        root_deltas = [root["model_regret"] - root["equity_regret"] for root in result["roots"]]
        interval = bootstrap(root_deltas)
        infer_ms = [float(root["inference_ms"]) for root in result["roots"]]
        mean_delta = statistics.fmean(root_deltas)
        runtime_pass = float(np.quantile(infer_ms, .95)) <= 100.0
        gate = (len(root_deltas) >= 16 and mean_delta <= -1.0 and interval[1] < 0 and runtime_pass)
        evidence_against = len(root_deltas) >= 16 and interval[0] > 0
        report = {"experiment": "M714", "stage": stage, "integrity": "PASS",
                  "complete_roots": len(root_deltas),
                  "primary_contrast": "ridge_model_minus_static_equity_simple_regret",
                  "mean_regret_delta": mean_delta, "root_bootstrap_95": interval,
                  "bootstrap_seed": 7140001, "bootstrap_replicates": 10_000,
                  "model_mean_regret": statistics.fmean(root["model_regret"] for root in result["roots"]),
                  "equity_mean_regret": statistics.fmean(root["equity_regret"] for root in result["roots"]),
                  "model_oracle_match_rate": statistics.fmean(float(root["model_choice"] == root["oracle_choice"]) for root in result["roots"]),
                  "equity_oracle_match_rate": statistics.fmean(float(root["equity_choice"] == root["oracle_choice"]) for root in result["roots"]),
                  "model_inference_p95_ms": float(np.quantile(infer_ms, .95)),
                  "mean_inference_ms": statistics.fmean(infer_ms),
                  "advance_gate": "ADVANCE" if gate else ("EVIDENCE_AGAINST" if evidence_against else "INCONCLUSIVE"),
                  "runtime_guard": "PASS" if runtime_pass else "FAIL",
                  "development_model_sha256": freeze["model_sha256"],
                  "interpretation_limit": "local fixed-depth action-value diagnostic; not strength evidence"}
    analysis_path.write_text(json.dumps(report, indent=2)+"\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
