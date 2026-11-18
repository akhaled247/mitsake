"""Write the immutable M614 pre-development treatment freeze."""
from __future__ import annotations

import hashlib
import importlib.util
import json
import platform
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
OUT = EXP / "M-614_treatment_freeze.json"
FILES = [
    "ai-vault-scrabble/AI_Vault/experiments/M-614_tt_action_ordering_preregistration.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-614_collection_freeze.json",
    "ai-vault-scrabble/AI_Vault/experiments/M-614_position_cohort.json",
    "ai-vault-scrabble/AI_Vault/experiments/M-614_position_integrity.json",
    "ai-vault-scrabble/AI_Vault/experiments/M-614_position_freeze.json",
    "mitsake/scripts/m614_collect_endgame_positions.py",
    "mitsake/scripts/m614_audit_positions.py",
    "mitsake/scripts/m614_tt_action_ordering.py",
    "mitsake/scripts/m614_analyze_development.py",
    "mitsake/scripts/m614_freeze_treatment.py",
    "mitsake/scrabble_native/src/endgame.rs",
    "mitsake/scrabble_native/src/lib.rs",
    "mitsake/scrabble_engine/native_bridge.py",
    "mitsake/lexicons/nwl23.txt",
]


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    spec = importlib.util.find_spec("scrabble_native")
    if spec is None or not spec.origin:
        raise RuntimeError("scrabble_native release extension not importable")
    ext_path = Path(spec.origin)
    version = subprocess.run(["rustc", "--version"], capture_output=True, text=True, check=True).stdout.strip()
    git_head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()
    entries = [
        {"path": path, "sha256": digest(ROOT / path), "bytes": (ROOT / path).stat().st_size}
        for path in FILES
    ]
    entries.append({
        "path": str(ext_path),
        "sha256": digest(ext_path),
        "bytes": ext_path.stat().st_size,
        "kind": "installed_release_extension",
    })
    payload = {
        "experiment_id": "M-614",
        "status": "TREATMENT_AND_DEVELOPMENT_PROTOCOL_FROZEN_PRE_OUTCOME",
        "frozen_at_local_date": "2026-11-14",
        "git_head": git_head,
        "worktree_dirty": True,
        "python_executable": sys.executable,
        "python": sys.version,
        "platform": platform.platform(),
        "rustc": version,
        "extension": {"path": str(ext_path), "sha256": digest(ext_path)},
        "cohort_sha256": digest(EXP / "M-614_position_cohort.json"),
        "position_freeze_sha256": digest(EXP / "M-614_position_freeze.json"),
        "development_only_until_gate_passes": True,
        "frozen_files": entries,
    }
    OUT.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": payload["status"], "sha256": digest(OUT), "frozen_files": len(entries)}, indent=2))


if __name__ == "__main__":
    main()
