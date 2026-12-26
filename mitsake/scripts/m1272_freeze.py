"""Freeze and verify M1272 source, dependencies, and local model/runtime."""
from __future__ import annotations

import hashlib
import json
import platform
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
SOURCE = EXP / "M1272_source_freeze.json"
DEPENDENCIES = EXP / "M1272_dependency_freeze.json"
OLD_SOURCE = EXP / "M1258_source_freeze.json"
OLD_DEPS = EXP / "M1258_dependency_freeze.json"
NEW_PATHS = (
    "mitsake/scripts/m1272_freeze.py",
    "mitsake/scripts/m1272_audit_arm.py",
    "mitsake/scripts/m1272_analyze.py",
    "ai-vault-scrabble/AI_Vault/experiments/M1272_smoke.ps1",
    "ai-vault-scrabble/AI_Vault/experiments/M1272_score_guard_macondo_panel_preregistration.md",
    "ai-vault-scrabble/AI_Vault/experiments/M1272_launch.ps1",
    "mitsake/scripts/ex043_macondo_panel.py",
    "mitsake/scrabble_engine/macondo_match.py",
    "mitsake/scrabble_engine/agents.py",
    "ai-vault-scrabble/AI_Vault/experiments/M1271_integrity_closeout.md",
    "ai-vault-scrabble/AI_Vault/experiments/M1271_integrity_closeout.json",
    "ai-vault-scrabble/AI_Vault/experiments/M1271_score_guard_macondo_panel_preregistration.md",
)
OUTPUTS = tuple(
    f"M1272_panel_{arm}_{suffix}"
    for arm in ("raw", "guarded")
    for suffix in ("panel.json", "progress.jsonl", "turns.jsonl", "stdout.log",
                   "stderr.log", "exit.json", "audit.json")
) + ("M1272_summary.json", "M1272_results.md", "M1272_launcher.process.json",
     SOURCE.name, DEPENDENCIES.name)


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def manifests() -> tuple[dict, dict]:
    old_source = json.loads(OLD_SOURCE.read_text(encoding="utf-8-sig"))["source_sha256"]
    old_manifest = json.loads(OLD_DEPS.read_text(encoding="utf-8-sig"))
    old_deps = old_manifest["files"]
    source_paths = set(old_source) | set(NEW_PATHS)
    source_paths.update(
        str(path.relative_to(REPO)).replace("\\", "/")
        for root in (ROOT / "scrabble_engine", ROOT / "scrabble_native" / "src")
        for path in root.rglob("*") if path.is_file() and path.suffix in (".py", ".rs")
    )
    source = {relative: sha(REPO / relative) for relative in sorted(source_paths)}
    unavailable_inherited = sorted(path for path in old_deps if not (REPO / path).is_file())
    deps = {path: digest for path, digest in old_deps.items()
            if (REPO / path).is_file()}
    deps["mitsake/lexicons/nwl23.txt"] = sha(ROOT / "lexicons" / "nwl23.txt")
    for arm in ("raw", "guarded"):
        for suffix in ("panel.json", "progress.jsonl", "turns.jsonl", "audit.json"):
            relative = f"ai-vault-scrabble/AI_Vault/experiments/M1272_smoke2_{arm}_{suffix}"
            deps[relative] = sha(REPO / relative)
    import scrabble_native
    native_path = Path(scrabble_native.__file__).resolve()
    deps[str(native_path.relative_to(REPO)).replace("\\", "/")] = sha(native_path)
    pip_freeze = subprocess.run([sys.executable, "-m", "pip", "freeze"],
                                check=True, capture_output=True, text=True).stdout
    environment = {
        "python_version": sys.version,
        "platform": platform.platform(),
        "pip_freeze_sha256": hashlib.sha256(pip_freeze.encode("utf-8")).hexdigest(),
    }
    for relative in deps:
        if not (REPO / relative).is_file():
            raise SystemExit(f"missing dependency during M1272 freeze: {relative}")
    return ({"source_sha256": source}, {
        "files": {p: sha(REPO / p) for p in sorted(deps)},
        "environment": environment,
        "inherited_manifest_sha256": sha(OLD_DEPS),
        "inherited_unavailable_paths": unavailable_inherited,
    })


def verify() -> dict:
    source = json.loads(SOURCE.read_text(encoding="utf-8-sig"))
    deps = json.loads(DEPENDENCIES.read_text(encoding="utf-8-sig"))
    errors = []
    for label, entries in (("source", source["source_sha256"]), ("dependency", deps["files"])):
        for relative, expected in entries.items():
            path = REPO / relative
            if not path.is_file() or sha(path) != expected:
                errors.append(f"{label} mismatch: {relative}")
    if errors:
        raise SystemExit("M1272 freeze verification failed: " + "; ".join(errors[:20]))
    return {"stage": source["stage"], "source_files": len(source["source_sha256"]),
            "dependency_files": len(deps["files"]), "errors": 0,
            "source_freeze_sha256": sha(SOURCE), "dependency_freeze_sha256": sha(DEPENDENCIES)}


def create() -> dict:
    collisions = [name for name in OUTPUTS if (EXP / name).exists()]
    if collisions:
        raise SystemExit(f"M1272 output collision: {collisions}")
    source, deps = manifests()
    now = datetime.now(timezone.utc).isoformat()
    revision = subprocess.run(["git", "rev-parse", "HEAD"], cwd=REPO,
                              check=True, capture_output=True, text=True).stdout.strip()
    source.update({"experiment": "M1272", "stage": "frozen_before_official_invocation",
                   "frozen_utc": now, "git_head": revision,
                   "seed_block": "20302827-20302866 RESERVED_NOT_INVOKED",
                   "outputs_absent": True, "output_paths": list(OUTPUTS)})
    deps.update({"experiment": "M1272", "stage": "frozen_before_official_invocation",
                 "frozen_utc": now, "source_freeze": SOURCE.name,
                 "inherited_environment_note":
                     "M1258 dependency paths absent from the current Python 3.15 venv are listed explicitly; current package freeze hash and native binary are recorded."})
    SOURCE.write_text(json.dumps(source, indent=2) + "\n", encoding="utf-8")
    DEPENDENCIES.write_text(json.dumps(deps, indent=2) + "\n", encoding="utf-8")
    return verify()


if __name__ == "__main__":
    action = sys.argv[1] if len(sys.argv) == 2 else ""
    if action not in ("create", "verify"):
        raise SystemExit("usage: m1272_freeze.py create|verify")
    print(json.dumps(create() if action == "create" else verify(), indent=2))
