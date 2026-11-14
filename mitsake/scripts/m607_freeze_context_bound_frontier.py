"""Freeze M607 preregistration, source, helper, and development fixtures."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
FIX = EXP / "M-539_fixtures"
OUTPUT = EXP / "M-607_implementation_freeze.json"
FILES = [
    "ai-vault-scrabble/AI_Vault/experiments/M-607_context_bound_low_budget_information_preregistration.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-540_implementation_freeze.json",
    "ai-vault-scrabble/AI_Vault/experiments/M-540_context_bound_inference_diagnostic_preregistration.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-539_implementation_freeze.json",
    "ai-vault-scrabble/AI_Vault/experiments/M-539_fixtures/fixture_manifest.json",
    "ai-vault-scrabble/AI_Vault/experiments/M-539_fixtures/true_leaves.json",
    "mitsake/scripts/m540_context_bound_inference_diagnostic.py",
    "mitsake/scripts/m607_context_bound_information_frontier.py",
    "mitsake/scripts/m607_freeze_context_bound_frontier.py",
    ".tools/macondo-cgp-bot-v0.13.9-context-bound.exe",
    ".tools/macondo-v0.13.9-context-bound/ai/bot/elite.go",
    ".tools/macondo-v0.13.9-context-bound/rangefinder/inference.go",
    ".tools/macondo-v0.13.9-context-bound/ai/bot/bot_player.go",
    ".tools/macondo-cgp-bot-v0.13.9-budget-score.exe",
    ".tools/macondo-v0.13.9-rangefinder-telemetry/ai/bot/elite.go",
    ".tools/macondo-v0.13.9-rangefinder-telemetry/rangefinder/inference.go",
    ".tools/macondo-v0.13.9/macondo.exe",
    ".tools/onnxruntime-v1.29.1/onnxruntime-win-x64-1.29.1/lib/onnxruntime.dll",
]
for seed, game in ((20269678, 0), (20269679, 1), (20269680, 2), (20269681, 3), (20269682, 4)):
    stem = f"seed{seed}_game{game}"
    FILES.extend([
        f"ai-vault-scrabble/AI_Vault/experiments/M-539_fixtures/{stem}.cgp",
        f"ai-vault-scrabble/AI_Vault/experiments/M-539_fixtures/{stem}.gcg",
    ])


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    if OUTPUT.exists():
        raise FileExistsError(f"refusing to overwrite {OUTPUT}")
    missing = [relative for relative in FILES if not (REPO / relative).is_file()]
    if missing:
        raise FileNotFoundError(missing)
    manifest = {
        "experiment_id": "M-607", "status": "FROZEN_PRE_EXECUTION",
        "classification": "opened_development_fixture_mechanism_and_cost_study",
        "sha256": {relative: sha256(REPO / relative) for relative in FILES},
        "helper_sha256": sha256(REPO / ".tools" / "macondo-cgp-bot-v0.13.9-context-bound.exe"),
        "settings": {"budgets": [2, 3, 4], "one_call_per_budget_fixture": True,
                     "decision_context_seconds": 3, "per_call_timeout_seconds": 8,
                     "total_cap_seconds": 120, "threads": 1,
                     "helper_seed": "2fa13e9be3008246a0f0a50758986be0721844adc317cb0313e69f549ae0f6be"},
        "fixture_count": 5,
    }
    OUTPUT.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"FROZEN {OUTPUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
