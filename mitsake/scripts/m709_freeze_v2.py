"""Versioned M709 post-collection analysis freeze after import-path amendment."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))

from m709_freeze import document as base_document
from scrabble_engine.repo_layout import AI_VAULT_ROOT

EXPERIMENTS = AI_VAULT_ROOT / "experiments"
FREEZE_V1 = EXPERIMENTS / "M-709_implementation_freeze.json"
FREEZE_V2 = EXPERIMENTS / "M-709_analysis_freeze_v2.json"
AMENDMENT = EXPERIMENTS / "M-709_preregistration_amendment_cohort_freeze_import.md"
SELF = ROOT / "mitsake" / "scripts" / "m709_freeze_v2.py"


def document():
    result = base_document()
    for path in (AMENDMENT, SELF):
        result["source_files"].append({
            "path": str(path.relative_to(ROOT)).replace("\\", "/"),
            "bytes": path.stat().st_size,
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        })
    result["status"] = "FROZEN_PRE_EVALUATION_V2"
    result["collection_freeze_v1_sha256"] = json.loads(
        FREEZE_V1.read_text(encoding="utf-8")
    )["freeze_sha256"]
    result["post_amendment"] = "cohort selector import path fixed before root selection/value access"
    return result


def main():
    expected = document()
    if FREEZE_V2.exists():
        raise FileExistsError(f"refusing to overwrite M709 analysis freeze v2: {FREEZE_V2}")
    encoded = json.dumps(expected, sort_keys=True, separators=(",", ":")).encode()
    expected["freeze_sha256"] = hashlib.sha256(encoded).hexdigest()
    FREEZE_V2.write_text(json.dumps(expected, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print(expected["freeze_sha256"])


if __name__ == "__main__":
    main()
