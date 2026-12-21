"""Create and verify the exact M1253 source and local dependency freeze."""
from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
SOURCE = EXP / "M1253_source_freeze.json"
DEPENDENCIES = EXP / "M1253_dependency_freeze.json"
OLD_SOURCE = EXP / "M1251_source_freeze.json"
OLD_DEPENDENCIES = EXP / "M1251_dependency_freeze.json"
OUTPUTS = (
    "M1253_panel.json", "M1253_progress.jsonl", "M1253_turns.jsonl",
    "M1253_panel_stdout.log", "M1253_panel_stderr.log", "M1253_panel_exit.json",
    "M1253_launcher.process.json", "M1253_view_generation_audit.json",
    "M1253_summary.json", "M1253_results.md", "M1253_source_freeze.json",
    "M1253_dependency_freeze.json",
)
ADDITIONAL_SOURCE = (
    "mitsake/scripts/ex043_macondo_panel.py",
    "mitsake/scripts/m1247_view_generation_audit.py",
    "mitsake/scripts/m1253_view_generation_audit.py",
    "mitsake/scripts/m1253_freeze.py",
    "mitsake/scripts/m1253_analyze.py",
    "ai-vault-scrabble/AI_Vault/experiments/M1253_launch.ps1",
    "ai-vault-scrabble/AI_Vault/experiments/M1253_macondo_108_champion_baseline_preregistration.md",
    "ai-vault-scrabble/AI_Vault/experiments/M1253_seedless_preflight.json",
    "mitsake/scrabble_engine/macondo_match.py",
    "mitsake/tests/test_macondo_bestplay_wall.py",
    "mitsake/tests/test_m1247_view_generation_audit.py",
)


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
    for label, entries in (("source", source["source_sha256"]),
                           ("dependency", dependencies["files"])):
        for relative, expected in entries.items():
            path = REPO / relative
            if not path.is_file():
                errors.append(f"{label} missing: {relative}")
            elif sha(path) != expected:
                errors.append(f"{label} changed: {relative}")
    if errors:
        raise SystemExit("freeze verification failed: " + "; ".join(errors[:20]))
    return {"source_files": len(source["source_sha256"]),
            "dependency_files": len(dependencies["files"]),
            "source_manifest_sha256": sha(SOURCE),
            "dependency_manifest_sha256": sha(DEPENDENCIES),
            "errors": 0}


def create() -> dict:
    collisions = [name for name in OUTPUTS if (EXP / name).exists()]
    if collisions:
        raise SystemExit(f"refusing freeze; output paths already exist: {collisions}")
    old_source = json.loads(OLD_SOURCE.read_text(encoding="utf-8-sig"))["source_sha256"]
    old_deps = json.loads(OLD_DEPENDENCIES.read_text(encoding="utf-8-sig"))["files"]
    source_paths = set(old_source) | set(ADDITIONAL_SOURCE)
    source_hashes = {}
    for relative in sorted(source_paths):
        path = REPO / relative
        if not path.is_file():
            raise SystemExit(f"missing frozen source: {relative}")
        source_hashes[relative] = sha(path)

    dep_paths = set(old_deps)
    assets = REPO / ".tools" / "macondo-v1.0.8" / "unpacked"
    dep_paths.update(p.relative_to(REPO).as_posix() for p in assets.rglob("*") if p.is_file())
    dep_paths.update((
        "mitsake/lexicons/nwl23.txt",
        "mitsake/scrabble_native/target/release/scrabble_native.dll",
    ))
    native_candidates = list((ROOT / "scrabble_native").glob("**/*.pyd"))
    native_candidates += list((ROOT / "scrabble_native").glob("**/*.dll"))
    native_candidates = [p for p in native_candidates if "target" in p.parts]
    if not native_candidates:
        raise SystemExit("no compiled native extension found to freeze")
    dep_paths.update(p.relative_to(REPO).as_posix() for p in native_candidates)
    dependency_hashes = {}
    for relative in sorted(dep_paths):
        path = REPO / relative
        if not path.is_file():
            raise SystemExit(f"missing frozen dependency: {relative}")
        dependency_hashes[relative] = sha(path)

    timestamp = datetime.now(timezone.utc).isoformat()
    SOURCE.write_text(json.dumps({
        "experiment": "M1253", "stage": "frozen_before_seed_invocation",
        "frozen_utc": timestamp, "seed_block": "20302707-20302746 RESERVED_NOT_INVOKED",
        "outputs_absent": True, "output_paths": list(OUTPUTS),
        "source_sha256": source_hashes,
    }, indent=2) + "\n", encoding="utf-8")
    DEPENDENCIES.write_text(json.dumps({
        "experiment": "M1253", "stage": "frozen_before_seed_invocation",
        "frozen_utc": timestamp, "source_freeze": SOURCE.name,
        "covered_files": len(dependency_hashes), "files": dependency_hashes,
    }, indent=2) + "\n", encoding="utf-8")
    return verify()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=("create", "verify"))
    args = parser.parse_args()
    print(json.dumps(create() if args.action == "create" else verify(), sort_keys=True))
