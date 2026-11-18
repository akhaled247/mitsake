"""Freeze M611 retry1 label-blind prediction inputs before Phase A."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
FIX = EXP / "M-611_retry1_fixtures"
OUTPUT = EXP / "M-611_retry1_prediction_freeze.json"
BENCH = EXP / "bench-external"


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    if OUTPUT.exists():
        raise FileExistsError(f"refusing to overwrite {OUTPUT}")
    manifest = json.loads((FIX / "fixture_manifest.json").read_text(encoding="utf-8"))
    if len(manifest) < 15:
        raise RuntimeError(f"registered 15-state minimum not met: {len(manifest)}")
    files = [
        "ai-vault-scrabble/AI_Vault/experiments/M-611_budget2_inference_predictive_confirmation_preregistration.md",
        "ai-vault-scrabble/AI_Vault/experiments/M-611_collection_correction_amendment.md",
        "ai-vault-scrabble/AI_Vault/experiments/M-611_retry1_collection_freeze.json",
        "ai-vault-scrabble/AI_Vault/experiments/M-611_retry1_integrity_audit.json",
        "ai-vault-scrabble/AI_Vault/experiments/bench-external/M-611_retry1_macondo_simming_20270473_20games.json",
        "ai-vault-scrabble/AI_Vault/experiments/bench-external/M-611_retry1_macondo_simming_20270473_20games_turns.jsonl",
        "mitsake/scripts/m611_audit_collection.py", "mitsake/scripts/m611_build_history_fixtures.py",
        "mitsake/scripts/m611_predict_budget2.py", "mitsake/scripts/m611_freeze_prediction_inputs.py",
        "mitsake/scripts/m531_macondo_bot_inventory_audit.py",
        "mitsake/scripts/m539_corrected_gcg_fixtures.py", "mitsake/scrabble_engine/game.py",
        "mitsake/scrabble_engine/macondo_match.py", "mitsake/scrabble_engine/macondo_client.py",
        "mitsake/scrabble_engine/macondo_opponents.py", "mitsake/scrabble_engine/tiles.py",
        ".tools/macondo-cgp-bot-v0.13.9-context-bound.exe", ".tools/macondo-v0.13.9/macondo.exe",
        ".tools/macondo-v0.13.9/data/lexica/NWL23.wmp",
        ".tools/macondo-v0.13.9/data/lexica/gaddag/NWL23.kwg",
        ".tools/onnxruntime-v1.29.1/onnxruntime-win-x64-1.29.1/lib/onnxruntime.dll",
        "mitsake/cmd/macondo-cgp-bot-v0.13.9-context-bound/main.go",
        "mitsake/cmd/macondo-cgp-bot-v0.13.9-context-bound/go.mod",
    ]
    bench = BENCH / "M-611_retry1_macondo_simming_20270473_20games_turns.jsonl"
    if not bench.is_file():
        raise FileNotFoundError(bench)
    for row in manifest:
        stem = f"seed{row['seed']}_game{row['game_index']}"
        files.extend([
            f"ai-vault-scrabble/AI_Vault/experiments/M-611_retry1_fixtures/{stem}.cgp",
            f"ai-vault-scrabble/AI_Vault/experiments/M-611_retry1_fixtures/{stem}.gcg",
        ])
    files.extend([
        "ai-vault-scrabble/AI_Vault/experiments/M-611_retry1_fixtures/fixture_manifest.json",
        "ai-vault-scrabble/AI_Vault/experiments/M-611_retry1_fixtures/true_leaves.json",
    ])
    hashes = {relative: digest(REPO / relative) for relative in sorted(set(files))}
    freeze = {
        "experiment_id": "M-611", "attempt": "retry1",
        "status": "PREDICTION_INPUTS_FROZEN_BEFORE_PHASE_A",
        "eligible_groups": len(manifest), "prediction_repeats_per_group": 3,
        "fixture_seeds": [row["seed"] for row in manifest],
        "helper_sha256": digest(REPO / ".tools/macondo-cgp-bot-v0.13.9-context-bound.exe"),
        "settings": {"inference_budget": 2, "mini_sim_iterations": 200, "tau": 0.05,
                     "enumeration_cap": 750, "decision_timeout_seconds": 3,
                     "process_timeout_seconds": 8, "threads": 1,
                     "helper_seed": "2fa13e9be3008246a0f0a50758986be0721844adc317cb0313e69f549ae0f6be"},
        "sha256": hashes,
    }
    OUTPUT.write_text(json.dumps(freeze, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": freeze["status"], "groups": len(manifest),
                      "frozen_files": len(hashes), "freeze_sha256": digest(OUTPUT)}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
