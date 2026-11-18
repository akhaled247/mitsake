"""One-shot, game-clustered M664 sealed-test analysis."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import time
from pathlib import Path
from typing import Any

import numpy as np
import psutil
import torch
from torch import nn
from torch.nn import functional as F

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXPERIMENTS = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
DATA = EXPERIMENTS / "M-664_data"
TRAIN_RESULTS = EXPERIMENTS / "M-664_training_results.json"
BASELINE_CHECKPOINT = EXPERIMENTS / "M-664_checkpoints" / "M664_baseline.pt"
RESULT_JSON = EXPERIMENTS / "M-664_test_analysis.json"
RESULT_MD = EXPERIMENTS / "M-664_outcome_supervised_value_results.md"

if str(ROOT) not in __import__("sys").path:
    __import__("sys").path.insert(0, str(ROOT))

from scripts.m664_train_outcome_model import (
    FactorizedValueModel,
    _batch,
    _group_means,
    evaluate_baseline,
    evaluate_model,
    load_dataset,
)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def paired_game_bootstrap(baseline: np.ndarray, treatment: np.ndarray,
                          replicates: int = 10_000, seed: int = 6645001) -> dict[str, Any]:
    baseline = np.asarray(baseline, dtype=np.float64)
    treatment = np.asarray(treatment, dtype=np.float64)
    if baseline.ndim != 1 or treatment.shape != baseline.shape or len(baseline) < 2:
        raise ValueError("bootstrap needs paired game-level metric arrays with at least two groups")
    if not np.isfinite(baseline).all() or not np.isfinite(treatment).all():
        raise ValueError("bootstrap input contains a non-finite game metric")
    delta = baseline - treatment
    rng = np.random.default_rng(seed)
    draws = np.empty(replicates, dtype=np.float64)
    for index in range(replicates):
        sample = rng.integers(0, len(delta), size=len(delta))
        draws[index] = delta[sample].mean()
    low, high = np.quantile(draws, [0.025, 0.975])
    return {"mean_baseline_minus_treatment": float(delta.mean()),
            "ci95_low": float(low), "ci95_high": float(high),
            "replicates": replicates, "seed": seed}


def verify_test_inputs(test_freeze: Path, input_freeze: Path, test_data_path: Path) -> tuple[dict[str, Any], dict[str, Any]]:
    frozen = json.loads(test_freeze.read_text(encoding="utf-8"))
    if frozen.get("status") != "FROZEN_BEFORE_TEST_LABEL_ACCESS":
        raise ValueError("sealed-test freeze is missing or has already been consumed")
    for item in frozen.get("source_files", []):
        path = REPO / item["path"]
        if not path.is_file() or sha256(path) != item["sha256"]:
            raise ValueError(f"M664 sealed-test source changed: {item['path']}")
    for item in frozen.get("frozen_artifacts", []):
        path = REPO / item["path"]
        if not path.is_file() or sha256(path) != item["sha256"]:
            raise ValueError(f"M664 frozen model/validation artifact changed: {item['path']}")
    inputs = json.loads(input_freeze.read_text(encoding="utf-8"))
    if inputs.get("status") != "FROZEN_BEFORE_TEST_LABEL_ACCESS":
        raise ValueError("sealed-test data freeze is invalid")
    for item in inputs.get("data_files", []):
        path = REPO / item["path"]
        if not path.is_file() or sha256(path) != item["sha256"]:
            raise ValueError(f"M664 sealed-test input changed: {item['path']}")
    audit_path = test_data_path.with_suffix(".audit.json")
    audit = json.loads(audit_path.read_text(encoding="utf-8"))
    if audit.get("status") != "PASS" or audit.get("dataset_sha256") != sha256(test_data_path):
        raise ValueError("M664 sealed-test dataset audit/hash mismatch")
    return frozen, inputs


def _probabilities(model: FactorizedValueModel, data: dict[str, np.ndarray],
                   device: torch.device) -> np.ndarray:
    model.eval()
    chunks = []
    with torch.inference_mode():
        for start in range(0, len(data["outcome"]), 256):
            idx = np.arange(start, min(start + 256, len(data["outcome"])))
            batch = _batch(data, idx, device)
            chunks.append(torch.softmax(model_logits(model, batch), dim=-1).cpu().numpy())
    return np.concatenate(chunks, axis=0)


def model_logits(model: FactorizedValueModel, batch: tuple[torch.Tensor, ...]) -> torch.Tensor:
    from scripts.m664_train_outcome_model import score_observed_actions
    return score_observed_actions(model, batch)


def _calibration(data: dict[str, np.ndarray], treatment_probs: np.ndarray) -> dict[str, Any]:
    y = data["outcome"].astype(np.int64)
    margin = data["baseline"][:, 0] * 500.0
    bag = data["baseline"][:, 1] * 100.0
    phase_labels = np.where(bag < 10, "bag_0_9", np.where(bag < 21, "bag_10_20", "bag_21_100"))
    margin_labels = np.where(margin <= -100, "margin_le_minus100",
                             np.where(margin >= 100, "margin_ge_plus100", "margin_between"))
    result = {}
    for dimension, labels in (("phase", phase_labels), ("score_margin", margin_labels)):
        result[dimension] = {}
        for label in sorted(set(labels.tolist())):
            indices = np.flatnonzero(labels == label)
            if not len(indices):
                continue
            result[dimension][label] = {
                "decisions": int(len(indices)),
                "game_groups": int(len(np.unique(data["game_id"][indices]))),
                "observed_class_rates": (np.bincount(y[indices], minlength=3) / len(indices)).astype(float).tolist(),
                "mean_predicted_class_probabilities": treatment_probs[indices].mean(axis=0).tolist(),
            }
    return result


def _observed_action_runtime(model: FactorizedValueModel, data: dict[str, np.ndarray],
                             device: torch.device) -> dict[str, Any]:
    _, first_rows = np.unique(data["game_id"], return_index=True)
    first_rows.sort()
    timings = []
    max_delta = 0.0
    model.eval()
    for ordinal, row_index in enumerate(first_rows):
        batch = _batch(data, np.asarray([row_index]), device)
        if device.type == "cuda":
            torch.cuda.synchronize(device)
        started = time.perf_counter()
        with torch.inference_mode():
            logits = model_logits(model, batch)
        if device.type == "cuda":
            torch.cuda.synchronize(device)
        timings.append((time.perf_counter() - started) * 1000)
        if ordinal < 10:
            with torch.inference_mode():
                repeated = model_logits(model, batch)
            max_delta = max(max_delta, float((logits - repeated).abs().max().cpu()))
    return {"sample": "first logged decision per test game", "decisions": int(len(timings)),
            "p50_ms": float(np.percentile(timings, 50)),
            "p95_ms": float(np.percentile(timings, 95)),
            "max_ms": float(max(timings)), "determinism_max_abs_logit_delta": max_delta}


def analyze(test_data_path: Path = DATA / "test.npz", test_freeze: Path = DATA / "test_freeze.json",
            input_freeze: Path = DATA / "test_input_freeze.json", result_path: Path = RESULT_JSON,
            report_path: Path = RESULT_MD) -> dict[str, Any]:
    if result_path.exists() or report_path.exists():
        raise FileExistsError("M664 sealed-test analysis is one-shot; output already exists")
    frozen, input_manifest = verify_test_inputs(test_freeze, input_freeze, test_data_path)
    training_result = json.loads(TRAIN_RESULTS.read_text(encoding="utf-8"))
    if training_result.get("status") != "COMPLETE" or not training_result.get("selected_checkpoint"):
        raise ValueError("M664 training did not produce a frozen selected checkpoint")
    test = load_dataset(test_data_path)
    if len(np.unique(test["game_id"])) != 300:
        raise ValueError("M664 sealed test must contain exactly 300 game clusters")
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    selected_path = Path(training_result["selected_checkpoint"])
    if frozen.get("selected_checkpoint_sha256") != sha256(selected_path):
        raise ValueError("selected checkpoint differs from the pre-test freeze")
    if frozen.get("training_result_sha256") != sha256(TRAIN_RESULTS):
        raise ValueError("M664 training result differs from the pre-test freeze")
    checkpoint = torch.load(selected_path, map_location=device, weights_only=False)
    model = FactorizedValueModel().to(device).eval()
    model.load_state_dict(checkpoint["state_dict"])
    baseline = nn.Linear(4, 3, dtype=torch.double)
    baseline.load_state_dict(torch.load(BASELINE_CHECKPOINT, map_location="cpu", weights_only=True))
    baseline.eval()

    model_eval = evaluate_model(model, test, device)
    baseline_eval = evaluate_baseline(baseline, test)
    if not np.array_equal(model_eval["game_ids"], baseline_eval["game_ids"]):
        raise ValueError("treatment and baseline game clusters are misaligned")
    bootstrap = paired_game_bootstrap(baseline_eval["game_nll"], model_eval["game_nll"])
    model_probs = _probabilities(model, test, device)
    labels = test["outcome"].astype(np.int64)
    one_hot = np.eye(3)[labels]
    model_brier_rows = np.square(model_probs - one_hot).sum(axis=1)
    groups, model_brier = _group_means(model_brier_rows, test["game_id"])
    baseline_x = torch.as_tensor(test["baseline"], dtype=torch.double)
    with torch.inference_mode():
        baseline_probs = torch.softmax(baseline(baseline_x), dim=1).numpy()
    baseline_brier_rows = np.square(baseline_probs - one_hot).sum(axis=1)
    _, baseline_brier = _group_means(baseline_brier_rows, test["game_id"])
    if not np.array_equal(groups, model_eval["game_ids"]):
        raise ValueError("Brier metric game IDs are misaligned")
    runtime = _observed_action_runtime(model, test, device)
    process = psutil.Process()
    memory = process.memory_info()
    peak_memory = getattr(memory, "peak_wset", memory.rss)
    nll_gate = bootstrap["mean_baseline_minus_treatment"] >= 0.02 and bootstrap["ci95_low"] > 0
    memory_gate = int(peak_memory) <= 1024**3
    gate = nll_gate and memory_gate
    result = {
        "experiment_id": "M-664",
        "status": "PASS" if gate else ("PREDICTIVE_GATE_FAILED" if not nll_gate else "RESOURCE_GATE_FAILED"),
        "interpretation": "HELD_OUT_LOGGED_ACTION_OUTCOME_PREDICTION_ONLY_NO_STRENGTH_INFERENCE",
        "training_result_sha256": sha256(TRAIN_RESULTS),
        "selected_checkpoint_sha256": sha256(selected_path),
        "test_dataset_sha256": sha256(test_data_path),
        "test_input_freeze_sha256": sha256(input_freeze),
        "test_games": int(len(groups)), "test_decisions": int(len(labels)),
        "baseline": {"game_weighted_nll": baseline_eval["nll_game_weighted"],
                     "game_weighted_accuracy": baseline_eval["accuracy_game_weighted"],
                     "game_weighted_brier": float(baseline_brier.mean())},
        "treatment": {"game_weighted_nll": model_eval["nll_game_weighted"],
                      "game_weighted_accuracy": model_eval["accuracy_game_weighted"],
                      "game_weighted_brier": float(model_brier.mean())},
        "primary_baseline_minus_treatment_nll": bootstrap,
        "prediction_gate": {"point_at_least_0_02": bootstrap["mean_baseline_minus_treatment"] >= 0.02,
                            "ci95_lower_above_zero": bootstrap["ci95_low"] > 0,
                            "passed": nll_gate},
        "class_prevalence_decision_weighted": np.bincount(labels, minlength=3).astype(float).tolist(),
        "calibration_descriptive": _calibration(test, model_probs),
        "observed_action_inference_runtime": runtime,
        "process_peak_memory_bytes": int(peak_memory),
        "memory_gate_below_1gib": memory_gate,
        "overall_adequacy_gate_passed": gate,
        "device": str(device), "labels_accessed": True,
        "test_freeze_sha256": sha256(test_freeze),
        "test_freeze_selected_checkpoint_sha256": frozen.get("selected_checkpoint_sha256"),
        "test_input_freeze_status": input_manifest.get("status"),
    }
    result_path.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    report_path.write_text(_render_report(result), encoding="utf-8")
    return result


def _render_report(result: dict[str, Any]) -> str:
    delta = result["primary_baseline_minus_treatment_nll"]
    return f"""# M664 selected-action outcome prediction results

