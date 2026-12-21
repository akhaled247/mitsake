"""Create and verify M1251 source/dependency freezes before seed invocation."""
from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
SOURCE = EXP / "M1251_source_freeze.json"
DEPENDENCIES = EXP / "M1251_dependency_freeze.json"
OLD_SOURCE = EXP / "M1248_source_freeze.json"
OLD_DEPENDENCIES = EXP / "M1248_dependency_freeze.json"
OUTPUTS = (
    "M1251_panel.json", "M1251_progress.jsonl", "M1251_turns.jsonl",
    "M1251_panel_stdout.log", "M1251_panel_stderr.log", "M1251_panel_exit.json",
    "M1251_launcher.process.json", "M1251_frozen_actions.json",
    "M1251_fullgame_progress.jsonl", "M1251_fullgame_results.json",
    "M1251_preholdout_gate.json", "M1251_view_generation_audit.json",
    "M1251_holdout_audit.json", "M1251_source_freeze.json",
    "M1251_dependency_freeze.json",
)
ADDITIONAL_SOURCE = (
    "mitsake/scripts/m1125_common_world_extra_trial_screen.py",
    "mitsake/scripts/m1251_common_world_selective_confirmation.py",
    "mitsake/scripts/m1251_view_generation_audit.py",
    "mitsake/scripts/m1251_holdout_audit.py",
    "mitsake/scripts/m1251_freeze.py",
    "mitsake/scripts/m1251_smoke.py",
    "ai-vault-scrabble/AI_Vault/experiments/M1251_launch.ps1",
    "mitsake/tests/test_m1250_selective_common_world.py",
    "ai-vault-scrabble/AI_Vault/experiments/M1251_selective_common_world_confirmation_preregistration.md",
    "ai-vault-scrabble/AI_Vault/experiments/M1251_smoke.json",
)


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def aggregate(values: dict[str, str]) -> str:
    payload = json.dumps(values, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(payload).hexdigest()


def verify() -> dict:
    source = json.loads(SOURCE.read_text(encoding="utf-8-sig"))
    dependencies = json.loads(DEPENDENCIES.read_text(encoding="utf-8-sig"))
    errors = []
    for name, files in (("source", source["source_sha256"]), ("dependency", dependencies["files"])):
        for relative, expected in files.items():
            path = REPO / relative
            if not path.is_file():
                errors.append(f"{name} missing: {relative}")
            elif sha(path) != expected:
                errors.append(f"{name} changed: {relative}")
    if errors:
        raise SystemExit("freeze verification failed: " + "; ".join(errors[:20]))
    return {
        "source_files": len(source["source_sha256"]),
        "dependency_files": len(dependencies["files"]),
        "source_manifest_sha256": sha(SOURCE),
        "dependency_manifest_sha256": sha(DEPENDENCIES),
        "source_aggregate_sha256": aggregate(source["source_sha256"]),
        "dependency_aggregate_sha256": aggregate(dependencies["files"]),
        "errors": 0,
    }


def create() -> dict:
    collisions = [name for name in OUTPUTS if (EXP / name).exists()]
    if collisions:
        raise SystemExit(f"refusing freeze; output paths already exist: {collisions}")
    old_source = json.loads(OLD_SOURCE.read_text(encoding="utf-8-sig"))["source_sha256"]
    old_deps = json.loads(OLD_DEPENDENCIES.read_text(encoding="utf-8-sig"))["files"]
    paths = set(old_source)
    paths.update(ADDITIONAL_SOURCE)
    source_hashes = {}
    for relative in sorted(paths):
        path = REPO / relative
        if not path.is_file():
            raise SystemExit(f"missing frozen source: {relative}")
        source_hashes[relative] = sha(path)
    dependency_hashes = {}
    for relative in sorted(old_deps):
        path = REPO / relative
        if not path.is_file():
            raise SystemExit(f"missing frozen dependency: {relative}")
        dependency_hashes[relative] = sha(path)
    timestamp = datetime.now(timezone.utc).isoformat()
    source_payload = {
        "experiment": "M1251",
        "stage": "frozen_before_seed_invocation",
        "frozen_utc": timestamp,
        "seed_block": "20302683-20302706 RESERVED_NOT_INVOKED",
        "outputs_absent": True,
        "output_paths": list(OUTPUTS),
        "source_sha256": source_hashes,
    }
    dependency_payload = {
        "experiment": "M1251",
        "stage": "frozen_before_seed_invocation",
        "frozen_utc": timestamp,
        "source_freeze": SOURCE.name,
        "covered_files": len(dependency_hashes),
        "files": dependency_hashes,
    }
    SOURCE.write_text(json.dumps(source_payload, indent=2) + "\n", encoding="utf-8")
    DEPENDENCIES.write_text(json.dumps(dependency_payload, indent=2) + "\n", encoding="utf-8")
    return verify()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=("create", "verify"))
    args = parser.parse_args()
    result = create() if args.action == "create" else verify()
    print(json.dumps(result, sort_keys=True))
