"""Versioned M711 analysis freeze after split-range correction."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))
from m711_freeze_v2 import document as base_document
from scrabble_engine.repo_layout import AI_VAULT_ROOT

EXP = AI_VAULT_ROOT / "experiments"
FREEZE_V1 = EXP / "M-711_implementation_freeze.json"
FREEZE_V2 = EXP / "M-711_implementation_freeze_v2.json"
FREEZE_V3 = EXP / "M-711_implementation_freeze_v3.json"
AMENDMENT = EXP / "M-711_preregistration_amendment_cohort_split_ranges.md"
SELF = ROOT / "mitsake" / "scripts" / "m711_freeze_v3.py"


def document():
    result = base_document()
    result["source_sha256"][str(AMENDMENT.relative_to(ROOT)).replace("\\", "/")] = (
        hashlib.sha256(AMENDMENT.read_bytes()).hexdigest()
    )
    result["source_sha256"][str(SELF.relative_to(ROOT)).replace("\\", "/")] = (
        hashlib.sha256(SELF.read_bytes()).hexdigest()
    )
    result["status"] = "FROZEN_PRE_SELECTION_V3"
    result["source_freeze_v1_sha256"] = json.loads(
        FREEZE_V1.read_text(encoding="utf-8")
    )["freeze_sha256"]
    result["source_freeze_v2_sha256"] = json.loads(
        FREEZE_V2.read_text(encoding="utf-8")
    )["freeze_sha256"]
    result["post_amendment"] = "cohort selector uses corrected preregistered fresh seed split"
    return result


def main():
    if FREEZE_V3.exists():
        raise FileExistsError(f"refusing to overwrite M711 source freeze v3: {FREEZE_V3}")
    expected = document()
    expected["freeze_sha256"] = hashlib.sha256(
        json.dumps(expected, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    FREEZE_V3.write_text(json.dumps(expected, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print(expected["freeze_sha256"])


if __name__ == "__main__":
    main()
