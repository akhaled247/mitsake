"""Freeze immutable M605 replay, prediction, and runtime inputs after collection."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
PANEL = EXP / "bench-external/M-605_macondo_simming_20270373_40games.json"
TURNS = EXP / "bench-external/M-605_macondo_simming_20270373_40games_turns.jsonl"
OUTPUT = EXP / "M-605_analysis_source_freeze.json"

PATHS = [
    "ai-vault-scrabble/AI_Vault/experiments/M-605_resample_move_action_support_preregistration.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-605_cohort_amendment.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-605_analysis_code_amendment.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-605_divergent_research_and_external_transfer.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-605_seed_reservation.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-605_invalid_collection_audit.json",
    "ai-vault-scrabble/AI_Vault/experiments/M-605_corrected_collection_freeze.json",
    "ai-vault-scrabble/AI_Vault/experiments/bench-external/M-605_macondo_simming_20270373_40games.json",
    "ai-vault-scrabble/AI_Vault/experiments/bench-external/M-605_macondo_simming_20270373_40games_turns.jsonl",
    "mitsake/scripts/m605_resample_move_action_support.py",
    "mitsake/scripts/m605_freeze_analysis_inputs.py",
    "mitsake/scripts/m569_posterior_blend_vs_uniform.py",
    "mitsake/scripts/ex043_macondo_panel.py",
    "mitsake/scrabble_engine/opponent_belief.py",
    "mitsake/scrabble_engine/game.py",
    "mitsake/scrabble_engine/moves.py",
    "mitsake/scrabble_engine/rules.py",
    "mitsake/scrabble_engine/board.py",
    "mitsake/scrabble_engine/tiles.py",
    "mitsake/scrabble_engine/evaluate.py",
    "mitsake/scrabble_engine/lexicon.py",
    "mitsake/scrabble_engine/native_bridge.py",
    "mitsake/lexicons/nwl23.txt",
    ".tools/macondo-v0.13.9/macondo.exe",
    ".tools/macondo-v0.13.9/data/lexica/gaddag/NWL23.kwg",
    ".tools/macondo-v0.13.9/data/lexica/gaddag/NWL23.klv2",
    ".tools/macondo-v0.13.9/data/strategy/default/models/macondo-tf/1/model.onnx",
    ".tools/macondo-cgp-bot-v0.13.9-cgo-1p2.exe",
    ".tools/onnxruntime-v1.29.1/onnxruntime-win-x64-1.29.1/lib/onnxruntime.dll",
    "mitsake/.venv/Lib/site-packages/scrabble_native/scrabble_native.cp313-win_amd64.pyd",
]


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    if OUTPUT.exists():
        raise FileExistsError(f"refusing to replace frozen manifest: {OUTPUT}")
    if not PANEL.is_file() or not TURNS.is_file():
        raise FileNotFoundError("M605 corrected panel outputs are not complete/present")
    files = []
    for relative in PATHS:
        path = ROOT / relative
        raw = path.read_bytes()
        files.append({"path": relative, "sha256": hashlib.sha256(raw).hexdigest(), "bytes": len(raw)})
    payload = {
        "experiment_id": "M-605",
        "status": "ANALYSIS_INPUTS_FROZEN_BEFORE_PREDICTION",
        "cohort": "fresh seeds 20270373-20270412; first attempted block retired separately",
        "panel_sha256": sha256(PANEL),
        "turn_stream_sha256": sha256(TURNS),
        "files": files,
    }
    OUTPUT.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"manifest": str(OUTPUT), "files": len(files), "turn_sha256": payload["turn_stream_sha256"]}))


if __name__ == "__main__":
    main()
