"""Freeze M608 retry1 data/source before running any inference predictions."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
FIX = EXP / "M-608_retry1_fixtures_clean"
OUTPUT = EXP / "M-608_retry1_prediction_freeze.json"
FILES = [
    "ai-vault-scrabble/AI_Vault/experiments/M-608_fresh_budget2_rack_prediction_confirmation_preregistration.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-608_collection_correction_amendment.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-608_rack_fixture_debug_amendment.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-608_retry1_collection_freeze.json",
    "ai-vault-scrabble/AI_Vault/experiments/M-608_retry1_integrity_audit.json",
    "ai-vault-scrabble/AI_Vault/experiments/bench-external/M-608_retry1_macondo_simming_20270433_20games.json",
    "ai-vault-scrabble/AI_Vault/experiments/bench-external/M-608_retry1_macondo_simming_20270433_20games_turns.jsonl",
    "mitsake/scripts/m608_build_history_fixtures.py",
    "mitsake/scripts/m608_audit_collection.py",
    "mitsake/scripts/m608_predict_budget2.py",
    "mitsake/scripts/m608_freeze_prediction_inputs.py",
    "mitsake/scripts/m539_corrected_gcg_fixtures.py",
    "mitsake/scripts/m531_macondo_bot_inventory_audit.py",
    "mitsake/scrabble_engine/macondo_cgp.py",
    "mitsake/scrabble_engine/game.py",
    "mitsake/scrabble_engine/tiles.py",
    "mitsake/scrabble_engine/lexicon.py",
    ".tools/macondo-cgp-bot-v0.13.9-context-bound.exe",
    ".tools/macondo-v0.13.9-context-bound/ai/bot/elite.go",
    ".tools/macondo-v0.13.9-context-bound/rangefinder/inference.go",
    ".tools/macondo-v0.13.9-context-bound/ai/bot/bot_player.go",
    ".tools/macondo-v0.13.9/macondo.exe",
    ".tools/macondo-v0.13.9/data/lexica/NWL23.wmp",
    ".tools/macondo-v0.13.9/data/lexica/gaddag/NWL23.kwg",
    ".tools/macondo-v0.13.9/data/lexica/gaddag/NWL23.klv2",
    ".tools/macondo-v0.13.9/data/letterdistributions/english",
    ".tools/onnxruntime-v1.29.1/onnxruntime-win-x64-1.29.1/lib/onnxruntime.dll",
]
FILES.extend(f"ai-vault-scrabble/AI_Vault/experiments/M-608_retry1_fixtures_clean/{name}"
             for name in ("fixture_manifest.json", "true_leaves.json"))
for row in json.loads((FIX / "fixture_manifest.json").read_text(encoding="utf-8")):
    stem = f"seed{row['seed']}_game{row['game_index']}"
    FILES.extend([f"ai-vault-scrabble/AI_Vault/experiments/M-608_retry1_fixtures_clean/{stem}.cgp",
                  f"ai-vault-scrabble/AI_Vault/experiments/M-608_retry1_fixtures_clean/{stem}.gcg"])


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    if OUTPUT.exists():
        raise FileExistsError(f"refusing to overwrite {OUTPUT}")
    manifest = json.loads((FIX / "fixture_manifest.json").read_text(encoding="utf-8"))
    if len(manifest) != 19 or any(row["seed"] == 20270439 for row in manifest):
        raise RuntimeError("corrected fixture count or label-exclusion rule failed")
    missing = [relative for relative in FILES if not (REPO / relative).is_file()]
    if missing:
        raise FileNotFoundError(missing)
    helper = REPO / ".tools" / "macondo-cgp-bot-v0.13.9-context-bound.exe"
    freeze = {
        "experiment_id": "M-608", "attempt": "retry1", "status": "FROZEN_PRE_PREDICTION",
        "classification": "two_phase_heldout_rack_prediction",
        "sha256": {relative: sha256(REPO / relative) for relative in FILES},
        "helper_sha256": sha256(helper), "eligible_groups": 19,
        "excluded_label_exposure_seed": 20270439,
        "settings": {"bot_code": "SIMMING_INFER_BOT", "budget": 2, "sim_iters": 200,
                     "tau": 0.05, "max_enumerated_leaves": "Macondo v0.13.9 default (750)",
                     "decision_context_seconds": 3, "per_process_timeout_seconds": 8,
                     "total_prediction_cap_seconds": 600, "threads": 1,
                     "helper_seed": "2fa13e9be3008246a0f0a50758986be0721844adc317cb0313e69f549ae0f6be"},
        "phase_a": "History-parity preflight and predictions with no true-leave variable supplied.",
        "phase_b": "Separate frozen scoring calls with true leave supplied only to the diagnostic scorer.",
    }
    OUTPUT.write_text(json.dumps(freeze, indent=2) + "\n", encoding="utf-8")
    print(f"FROZEN {OUTPUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
