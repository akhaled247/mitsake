"""Freeze M714 implementation, runtime, lexicon, and native binary pre-collection."""
from __future__ import annotations

import hashlib
import importlib.metadata
import importlib.util
import json
import platform
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))
from scrabble_engine.benchmark_seeds import validate_panel_seeds

EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
OUT = EXP / "M-714_implementation_freeze.json"
TIER1 = EXP / "M-714_tier1_validation.json"
INPUTS = [
    "docs/spec/RESEARCH-DIVERSITY-POLICY.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-714_counterfactual_value_distillation_preregistration.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-714_external_and_source_audit.md",
    "mitsake/scrabble_engine/m714_value_distillation.py",
    "mitsake/tests/test_m714_value_distillation.py",
    "mitsake/scripts/m714_tier1.py",
    "mitsake/scripts/m714_freeze.py",
    "mitsake/scripts/m714_collect_states.py",
    "mitsake/scripts/m714_run.py",
    "mitsake/scripts/m714_analyze.py",
    "mitsake/scripts/m310_candidate_audit.py",
    "mitsake/scrabble_engine/native_bridge.py",
    "mitsake/scrabble_engine/game.py",
    "mitsake/scrabble_engine/board.py",
    "mitsake/scrabble_engine/moves.py",
    "mitsake/scrabble_engine/agents.py",
    "mitsake/scrabble_engine/evaluate.py",
    "mitsake/scrabble_engine/lexicon.py",
    "mitsake/scrabble_engine/tiles.py",
    "mitsake/scrabble_native/src/lib.rs",
    "mitsake/scrabble_native/src/search.rs",
    "mitsake/lexicons/nwl23.txt",
]


def sha_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha_file(path: Path) -> str:
    return sha_bytes(path.read_bytes())


def main() -> None:
    if OUT.exists():
        raise SystemExit("refusing to overwrite M714 implementation freeze")
    expected_python = (ROOT / "mitsake" / ".venv" / "Scripts" / "python.exe").resolve()
    if Path(sys.executable).resolve() != expected_python:
        raise SystemExit(f"run from repository venv: {expected_python}")
    validation = json.loads(TIER1.read_text(encoding="utf-8"))
    vb = dict(validation); claimed = vb.pop("validation_sha256", None)
    if validation.get("status") != "PASS" or claimed != sha_bytes(json.dumps(
            vb, sort_keys=True, separators=(",", ":")).encode()):
        raise SystemExit("M714 Tier1 artifact missing or checksum invalid")
    for base, count in ((7140201, 300), (7141001, 300)):
        error = validate_panel_seeds(base, count)
        if error:
            raise SystemExit(error)
    spec = importlib.util.find_spec("scrabble_native.scrabble_native")
    if spec is None or not spec.origin:
        raise SystemExit("compiled native extension cannot be resolved")
    native = Path(spec.origin).resolve()
    missing = [name for name in INPUTS if not (ROOT / name).is_file()]
    if missing:
        raise SystemExit(f"M714 frozen input missing: {missing}")
    files = [{"path": name, "bytes": (ROOT / name).stat().st_size,
              "sha256": sha_file(ROOT / name)} for name in INPUTS]
    files.append({"path": str(native), "bytes": native.stat().st_size,
                  "sha256": sha_file(native), "kind": "loaded_native_extension"})
    packages = {}
    for package in ("numpy", "pytest", "maturin", "pyo3"):
        try:
            packages[package] = importlib.metadata.version(package)
        except importlib.metadata.PackageNotFoundError:
            packages[package] = None
    rustc = subprocess.run(["rustc", "--version"], capture_output=True,
                           text=True, check=True).stdout.strip()
    doc = {"experiment": "M714", "status": "FROZEN_PRE_COLLECTION",
           "primary_family": "Evaluation, utility, and learned value/policy models",
           "family_streak": 1,
           "seed_frames": {"development": [7140201, 7140500], "heldout": [7141001, 7141300]},
           "quota": {"development_roots": 40, "heldout_roots": 20,
                     "development_max_games": 300, "heldout_max_games": 300},
           "candidate_count": 12, "development_worlds_per_action": 24,
           "heldout_worlds_per_action": 128, "ridge_alpha": 10.0,
           "root_timeout_seconds": 180, "split_analysis_cap_seconds": 14400,
           "tier1_validation_sha256": claimed,
           "python_executable": str(expected_python), "python_version": sys.version,
           "platform": platform.platform(), "rustc": rustc, "packages": packages,
           "lexicon_path": str((ROOT / "mitsake" / "lexicons" / "nwl23.txt").resolve()),
           "loaded_native_extension": str(native), "native_sha256": sha_file(native),
           "git_head": subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT,
                                       capture_output=True, text=True, check=True).stdout.strip(),
           "worktree_dirty": True, "frozen_files": files,
           "no_hidden_rack_or_ordered_bag_serialization": True,
           "no_strength_or_champion_promotion_authorized": True}
    doc["freeze_sha256"] = sha_bytes(json.dumps(doc, sort_keys=True, separators=(",", ":")).encode())
    OUT.write_text(json.dumps(doc, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": doc["status"], "freeze_sha256": doc["freeze_sha256"],
                      "frozen_file_count": len(files), "native_sha256": doc["native_sha256"]}, indent=2))


if __name__ == "__main__":
    main()
