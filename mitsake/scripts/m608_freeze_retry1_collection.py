"""Freeze the M608 retry1 collection with the complete pinned runtime env."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
BENCH = EXP / "bench-external"
OUTPUT = EXP / "M-608_retry1_collection_freeze.json"
FILES = (
    "ai-vault-scrabble/AI_Vault/experiments/M-608_fresh_budget2_rack_prediction_confirmation_preregistration.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-608_collection_correction_amendment.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-608_collection_freeze.json",
    "ai-vault-scrabble/AI_Vault/experiments/M-605_corrected_collection_freeze.json",
    "docs/plan/benchmark-seeds.md",
    "mitsake/scripts/ex043_macondo_panel.py",
    "mitsake/scrabble_engine/macondo_match.py",
    "mitsake/scrabble_engine/macondo_client.py",
    "mitsake/scrabble_engine/game.py",
    "mitsake/scrabble_engine/macondo_opponents.py",
    ".tools/macondo-cgp-bot-v0.13.9-cgo-1p2.exe",
    ".tools/macondo-v0.13.9/macondo.exe",
    ".tools/macondo-v0.13.9/data/lexica/NWL23.wmp",
    ".tools/macondo-v0.13.9/data/lexica/gaddag/NWL23.kwg",
    ".tools/macondo-v0.13.9/data/lexica/gaddag/NWL23.klv2",
    ".tools/macondo-v0.13.9/data/letterdistributions/english",
    ".tools/onnxruntime-v1.29.1/onnxruntime-win-x64-1.29.1/lib/onnxruntime.dll",
)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    if OUTPUT.exists():
        raise FileExistsError(f"refusing to overwrite {OUTPUT}")
    panel = BENCH / "M-608_retry1_macondo_simming_20270433_20games.json"
    turns = BENCH / "M-608_retry1_macondo_simming_20270433_20games_turns.jsonl"
    if panel.exists() or turns.exists():
        raise FileExistsError("M608 retry1 outputs already exist")
    missing = [relative for relative in FILES if not (REPO / relative).is_file()]
    if missing:
        raise FileNotFoundError(missing)
    helper = REPO / ".tools" / "macondo-cgp-bot-v0.13.9-cgo-1p2.exe"
    onnx = REPO / ".tools" / "onnxruntime-v1.29.1" / "onnxruntime-win-x64-1.29.1" / "lib" / "onnxruntime.dll"
    env = {
        "SCRABBLE_ENGINE": "rust", "EX043_OPPONENT_VERSION": "v0.13.9+NWL23.kwg+cgp-bot",
        "MACONDO_DEFAULT_LEXICON": "NWL23", "MACONDO_CGP_BOT_EXE": str(helper),
        "MACONDO_CGP_BOT_TIMEOUT_SIM": "12", "MACONDO_BOT_SIM_THREADS": "1",
        "MACONDO_BOT_MASTER_SEED": "db4631ec4107cabeb55b5869592f9445dc65858ef3184f1b77919cd86a8eebfe",
        "MACONDO_ONNXRUNTIME_LIB": str(onnx),
    }
    freeze = {
        "experiment_id": "M-608", "attempt": "retry1", "status": "FROZEN_PRE_COLLECTION",
        "classification": "corrective_fresh_predictive_validation_cohort",
        "seeds": list(range(20270433, 20270453)), "seed_count": 20,
        "sha256": {relative: sha256(REPO / relative) for relative in FILES},
        "environment": env,
        "collection_command": [
            "python", "scripts/ex043_macondo_panel.py", "--base-seed", "20270433", "--games", "20",
            "--experiment-id", "M-608-retry1", "--macondo-dir", str(REPO / ".tools/macondo-v0.13.9"),
            "--macondo-opponent", "macondo-simming", "--search-candidates", "12", "--search-trials", "8",
            "--search-rollout-depth", "2", "--search-rollout-depth-ms-cap", "1200",
            "--search-candidate-pool", "equity_score_union", "--turn-jsonl-out", str(turns),
            "--include-search-rack-in-turns", "--json-out", str(panel),
        ],
        "collection_cap_seconds": 1800,
        "panel_output": str(panel.relative_to(REPO)), "turn_output": str(turns.relative_to(REPO)),
    }
    OUTPUT.write_text(json.dumps(freeze, indent=2) + "\n", encoding="utf-8")
    print(f"FROZEN {OUTPUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
