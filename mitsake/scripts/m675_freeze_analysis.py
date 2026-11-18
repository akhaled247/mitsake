"""Freeze corrected M675 analysis source without rewriting the collection freeze."""
from __future__ import annotations

import hashlib
import json
import platform
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
OUT = EXP / "M-675_analysis_source_freeze_v7.json"
FILES = [
    *sorted(Path("mitsake/scrabble_engine").glob("*.py")),
    Path("mitsake/scripts/m675_collect_states.py"),
    Path("mitsake/scripts/m675_freeze.py"),
    Path("mitsake/scripts/m675_freeze_analysis.py"),
    Path("mitsake/scripts/m675_run.py"),
    Path("mitsake/scripts/m675_analyze.py"),
    Path("mitsake/scripts/m675_verify_oracle.py"),
    Path("mitsake/tests/test_m675_information_set.py"),
    Path("mitsake/pyproject.toml"),
    Path("mitsake/requirements-dev.txt"),
    Path("docs/spec/RESEARCH-DIVERSITY-POLICY.md"),
    *sorted(EXP.glob("M-675_*preregistration*.md")),
]


def payload() -> dict:
    hashes = {str(path).replace("\\", "/"): hashlib.sha256((ROOT / path).read_bytes()).hexdigest() for path in FILES}
    return {
        "experiment": "M675",
        "purpose": "corrected pre-outcome analysis source; collection freeze remains separately immutable",
        "python": platform.python_version(),
        "source_sha256": hashes,
        "collection_source_freeze_sha256": json.loads((EXP / "M-675_implementation_freeze.json").read_text(encoding="utf-8"))["freeze_sha256"],
        "superseded_analysis_freeze_sha256": json.loads((EXP / "M-675_analysis_source_freeze.json").read_text(encoding="utf-8"))["freeze_sha256"],
        "prior_corrected_analysis_freeze_sha256": json.loads((EXP / "M-675_analysis_source_freeze_v2.json").read_text(encoding="utf-8"))["freeze_sha256"],
        "prior_analysis_freeze_v3_sha256": json.loads((EXP / "M-675_analysis_source_freeze_v3.json").read_text(encoding="utf-8"))["freeze_sha256"],
        "prior_analysis_freeze_v4_sha256": json.loads((EXP / "M-675_analysis_source_freeze_v4.json").read_text(encoding="utf-8"))["freeze_sha256"],
        "prior_analysis_freeze_v5_sha256": json.loads((EXP / "M-675_analysis_source_freeze_v5.json").read_text(encoding="utf-8"))["freeze_sha256"],
        "prior_analysis_freeze_v6_sha256": json.loads((EXP / "M-675_analysis_source_freeze_v6.json").read_text(encoding="utf-8"))["freeze_sha256"],
        "public_cohort_sha256": hashlib.sha256((EXP / "M-675_public_cohort.json").read_bytes()).hexdigest(),
    }


def main() -> None:
    frozen = payload()
    encoded = json.dumps(frozen, sort_keys=True, separators=(",", ":")).encode()
    frozen["freeze_sha256"] = hashlib.sha256(encoded).hexdigest()
    if OUT.exists():
        existing = json.loads(OUT.read_text(encoding="utf-8"))
        if existing != frozen:
            raise SystemExit("M675 analysis freeze already exists with different content")
        print(existing["freeze_sha256"])
        return
    OUT.write_text(json.dumps(frozen, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print(frozen["freeze_sha256"])


if __name__ == "__main__":
    main()
