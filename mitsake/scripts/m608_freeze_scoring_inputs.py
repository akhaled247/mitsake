"""Freeze M608 label/scorer inputs after the Phase A predictions are hashed."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
FIX = EXP / "M-608_retry1_fixtures_clean"
OUTPUT = EXP / "M-608_retry1_scoring_freeze.json"
FILES = (
    "ai-vault-scrabble/AI_Vault/experiments/M-608_fresh_budget2_rack_prediction_confirmation_preregistration.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-608_rack_fixture_debug_amendment.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-608_retry1_prediction_freeze.json",
    "ai-vault-scrabble/AI_Vault/experiments/M-608_retry1_prediction_rows.json",
    "ai-vault-scrabble/AI_Vault/experiments/M-608_retry1_collection_freeze.json",
    "ai-vault-scrabble/AI_Vault/experiments/M-608_retry1_integrity_audit.json",
    "ai-vault-scrabble/AI_Vault/experiments/bench-external/M-608_retry1_macondo_simming_20270433_20games.json",
    "ai-vault-scrabble/AI_Vault/experiments/bench-external/M-608_retry1_macondo_simming_20270433_20games_turns.jsonl",
    "ai-vault-scrabble/AI_Vault/experiments/M-608_retry1_fixtures_clean/fixture_manifest.json",
    "ai-vault-scrabble/AI_Vault/experiments/M-608_retry1_fixtures_clean/true_leaves.json",
    "mitsake/scripts/m608_predict_budget2.py",
    "mitsake/scripts/m608_score_budget2.py",
    "mitsake/scripts/m608_freeze_scoring_inputs.py",
    ".tools/macondo-cgp-bot-v0.13.9-context-bound.exe",
    ".tools/macondo-v0.13.9-context-bound/ai/bot/elite.go",
    ".tools/macondo-v0.13.9-context-bound/rangefinder/inference.go",
    ".tools/macondo-v0.13.9-context-bound/ai/bot/bot_player.go",
    ".tools/macondo-v0.13.9/macondo.exe",
    ".tools/onnxruntime-v1.29.1/onnxruntime-win-x64-1.29.1/lib/onnxruntime.dll",
)
for row in json.loads((FIX / "fixture_manifest.json").read_text(encoding="utf-8")):
    stem = f"seed{row['seed']}_game{row['game_index']}"
    FILES += (f"ai-vault-scrabble/AI_Vault/experiments/M-608_retry1_fixtures_clean/{stem}.cgp",
              f"ai-vault-scrabble/AI_Vault/experiments/M-608_retry1_fixtures_clean/{stem}.gcg")


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    if OUTPUT.exists():
        raise FileExistsError(f"refusing to overwrite {OUTPUT}")
    if (EXP / "M-608_retry1_scoring_rows.json").exists() or (EXP / "M-608_retry1_results.json").exists():
        raise FileExistsError("M608 scoring outputs already exist")
    predictions = json.loads((EXP / "M-608_retry1_prediction_rows.json").read_text(encoding="utf-8"))
    if predictions.get("status") != "PREDICTIONS_FROZEN" or len(predictions.get("predictions", [])) != 19:
        raise RuntimeError("M608 prediction phase is not complete for 19 frozen states")
    if predictions.get("true_leave_labels_read") is not False:
        raise RuntimeError("Phase A indicates true rack labels were read")
    missing = [relative for relative in FILES if not (REPO / relative).is_file()]
    if missing:
        raise FileNotFoundError(missing)
    manifest = {
        "experiment_id": "M-608", "attempt": "retry1", "status": "FROZEN_PRE_SCORING",
        "classification": "phase_a_predictions_fixed_before_true_leave_scoring",
        "sha256": {relative: sha256(REPO / relative) for relative in FILES},
        "prediction_rows_sha256": sha256(EXP / "M-608_retry1_prediction_rows.json"),
        "helper_sha256": sha256(REPO / ".tools" / "macondo-cgp-bot-v0.13.9-context-bound.exe"),
        "eligible_groups": 19, "bootstrap_replicates": 20_000, "bootstrap_seed": 608,
        "output_path_not_yet_created": True,
    }
    OUTPUT.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"FROZEN {OUTPUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
