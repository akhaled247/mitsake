"""Second and final outcome-blind freeze after the disclosed M696 record-field fix."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
OUTPUT = EXP / "M-696_corrected_scoring_freeze_retry1.json"


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def main() -> int:
    if OUTPUT.exists() or (EXP / "M-696_cross_profile_analysis.json").exists():
        raise SystemExit("retry1 scoring freeze is write-once and must precede scoring")
    prior = EXP / "M-696_corrected_scoring_freeze.json"
    original = EXP / "M-696_implementation_freeze.json"
    amendment1 = EXP / "M-696_blind_panel_schema_correction_amendment.md"
    amendment2 = EXP / "M-696_frozen_model_record_schema_correction_amendment.md"
    manifest_path = EXP / "M-696_collection_manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if not prior.is_file() or manifest.get("status") != "COMPLETE":
        raise SystemExit("prior blind correction freeze or complete collection is missing")
    if manifest.get("elapsed_seconds", 1e99) > 3600:
        raise SystemExit("registered total wall cap was exceeded")
    artifacts = []
    for profile in manifest["profiles"]:
        if profile.get("status") != "COMPLETE" or profile.get("games") != 20:
            raise SystemExit("both profiles must be complete before scoring freeze")
        for label in ("panel", "turns", "log"):
            item = profile[label]
            path = ROOT / item["path"]
            if digest(path) != item["sha256"] or path.stat().st_size != item["bytes"]:
                raise SystemExit(f"collection artifact differs from manifest: {path}")
            artifacts.append({**item, "kind": label, "profile": profile["opponent"]})
    scorer = ROOT / "mitsake" / "scripts" / "m696_score.py"
    test = ROOT / "mitsake" / "tests" / "test_m696_cross_profile.py"
    record = {
        "experiment_id": "M-696",
        "status": "FROZEN_POST_COLLECTION_PRE_SCORE_PROTOCOL_DEVIATION_RETRY1",
        "purpose": "final blind metadata/model-record schema corrections; analysis criteria unchanged",
        "original_implementation_freeze_sha256": digest(original),
        "original_aggregate_sha256": json.loads(original.read_text(encoding="utf-8"))["aggregate_sha256"],
        "prior_corrected_scoring_freeze_sha256": digest(prior),
        "amendment_01_sha256": digest(amendment1),
        "amendment_02_sha256": digest(amendment2),
        "scorer_sha256": digest(scorer),
        "test_sha256": digest(test),
        "freeze_script_sha256": digest(Path(__file__)),
        "m632_scorer_sha256": digest(ROOT / "mitsake" / "scripts" / "m632_score_phase_policy.py"),
        "m632_confirmation_analysis_sha256": digest(EXP / "M-632_confirmation_analysis.json"),
        "collection_manifest_sha256": digest(manifest_path),
        "collection_artifacts": artifacts,
        "integrity_audit_sha256": digest(EXP / "M-696_pre_score_integrity_audit.json"),
        "scorer_output_absent_at_freeze": not (EXP / "M-696_cross_profile_analysis.json").exists(),
    }
    OUTPUT.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(record, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
