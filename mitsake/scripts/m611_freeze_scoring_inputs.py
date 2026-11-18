"""Freeze M611 Phase A outputs and all label-bearing inputs before Phase B."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
FIX = EXP / "M-611_retry1_fixtures"
OUTPUT = EXP / "M-611_retry1_scoring_freeze.json"


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    if OUTPUT.exists():
        raise FileExistsError(f"refusing to overwrite {OUTPUT}")
    predictions = EXP / "M-611_retry1_prediction_rows.json"
    data = json.loads(predictions.read_text(encoding="utf-8"))
    manifest = json.loads((FIX / "fixture_manifest.json").read_text(encoding="utf-8"))
    if data.get("status") != "PREDICTIONS_FROZEN" or data.get("true_leave_labels_read") is not False:
        raise RuntimeError("Phase A predictions are incomplete or not label blind")
    if len(data.get("predictions", [])) != 3 * len(manifest):
        raise RuntimeError("Phase A does not contain exactly three rows per fixture")
    files = [
        "ai-vault-scrabble/AI_Vault/experiments/M-611_budget2_inference_predictive_confirmation_preregistration.md",
        "ai-vault-scrabble/AI_Vault/experiments/M-611_collection_correction_amendment.md",
        "ai-vault-scrabble/AI_Vault/experiments/M-611_retry1_collection_freeze.json",
        "ai-vault-scrabble/AI_Vault/experiments/M-611_retry1_integrity_audit.json",
        "ai-vault-scrabble/AI_Vault/experiments/M-611_retry1_prediction_freeze.json",
        "ai-vault-scrabble/AI_Vault/experiments/M-611_retry1_prediction_rows.json",
        "mitsake/scripts/m611_predict_budget2.py", "mitsake/scripts/m611_score_budget2.py",
        "mitsake/scripts/m611_freeze_scoring_inputs.py",
        "ai-vault-scrabble/AI_Vault/experiments/M-611_retry1_fixtures/fixture_manifest.json",
        "ai-vault-scrabble/AI_Vault/experiments/M-611_retry1_fixtures/true_leaves.json",
        ".tools/macondo-cgp-bot-v0.13.9-context-bound.exe",
        ".tools/macondo-v0.13.9/data/lexica/NWL23.wmp",
        ".tools/onnxruntime-v1.29.1/onnxruntime-win-x64-1.29.1/lib/onnxruntime.dll",
    ]
    for row in manifest:
        stem = f"seed{row['seed']}_game{row['game_index']}"
        files.extend([
            f"ai-vault-scrabble/AI_Vault/experiments/M-611_retry1_fixtures/{stem}.cgp",
            f"ai-vault-scrabble/AI_Vault/experiments/M-611_retry1_fixtures/{stem}.gcg",
        ])
    freeze = {
        "experiment_id": "M-611", "attempt": "retry1",
        "status": "SCORING_INPUTS_FROZEN_AFTER_LABEL_BLIND_PHASE_A",
        "prediction_groups": len(manifest), "prediction_calls": len(data["predictions"]),
        "target_scoring_not_started": True,
        "sha256": {relative: digest(REPO / relative) for relative in sorted(set(files))},
    }
    OUTPUT.write_text(json.dumps(freeze, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": freeze["status"], "groups": len(manifest),
                      "frozen_files": len(freeze["sha256"]), "freeze_sha256": digest(OUTPUT)}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
