"""Freeze corrected M713 source/runtime set after pre-data freeze audit correction."""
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
OUT = EXP / "M-713_implementation_freeze_retry2.json"
INPUTS = [
    "docs/spec/RESEARCH-DIVERSITY-POLICY.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-712_disposition.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-713_pilot_covariance_gated_world_sampling_preregistration.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-713_freeze_retry1_amendment.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-713_freeze_retry2_amendment.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-713_prior_work_audit.md",
    "mitsake/scrabble_engine/m713_sampling.py",
    "mitsake/tests/test_m713_sampling.py",
    "mitsake/scripts/m713_freeze_retry2.py",
    "mitsake/scripts/m713_collect_states.py",
    "mitsake/scripts/m713_run.py",
    "mitsake/scripts/m713_analyze.py",
    "mitsake/scripts/m684_generation_feasibility.py",
    "mitsake/scripts/m310_candidate_audit.py",
    "mitsake/scripts/m377_paired_sequential_move_identification.py",
    "mitsake/scrabble_engine/native_bridge.py",
    "mitsake/scrabble_engine/game.py",
    "mitsake/scrabble_engine/board.py",
    "mitsake/scrabble_engine/moves.py",
    "mitsake/scrabble_engine/lexicon.py",
    "mitsake/scrabble_engine/tiles.py",
    "mitsake/scrabble_native/src/lib.rs",
    "mitsake/scrabble_native/src/search.rs",
    "mitsake/lexicons/nwl23.txt",
]


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    if OUT.exists():
        raise SystemExit("refusing to overwrite M713 retry2 implementation freeze")
    expected_python = (ROOT / "mitsake" / ".venv" / "Scripts" / "python.exe").resolve()
    if Path(sys.executable).resolve() != expected_python:
        raise SystemExit(f"M713 must freeze from repository venv: {expected_python}")
    from scrabble_engine.m713_sampling import choose_shared_continuation
    from scrabble_engine.native_bridge import native_diagnostic_depth2_trial_value

    if not choose_shared_continuation([[float(i), float(i - 1)] for i in range(8)])[
            "use_shared_worlds"] or native_diagnostic_depth2_trial_value is None:
        raise SystemExit("M713 retry1 mechanism/native smoke failed")
    for base in (7130201, 7131001):
        error = validate_panel_seeds(base, 250)
        if error:
            raise SystemExit(error)
    native_spec = importlib.util.find_spec("scrabble_native.scrabble_native")
    if native_spec is None or not native_spec.origin:
        raise SystemExit("compiled native extension cannot be resolved")
    native = Path(native_spec.origin).resolve()
    missing = [name for name in INPUTS if not (ROOT / name).is_file()]
    if missing:
        raise SystemExit(f"missing M713 retry1 freeze inputs: {missing}")
    files = [{"path": name, "bytes": (ROOT / name).stat().st_size,
              "sha256": sha(ROOT / name)} for name in INPUTS]
    files.append({"path": str(native), "bytes": native.stat().st_size,
                  "sha256": sha(native), "kind": "loaded_native_extension"})
    packages = {}
    for package in ("numpy", "maturin", "pyo3"):
        try:
            packages[package] = importlib.metadata.version(package)
        except importlib.metadata.PackageNotFoundError:
            packages[package] = None
    rustc = subprocess.run(["rustc", "--version"], capture_output=True,
                           text=True, check=True).stdout.strip()
    doc = {"experiment": "M713", "retry": 2, "status": "FROZEN_PRE_COLLECTION",
           "supersedes": ["M-713_implementation_freeze.json", "M-713_implementation_freeze_retry1.json"],
           "primary_family": "Compute allocation, sampling, and metareasoning",
           "family_streak": 1,
           "seed_frames": {"development": [7130201, 7130450], "heldout": [7131001, 7131250]},
           "quota_per_split": 20, "max_source_games_per_split": 250,
           "candidate_count": 12, "discovery_worlds_per_candidate": 64,
           "holdout_worlds_per_candidate": 256, "pilot_worlds": 8,
           "root_timeout_seconds": 240, "split_analysis_cap_seconds": 14400,
           "python_executable": str(expected_python), "python_version": sys.version,
           "platform": platform.platform(), "rustc": rustc, "packages": packages,
           "lexicon_path": str((ROOT / "mitsake" / "lexicons" / "nwl23.txt").resolve()),
           "loaded_native_extension": str(native), "native_sha256": sha(native),
           "git_head": subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT,
                                      capture_output=True, text=True, check=True).stdout.strip(),
           "worktree_dirty": True, "frozen_files": files,
           "no_external_strength_data_or_hidden_labels": True}
    doc["freeze_sha256"] = hashlib.sha256(
        json.dumps(doc, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    OUT.write_text(json.dumps(doc, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": doc["status"], "freeze_sha256": doc["freeze_sha256"],
                      "input_count": len(files), "native_extension": str(native)}, indent=2))


if __name__ == "__main__":
    main()
