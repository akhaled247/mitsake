"""Run the frozen M642 scorer with the prelabel corrected manifest metadata."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))
sys.path.insert(0, str(ROOT / "mitsake/scripts"))
import m642_score as frozen_score

EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
CORRECTED_MANIFEST = EXP / "M-642_collection_manifest_prelabel_corrected.json"
CORRECTION_NOTE = EXP / "M-642_prelabel_manifest_metadata_correction.md"


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def main() -> None:
    if not CORRECTION_NOTE.is_file() or not CORRECTED_MANIFEST.is_file():
        raise SystemExit("prelabel correction artifacts missing")
    frozen_score.MANIFEST = CORRECTED_MANIFEST
    frozen_score.main()
    output = frozen_score.OUT
    result = json.loads(output.read_text(encoding="utf-8"))
    result["prelabel_manifest_correction"] = {
        "correction_note": CORRECTION_NOTE.name,
        "correction_note_sha256": sha(CORRECTION_NOTE.read_bytes()),
        "prediction_correction_script": "m642_prelabel_manifest_correction.py",
        "prediction_correction_script_sha256": sha(
            (ROOT / "mitsake/scripts/m642_prelabel_manifest_correction.py").read_bytes()
        ),
        "scoring_correction_script": Path(__file__).name,
        "scoring_correction_script_sha256": sha(Path(__file__).read_bytes()),
        "original_manifest_sha256": sha(
            (EXP / "M-642_collection_manifest.json").read_bytes()
        ),
        "corrected_manifest_sha256": sha(CORRECTED_MANIFEST.read_bytes()),
        "rack_labels_opened_after_prediction_freeze": True,
    }
    output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": result["status"],
                      "primary": result["primary"],
                      "prelabel_manifest_correction": result["prelabel_manifest_correction"]},
                     indent=2))


if __name__ == "__main__":
    main()
