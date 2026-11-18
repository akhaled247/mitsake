"""Bind a single M682 development resume before additional evaluations."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
OUT = EXP / "M-682_development_continuation_freeze.json"
PARTIAL = EXP / "M-682_development_exact_results.json"
ORIGINAL = EXP / "M-682_implementation_freeze.json"
COHORT = EXP / "M-682_cohort_freeze.json"
SOURCES = (
    "ai-vault-scrabble/AI_Vault/experiments/M-682_amendment_03_development_resume.md",
    "mitsake/scripts/m682_freeze_continuation.py",
    "mitsake/scripts/m682_continue_development.py",
)


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    if OUT.exists():
        raise FileExistsError(f"refusing to overwrite continuation freeze: {OUT}")
    original = json.loads(ORIGINAL.read_text(encoding="utf-8"))
    original_hash = original.pop("freeze_sha256", None)
    canonical = json.dumps(original, sort_keys=True, separators=(",", ":")).encode()
    if hashlib.sha256(canonical).hexdigest() != original_hash:
        raise SystemExit("original M682 implementation freeze checksum mismatch")
    original["freeze_sha256"] = original_hash
    for item in original["frozen_files"]:
        path = ROOT / item["path"]
        if path.stat().st_size != item["bytes"] or digest(path) != item["sha256"]:
            raise SystemExit(f"original M682 frozen source changed: {item['path']}")

    partial = json.loads(PARTIAL.read_text(encoding="utf-8"))
    if partial.get("complete") or partial.get("stage") != "development":
        raise SystemExit("M682 development artifact is not the expected partial run")
    if partial.get("implementation_freeze_sha256") != digest(ORIGINAL):
        raise SystemExit("partial result does not match original M682 implementation freeze")
    if partial.get("cohort_freeze_sha256") != digest(COHORT):
        raise SystemExit("partial result does not match frozen M682 cohort")
    keys = [(row["source_seed"], row["turn_index"]) for row in partial["results"]]
    if len(keys) != len(set(keys)) or len(keys) != 2:
        raise SystemExit("M682 checkpoint does not contain the expected two unique roots")

    files = []
    for relative in SOURCES:
        path = ROOT / relative
        if not path.is_file():
            raise FileNotFoundError(relative)
        files.append({"path": relative, "bytes": path.stat().st_size, "sha256": digest(path)})
    payload = {
        "experiment": "M682",
        "status": "FROZEN_PRE_DEVELOPMENT_CONTINUATION",
        "original_implementation_freeze_sha256": digest(ORIGINAL),
        "cohort_freeze_sha256": digest(COHORT),
        "partial_result_sha256": digest(PARTIAL),
        "partial_roots": keys,
        "continuation_sources": files,
    }
    payload["freeze_sha256"] = hashlib.sha256(
        json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    OUT.write_text(json.dumps(payload, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "freeze_sha256": payload["freeze_sha256"],
        "partial_result_sha256": payload["partial_result_sha256"],
        "continuation_source_count": len(files),
    }, indent=2))


if __name__ == "__main__":
    main()
