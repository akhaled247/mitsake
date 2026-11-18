"""Freeze M655 source, extension, and preregistration before local collection."""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))

import scrabble_native


VAULT = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
OUTPUT = VAULT / "M-655_retry1_implementation_freeze_v2.json"
SOURCE_PATHS = (
    "ai-vault-scrabble/AI_Vault/experiments/M-655_post_M654_research_slate.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-655_game_level_credit_bank_preregistration.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-655_preregistration_amendment_root_audit_import.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-655_preregistration_amendment_rust_dispatch_failure.md",
    "mitsake/scrabble_engine/game_search_budget.py",
    "mitsake/scrabble_native/src/search.rs",
    "mitsake/scrabble_native/src/lib.rs",
    "mitsake/scrabble_engine/native_bridge.py",
    "mitsake/scrabble_engine/search_stats.py",
    "mitsake/scripts/m655_collect_roots.py",
    "mitsake/scripts/m655_evaluate_bank.py",
    "mitsake/scripts/m655_analyze_resource_retry1.py",
    "mitsake/scripts/m655_freeze_implementation.py",
    "mitsake/scripts/m655_freeze_roots.py",
)


def hash_file(path: Path) -> dict:
    data = path.read_bytes()
    return {
        "path": str(path.resolve()),
        "bytes": len(data),
        "sha256": hashlib.sha256(data).hexdigest(),
    }


def main() -> None:
    missing = [name for name in SOURCE_PATHS if not (ROOT / name).is_file()]
    if missing:
        raise FileNotFoundError(f"create/finalize source before freeze: {missing}")
    revision = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    files = [hash_file(ROOT / name) for name in SOURCE_PATHS]
    files.append(hash_file(Path(scrabble_native.__file__)))
    OUTPUT.write_text(json.dumps({
        "experiment_id": "M-655",
        "git_head": revision,
        "working_tree_modified": True,
        "scope": "pre-collection source, native extension, and preregistration freeze",
        "files": files,
    }, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"freeze": str(OUTPUT.relative_to(ROOT)), "files": len(files)}, indent=2))


if __name__ == "__main__":
    main()