**Status:** {result['status']}  
**Interpretation:** held-out logged-action prediction only; no Scrabble strength inference.

The treatment-minus-baseline comparison is reported as baseline NLL minus treatment NLL, so positive favors the factorized model. Across {result['test_games']} test games and {result['test_decisions']} logged decisions, the game-weighted improvement was **{delta['mean_baseline_minus_treatment']:+.5f} nats/decision**, with paired game-cluster bootstrap 95% interval **[{delta['ci95_low']:+.5f}, {delta['ci95_high']:+.5f}]**. The preregistered NLL gate requires a point estimate >= +0.02 and lower endpoint > 0; it {'passed' if result['prediction_gate']['passed'] else 'failed'}. The overall adequacy gate also requires peak inference memory below 1 GiB; it {'passed' if result['overall_adequacy_gate_passed'] else 'failed'}.

Baseline/model game-weighted NLL: {result['baseline']['game_weighted_nll']:.5f} / {result['treatment']['game_weighted_nll']:.5f}. Game-weighted accuracy: {result['baseline']['game_weighted_accuracy']:.4f} / {result['treatment']['game_weighted_accuracy']:.4f}. Brier score: {result['baseline']['game_weighted_brier']:.5f} / {result['treatment']['game_weighted_brier']:.5f}.

Observed-action inference p95/max was {result['observed_action_inference_runtime']['p95_ms']:.3f}/{result['observed_action_inference_runtime']['max_ms']:.3f}ms; process peak memory was {result['process_peak_memory_bytes']} bytes. The fitted target is the realized terminal outcome of a logged action. It does not estimate counterfactual values for unplayed legal actions, and passing does not authorize a default or champion change. A separate fresh, compute-matched competitive experiment is required for any strength claim.

Machine-readable artifact: `M-664_test_analysis.json`.
"""


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--test-data", type=Path, default=DATA / "test.npz")
    parser.add_argument("--test-freeze", type=Path, default=DATA / "test_freeze.json")
    parser.add_argument("--input-freeze", type=Path, default=DATA / "test_input_freeze.json")
    parser.add_argument("--result", type=Path, default=RESULT_JSON)
    parser.add_argument("--report", type=Path, default=RESULT_MD)
    args = parser.parse_args()
    print(json.dumps(analyze(args.test_data, args.test_freeze, args.input_freeze,
                             args.result, args.report), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
