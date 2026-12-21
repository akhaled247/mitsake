"""Freeze and verify M1258 code plus local runtime/model assets."""
from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
OLD_SOURCE = EXP / "M1253_source_freeze.json"
OLD_DEPS = EXP / "M1253_dependency_freeze.json"
SOURCE = EXP / "M1258_source_freeze.json"
DEPENDENCIES = EXP / "M1258_dependency_freeze.json"
NEW_SOURCE = (
    "mitsake/scripts/m1258_freeze.py",
    "mitsake/scripts/m1258_view_generation_audit.py",
    "mitsake/scripts/m1258_analyze.py",
    "mitsake/scripts/m1258_seedless_audit.py",
    "ai-vault-scrabble/AI_Vault/experiments/M1258_launch.ps1",
    "ai-vault-scrabble/AI_Vault/experiments/M1258_smoke.ps1",
    "ai-vault-scrabble/AI_Vault/experiments/M1258_clock_budget_6x64_vs_6x4_preregistration.md",
)
OUTPUTS = tuple(
    f"M1258_{arm}_{suffix}"
    for arm in ("control", "candidate")
    for suffix in ("panel.json", "progress.jsonl", "turns.jsonl", "stdout.log", "stderr.log", "exit.json", "audit.json")
) + ("M1258_summary.json", "M1258_results.md", SOURCE.name, DEPENDENCIES.name,
     "M1258_launcher.process.json")


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def verify() -> dict:
    source = json.loads(SOURCE.read_text(encoding="utf-8-sig"))
    dependencies = json.loads(DEPENDENCIES.read_text(encoding="utf-8-sig"))
    errors = []
    for label, entries in (("source", source["source_sha256"]), ("dependency", dependencies["files"])):
        for relative, expected in entries.items():
            path = REPO / relative
            if not path.is_file() or sha(path) != expected:
                errors.append(f"{label} mismatch: {relative}")
    if errors:
        raise SystemExit("M1258 freeze verification failed: " + "; ".join(errors[:20]))
    return {"source_files": len(source["source_sha256"]), "dependency_files": len(dependencies["files"]),
            "source_manifest_sha256": sha(SOURCE), "dependency_manifest_sha256": sha(DEPENDENCIES),
            "errors": 0}


def create() -> dict:
    collisions = [name for name in OUTPUTS if (EXP / name).exists()]
    if collisions:
        raise SystemExit(f"M1258 output collision: {collisions}")
    old_source = json.loads(OLD_SOURCE.read_text(encoding="utf-8-sig"))["source_sha256"]
    old_deps = json.loads(OLD_DEPS.read_text(encoding="utf-8-sig"))["files"]
    source_paths = set(old_source) | set(NEW_SOURCE)
    source_hashes = {relative: sha(REPO / relative) for relative in sorted(source_paths)}
    dependency_hashes = dict(old_deps)
    for relative, expected in dependency_hashes.items():
        if not (REPO / relative).is_file() or sha(REPO / relative) != expected:
            raise SystemExit(f"M1258 local dependency changed since M1253: {relative}")
    timestamp = datetime.now(timezone.utc).isoformat()
    SOURCE.write_text(json.dumps({
        "experiment": "M1258", "stage": "frozen_before_seed_invocation",
        "frozen_utc": timestamp, "seed_block": "20302747-20302786 RESERVED_NOT_INVOKED",
        "outputs_absent": True, "output_paths": list(OUTPUTS), "source_sha256": source_hashes,
    }, indent=2) + "\n", encoding="utf-8")
    DEPENDENCIES.write_text(json.dumps({
        "experiment": "M1258", "stage": "frozen_before_seed_invocation",
        "frozen_utc": timestamp, "source_freeze": SOURCE.name,
        "covered_files": len(dependency_hashes), "files": dependency_hashes,
    }, indent=2) + "\n", encoding="utf-8")
    return verify()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=("create", "verify"))
    args = parser.parse_args()
    print(json.dumps(create() if args.action == "create" else verify(), sort_keys=True))
