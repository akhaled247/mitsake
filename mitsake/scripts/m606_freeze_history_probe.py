"""Freeze the corrected M606 history-aware helper inputs before execution."""

from __future__ import annotations

import hashlib
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
FIXTURES = EXP / "M-539_fixtures"
OUTPUT = EXP / "M-606_history_implementation_freeze.json"
MACONDO = REPO / ".tools" / "macondo-v0.13.9"
ORT = REPO / ".tools" / "onnxruntime-v1.29.1" / "onnxruntime-win-x64-1.29.1" / "lib" / "onnxruntime.dll"
HELPER = REPO / ".tools" / "macondo-cgp-bot-v0.13.9-bounded-history.exe"
FILES = (
    "ai-vault-scrabble/AI_Vault/experiments/M-606_bounded_inference_helper_preregistration.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-606_fixture_correction_amendment.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-539_implementation_freeze.json",
    "ai-vault-scrabble/AI_Vault/experiments/M-539_fixtures/fixture_manifest.json",
    "ai-vault-scrabble/AI_Vault/experiments/M-539_fixtures/seed20269678_game0.cgp",
    "ai-vault-scrabble/AI_Vault/experiments/M-539_fixtures/seed20269678_game0.gcg",
    "ai-vault-scrabble/AI_Vault/experiments/M-539_fixtures/true_leaves.json",
    "mitsake/cmd/macondo-cgp-bot-v0.13.9-budget-score/main.go",
    "mitsake/cmd/macondo-cgp-bot-v0.13.9-budget-score/go.mod",
    "mitsake/cmd/macondo-cgp-bot-v0.13.9-budget-score/go.sum",
    "mitsake/cmd/macondo-cgp-bot-v0.13.9-bounded-history/main.go",
    "mitsake/cmd/macondo-cgp-bot-v0.13.9-bounded-history/go.mod",
    "mitsake/cmd/macondo-cgp-bot-v0.13.9-bounded-history/go.sum",
    "mitsake/scripts/m606_bounded_macondo_inference_probe.py",
    "mitsake/scripts/m606_freeze_helper_inputs.py",
    "mitsake/scripts/m606_bounded_history_inference_probe.py",
    "mitsake/scripts/m606_freeze_history_probe.py",
    ".tools/macondo-v0.13.9-rangefinder-telemetry/ai/bot/elite.go",
    ".tools/macondo-v0.13.9-rangefinder-telemetry/ai/bot/bot_player.go",
    ".tools/macondo-cgp-bot-v0.13.9-budget-score.exe",
    ".tools/macondo-v0.13.9/macondo.exe",
    ".tools/onnxruntime-v1.29.1/onnxruntime-win-x64-1.29.1/lib/onnxruntime.dll",
)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    if OUTPUT.exists():
        raise FileExistsError(f"refusing to overwrite {OUTPUT}")
    manifest = json.loads((FIXTURES / "fixture_manifest.json").read_text(encoding="utf-8"))
    fixture = manifest[0]
    stem = f"seed{fixture['seed']}_game{fixture['game_index']}"
    cgp_path, gcg_path = FIXTURES / f"{stem}.cgp", FIXTURES / f"{stem}.gcg"
    if hashlib.sha256(cgp_path.read_text(encoding="utf-8").strip().encode()).hexdigest() != fixture["cgp_sha256"]:
        raise RuntimeError("corrective CGP hash does not match M539 fixture manifest")
    if hashlib.sha256(gcg_path.read_text(encoding="utf-8").encode()).hexdigest() != fixture["gcg_sha256"]:
        raise RuntimeError("corrective GCG hash does not match M539 fixture manifest")
    missing = [relative for relative in FILES if not (REPO / relative).is_file()]
    if missing:
        raise FileNotFoundError(missing)
    build = subprocess.run(["go", "version", "-m", str(HELPER)], check=True, capture_output=True, text=True).stdout
    freeze = {
        "experiment_id": "M-606", "status": "CORRECTED_FIXTURE_FROZEN_PRE_PROBE",
        "classification": "history_aware_reused_development_position_feasibility_only",
        "sha256": {relative: sha256(REPO / relative) for relative in FILES},
        "helper_sha256": sha256(HELPER),
        "fixture": {key: value for key, value in fixture.items() if key != "true_leave"},
        "settings": {"budgets": [1, 5, 10], "repeats": 3, "sim_iters": 200,
                     "max_enumerated_leaves": 1, "tau": 0.05, "decision_context_seconds": 3,
                     "outer_timeout_seconds": 12, "total_wall_cap_seconds": 150, "sim_threads": 1,
                     "helper_seed": "2fa13e9be3008246a0f0a50758986be0721844adc317cb0313e69f549ae0f6be"},
        "build": {"go_version": subprocess.run(["go", "version"], check=True, capture_output=True, text=True).stdout.strip(),
                  "metadata": build},
        "macondo_data_dir": str(MACONDO), "onnxruntime": str(ORT),
    }
    OUTPUT.write_text(json.dumps(freeze, indent=2) + "\n", encoding="utf-8")
    print(f"FROZEN {OUTPUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
