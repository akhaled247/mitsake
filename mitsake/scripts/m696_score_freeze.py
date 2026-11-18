"""Post-collection, outcome-blind freeze for the disclosed M696 schema repair."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
OUTPUT = EXP / "M-696_corrected_scoring_freeze.json"


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def main() -> int:
    if OUTPUT.exists() or (EXP / "M-696_cross_profile_analysis.json").exists():
        raise SystemExit("corrected scoring freeze is write-once and must precede scoring")
    original_path = EXP / "M-696_implementation_freeze.json"
    amendment = EXP / "M-696_blind_panel_schema_correction_amendment.md"
    manifest_path = EXP / "M-696_collection_manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    original = json.loads(original_path.read_text(encoding="utf-8"))
    if manifest.get("status") != "COMPLETE" or manifest.get("elapsed_seconds", 1e99) > 3600:
        raise SystemExit("collection did not complete within its frozen cap")
    if original.get("status") != "FROZEN_PRE_COLLECTION":
        raise SystemExit("original M696 implementation freeze is missing")
    artifacts = []
    for profile in manifest["profiles"]:
        if profile.get("status") != "COMPLETE" or profile.get("games") != 20:
            raise SystemExit("all registered profiles must be complete before scoring freeze")
        for label in ("panel", "turns", "log"):
            item = profile[label]
            path = ROOT / item["path"]
            if digest(path) != item["sha256"] or path.stat().st_size != item["bytes"]:
                raise SystemExit(f"collection artifact differs from manifest: {path}")
            artifacts.append({**item, "kind": label, "profile": profile["opponent"]})
    scorer = ROOT / "mitsake" / "scripts" / "m696_score.py"
    test = ROOT / "mitsake" / "tests" / "test_m696_cross_profile.py"
    freeze_script = Path(__file__)
    record = {
        "experiment_id": "M-696",
        "status": "FROZEN_POST_COLLECTION_PRE_SCORE_PROTOCOL_DEVIATION",
        "purpose": "blind metadata-schema correction only; analysis criteria unchanged",
        "original_implementation_freeze_sha256": digest(original_path),
        "original_aggregate_sha256": original["aggregate_sha256"],
        "amendment_sha256": digest(amendment),
        "scorer_sha256": digest(scorer),
        "test_sha256": digest(test),
        "freeze_script_sha256": digest(freeze_script),
        "m632_scorer_sha256": digest(ROOT / "mitsake" / "scripts" / "m632_score_phase_policy.py"),
        "m632_confirmation_analysis_sha256": digest(EXP / "M-632_confirmation_analysis.json"),
        "collection_manifest_sha256": digest(manifest_path),
        "collection_artifacts": artifacts,
        "scorer_output_absent_at_freeze": not (EXP / "M-696_cross_profile_analysis.json").exists(),
    }
    OUTPUT.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(record, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
