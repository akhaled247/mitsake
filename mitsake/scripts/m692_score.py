"""Score M692 frozen predictions against separately replayed rack labels."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
PREDICTIONS = EXP / "M-692_predictions.json"
PREDICTION_FREEZE = EXP / "M-692_prediction_freeze.json"
LABELS = EXP / "M-692_labels.json"
OUT = EXP / "M-692_results.json"
REPORT = EXP / "M-692_results.md"
TILE_TYPES = tuple("ABCDEFGHIJKLMNOPQRSTUVWXYZ?")
BOOTSTRAP_SEED = 69_250_001
BOOTSTRAP_REPLICATES = 20_000


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _brier(probabilities: list[float], actual: list[float]) -> float:
    if len(probabilities) != 27 or len(actual) != 27:
        raise ValueError("M692 Brier inputs must have 27 tile types")
    if any(not np.isfinite(value) or value < 0.0 for value in probabilities + actual):
        raise ValueError("M692 Brier inputs must be finite and nonnegative")
    if abs(sum(probabilities) - 1.0) > 1e-12 or abs(sum(actual) - 1.0) > 1e-12:
        raise ValueError("M692 Brier inputs must be normalized")
    return float(np.square(np.asarray(probabilities) - np.asarray(actual)).sum() / 27.0)


def _bootstrap_ci(values: np.ndarray, rng: np.random.Generator) -> list[float]:
    n = len(values)
    draws = np.empty(BOOTSTRAP_REPLICATES, dtype=float)
    chunk = 200
    for start in range(0, BOOTSTRAP_REPLICATES, chunk):
        size = min(chunk, BOOTSTRAP_REPLICATES - start)
        indices = rng.integers(0, n, size=(size, n))
        draws[start:start + size] = values[indices].mean(axis=1)
    return [float(value) for value in np.quantile(draws, [0.025, 0.975])]


def main() -> None:
    if OUT.exists() or REPORT.exists():
        raise FileExistsError("refusing to overwrite one-shot M692 scoring artifacts")
    prediction_bytes = PREDICTIONS.read_bytes()
    predictions = json.loads(prediction_bytes)
    freeze = json.loads(PREDICTION_FREEZE.read_text(encoding="utf-8"))
    labels = json.loads(LABELS.read_text(encoding="utf-8"))
    if freeze.get("predictions_file_sha256") != _sha(prediction_bytes):
        raise RuntimeError("M692 predictions changed after freeze")
    if labels.get("prediction_freeze_sha256") != freeze.get("freeze_sha256"):
        raise RuntimeError("M692 labels do not cite the prediction freeze")
    label_payload = dict(labels)
    recorded_labels_sha = label_payload.pop("labels_sha256", None)
    if recorded_labels_sha != _sha(json.dumps(
            label_payload, sort_keys=True, separators=(",", ":")).encode()):
        raise RuntimeError("M692 labels self-hash mismatch")
    pred_by_id = {row["state_id"]: row for row in predictions["predictions"]}
    label_by_id = {row["state_id"]: row for row in labels["labels"]}
    if len(pred_by_id) != len(predictions["predictions"]):
        raise RuntimeError("duplicate M692 prediction IDs")
    if len(label_by_id) != len(labels["labels"]):
        raise RuntimeError("duplicate M692 rack-label IDs")
    if set(label_by_id) != {
            key for key, row in pred_by_id.items()
            if row["exact"]["status"] == row["particle"]["status"] == "PASS"}:
        raise RuntimeError("M692 released labels do not match complete paired predictions")
    if len(label_by_id) < 20:
        raise RuntimeError("M692 minimum valid group count failed")
    if len({row["source_seed"] for row in predictions["predictions"]}) != len(pred_by_id):
        raise RuntimeError("M692 requires one state per distinct source game")
    paired_rows = []
    for state_id, label in label_by_id.items():
        pred = pred_by_id[state_id]
        actual = label["composition"]
        exact_brier = _brier(pred["exact"]["probabilities"], actual)
        particle_brier = _brier(pred["particle"]["probabilities"], actual)
        uniform_brier = _brier(pred["uniform"], actual)
        paired_rows.append({
            "state_id": state_id, "exact_brier": exact_brier,
            "particle_brier": particle_brier, "uniform_brier": uniform_brier,
            "exact_minus_particle": exact_brier - particle_brier,
            "exact_minus_uniform": exact_brier - uniform_brier,
        })
    exact_pass = predictions["exact_completed"]
    particle_pass = predictions["particle_completed"]
    n_states = len(pred_by_id)
    coverage = min(exact_pass, particle_pass) / n_states
    max_exact_ms = max(
        (float(row["exact"].get("elapsed_ms", 0.0)) for row in predictions["predictions"]
         if row["exact"]["status"] == "PASS"), default=0.0,
    )
    runtime_pass = coverage >= 0.75 and max_exact_ms <= 2000.0
    rng = np.random.default_rng(BOOTSTRAP_SEED)
    primary = np.asarray([row["exact_minus_particle"] for row in paired_rows])
    secondary = np.asarray([row["exact_minus_uniform"] for row in paired_rows])
    primary_ci = _bootstrap_ci(primary, rng)
    secondary_ci = _bootstrap_ci(secondary, rng)
    if not runtime_pass:
        status = "INFEASIBLE_RUNTIME_COVERAGE"
    elif primary.mean() <= -0.00001 and primary_ci[1] < 0 and secondary.mean() <= 0.00010:
        status = "PREDICTIVE_GATE_PASS"
    elif primary_ci[0] > 0:
        status = "EVIDENCE_AGAINST_EXACT_POSTERIOR"
    else:
        status = "INCONCLUSIVE"
    payload = {
        "experiment": "M692", "status": status,
        "prediction_freeze_sha256": freeze["freeze_sha256"],
        "predictions_file_sha256": _sha(prediction_bytes),
        "labels_sha256": recorded_labels_sha,
        "eligible_games": n_states, "paired_complete_games": len(paired_rows),
        "runtime_coverage_fraction": coverage, "max_exact_call_ms": max_exact_ms,
        "mean_exact_brier": float(np.mean([row["exact_brier"] for row in paired_rows])),
        "mean_particle_brier": float(np.mean([row["particle_brier"] for row in paired_rows])),
        "mean_uniform_brier": float(np.mean([row["uniform_brier"] for row in paired_rows])),
        "exact_minus_particle_mean": float(primary.mean()),
        "exact_minus_particle_ci95": primary_ci,
        "exact_minus_uniform_mean": float(secondary.mean()),
        "exact_minus_uniform_ci95": secondary_ci,
        "paired_rows": paired_rows,
        "seeded_game_cluster_bootstrap": BOOTSTRAP_SEED,
        "bootstrap_replicates": BOOTSTRAP_REPLICATES,
        "strength_or_production_inference": False,
    }
    payload["result_sha256"] = _sha(json.dumps(
        payload, sort_keys=True, separators=(",", ":")).encode())
    OUT.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    lines = [
        "# M692 results: exact low-bag rack prediction",
        "",
        f"**Status:** {status}",
        f"**Eligible paired game groups:** {len(paired_rows)} / {n_states}",
        f"**Runtime coverage:** {coverage:.3%}; max exact call {max_exact_ms:.3f}ms",
        f"**Exact minus particle Brier:** {primary.mean():+.8f}, paired game-bootstrap 95% CI [{primary_ci[0]:+.8f}, {primary_ci[1]:+.8f}]",
        f"**Exact minus uniform Brier:** {secondary.mean():+.8f}, paired game-bootstrap 95% CI [{secondary_ci[0]:+.8f}, {secondary_ci[1]:+.8f}]",
        "",
        "This is a local RandomAgent predictive diagnostic. It is not a competitive-strength result and does not authorize integration or promotion.",
    ]
    REPORT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in payload.items() if key != "paired_rows"}, indent=2))


if __name__ == "__main__":
    main()
