"""Freeze the corrected M640 scorer and collected data before the first analysis."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
TARGET = EXP / "M-640_analysis_freeze.json"
FILES = (
    "ai-vault-scrabble/AI_Vault/experiments/M-640_leave_value_choice_preregistration.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-640_precollection_implementation_correction.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-640_analysis_correction.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-640_development_freeze_v2.json",
    "ai-vault-scrabble/AI_Vault/experiments/M-640_development_collection_manifest.json",
    "ai-vault-scrabble/AI_Vault/experiments/bench-external/M-640_development_20270983_60games.json",
    "ai-vault-scrabble/AI_Vault/experiments/bench-external/M-640_development_20270983_60games_turns.jsonl",
    "ai-vault-scrabble/AI_Vault/experiments/bench-external/M-640_development_20270983_60games.log",
    "mitsake/scripts/m640_score.py", "mitsake/scripts/m640_score_v2.py",
    "mitsake/scripts/m640_freeze_analysis.py",
    "mitsake/scripts/m632_score_phase_policy.py",
)


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    if TARGET.exists():
        raise SystemExit("refusing to overwrite M640 analysis freeze")
    manifest = json.loads((EXP / "M-640_development_collection_manifest.json").read_text(encoding="utf-8"))
    if manifest.get("status") != "COMPLETE":
        raise SystemExit("M640 development collection is not complete")
    entries = []
    for name in FILES:
        path = ROOT / name
        if not path.is_file():
            raise SystemExit(f"missing analysis input: {name}")
        entries.append({"path": name, "sha256": digest(path), "bytes": path.stat().st_size})
    freeze = {"experiment_id": "M-640", "stage": "development_analysis", "status": "FROZEN_PRE_SCORE",
              "collection_freeze_sha256": digest(EXP / "M-640_development_freeze_v2.json"),
              "collection_manifest_sha256": digest(EXP / "M-640_development_collection_manifest.json"),
              "frozen_files": entries}
    TARGET.write_text(json.dumps(freeze, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": freeze["status"], "sha256": digest(TARGET),
                      "frozen_inputs": len(entries)}, indent=2))


if __name__ == "__main__":
    main()
