"""Freeze M605 predictions and scorer before revealing target-action scores."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
OUTPUT = EXP / "M-605_scoring_freeze.json"
PATHS = [
    "ai-vault-scrabble/AI_Vault/experiments/M-605_resample_move_action_support_preregistration.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-605_cohort_amendment.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-605_analysis_code_amendment.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-605_divergent_research_and_external_transfer.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-605_seed_reservation.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-605_corrected_collection_freeze.json",
    "ai-vault-scrabble/AI_Vault/experiments/M-605_analysis_source_freeze.json",
    "ai-vault-scrabble/AI_Vault/experiments/M-605_prediction_rows.jsonl",
    "ai-vault-scrabble/AI_Vault/experiments/M-605_prediction_freeze.json",
    "ai-vault-scrabble/AI_Vault/experiments/bench-external/M-605_macondo_simming_20270373_40games.json",
    "ai-vault-scrabble/AI_Vault/experiments/bench-external/M-605_macondo_simming_20270373_40games_turns.jsonl",
    "mitsake/scripts/m605_resample_move_action_support.py",
    "mitsake/scripts/m605_freeze_analysis_inputs.py",
    "mitsake/scripts/m605_freeze_scoring_inputs.py",
    "mitsake/scripts/m569_posterior_blend_vs_uniform.py",
    "mitsake/scrabble_engine/opponent_belief.py",
    "mitsake/scrabble_engine/native_bridge.py",
    "mitsake/scrabble_engine/board.py",
    "mitsake/scrabble_engine/tiles.py",
    "mitsake/scrabble_engine/lexicon.py",
    "mitsake/lexicons/nwl23.txt",
    ".tools/macondo-v0.13.9/macondo.exe",
    ".tools/macondo-v0.13.9/data/lexica/gaddag/NWL23.kwg",
    ".tools/macondo-v0.13.9/data/lexica/gaddag/NWL23.klv2",
    ".tools/macondo-v0.13.9/data/strategy/default/models/macondo-tf/1/model.onnx",
    ".tools/macondo-cgp-bot-v0.13.9-cgo-1p2.exe",
    ".tools/onnxruntime-v1.29.1/onnxruntime-win-x64-1.29.1/lib/onnxruntime.dll",
    "mitsake/.venv/Lib/site-packages/scrabble_native/scrabble_native.cp313-win_amd64.pyd",
]


def main() -> None:
    if OUTPUT.exists():
        raise FileExistsError(f"refusing to replace frozen scorer manifest: {OUTPUT}")
    files = []
    for relative in PATHS:
        path = ROOT / relative
        raw = path.read_bytes()
        files.append({"path": relative, "sha256": hashlib.sha256(raw).hexdigest(), "bytes": len(raw)})
    predictions = json.loads((EXP / "M-605_prediction_freeze.json").read_text(encoding="utf-8"))
    payload = {
        "experiment_id": "M-605",
        "status": "PREDICTIONS_FROZEN_BEFORE_TARGET_ACTION_SCORING",
        "prediction_rows_sha256": predictions["prediction_rows_sha256"],
        "prediction_count": predictions["prediction_rows"],
        "target_action_scores_opened": False,
        "files": files,
    }
    OUTPUT.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"scoring_freeze": str(OUTPUT), "files": len(files), "prediction_count": payload["prediction_count"]}))


if __name__ == "__main__":
    main()
