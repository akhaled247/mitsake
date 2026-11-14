"""Freeze M606 helper and fixed-position inputs before any probe calls."""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
sys.path.insert(0, str(ROOT / "scripts"))
import m531_macondo_bot_inventory_audit as m531  # noqa: E402

OUTPUT = EXP / "M-606_implementation_freeze.json"
MACONDO_DIR = REPO / ".tools" / "macondo-v0.13.9"
ORT = REPO / ".tools" / "onnxruntime-v1.29.1" / "onnxruntime-win-x64-1.29.1" / "lib" / "onnxruntime.dll"
RELATIVE_INPUTS = (
    "ai-vault-scrabble/AI_Vault/experiments/M-606_bounded_inference_helper_preregistration.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-531_implementation_freeze.json",
    "ai-vault-scrabble/AI_Vault/experiments/M-530_panel.jsonl",
    "mitsake/cmd/macondo-cgp-bot-v0.13.9-bounded/main.go",
    "mitsake/cmd/macondo-cgp-bot-v0.13.9-bounded/go.mod",
    "mitsake/cmd/macondo-cgp-bot-v0.13.9-bounded/go.sum",
    "mitsake/scripts/m531_macondo_bot_inventory_audit.py",
    "mitsake/scripts/m606_bounded_macondo_inference_probe.py",
    "mitsake/scripts/m606_freeze_helper_inputs.py",
    ".tools/macondo-cgp-bot-v0.13.9-cgo-1p2.exe",
    ".tools/macondo-cgp-bot-v0.13.9-bounded.exe",
    ".tools/macondo-v0.13.9/macondo.exe",
    ".tools/onnxruntime-v1.29.1/onnxruntime-win-x64-1.29.1/lib/onnxruntime.dll",
)


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    if OUTPUT.exists():
        raise FileExistsError(f"refusing to overwrite {OUTPUT}")
    position = m531.select_position()
    if position["cgp_sha256"] != "cbde549f48c708872d1c7e579e6b1ff5357b8d45727e328c437adfc710dbb60e":
        raise RuntimeError("M531 deterministic CGP reconstruction did not match its frozen hash")
    missing = [relative for relative in RELATIVE_INPUTS if not (REPO / relative).is_file()]
    if missing:
        raise FileNotFoundError(f"missing frozen inputs: {missing}")
    build_metadata = subprocess.run(
        ["go", "version", "-m", str(REPO / ".tools" / "macondo-cgp-bot-v0.13.9-bounded.exe")],
        check=True, capture_output=True, text=True,
    ).stdout
    manifest = {
        "experiment_id": "M-606", "status": "FROZEN_PRE_PROBE",
        "classification": "fixed_position_helper_feasibility_only",
        "sha256": {relative: digest(REPO / relative) for relative in RELATIVE_INPUTS},
        "position": {key: value for key, value in position.items() if key != "cgp"},
        "settings": {
            "bot_codes": ["SIMMING_BOT", "SIMMING_INFER_BOT"], "unset_control_repeats": 3,
            "inference_budgets": [50, 100, 200], "repeats_per_budget": 3,
            "inference_sim_iters": 200, "max_enumerated_leaves": 1, "tau": 0.05,
            "decision_context_seconds": 6, "outer_process_timeout_seconds": 12,
            "total_wall_cap_seconds": 240, "sim_threads": 1,
            "helper_seed": "2fa13e9be3008246a0f0a50758986be0721844adc317cb0313e69f549ae0f6be",
        },
        "build": {"go_version": subprocess.run(["go", "version"], check=True, capture_output=True, text=True).stdout.strip(),
                  "metadata": build_metadata},
        "macondo_data_dir": str(MACONDO_DIR), "onnxruntime": str(ORT),
    }
    OUTPUT.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"FROZEN {OUTPUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
