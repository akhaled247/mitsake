"""Freeze M713 code, environment, and seed frames before collection/value work."""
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
EXPECTED_PYTHON = (ROOT / "mitsake" / ".venv" / "Scripts" / "python.exe").resolve()
OUT = EXP / "M-713_implementation_freeze.json"
INPUTS = [
    "docs/spec/RESEARCH-DIVERSITY-POLICY.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-712_disposition.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-712_post_disposition_three_family_slate.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-713_pilot_covariance_gated_world_sampling_preregistration.md",
    "mitsake/scrabble_engine/m713_sampling.py",
    "mitsake/tests/test_m713_sampling.py",
    "mitsake/scripts/m713_freeze.py",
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
        raise SystemExit("refusing to overwrite M713 implementation freeze")
    if Path(sys.executable).resolve() != EXPECTED_PYTHON:
        raise SystemExit(f"M713 must freeze from the repository venv: {EXPECTED_PYTHON}")
    from scrabble_engine.m713_sampling import choose_shared_continuation
    from scrabble_engine.native_bridge import native_diagnostic_depth2_trial_value

    if choose_shared_continuation([[float(i), float(i - 1)] for i in range(8)])[
            "use_shared_worlds"] is not True:
        raise SystemExit("M713 pilot covariance implementation smoke failed")
    if native_diagnostic_depth2_trial_value is None:
        raise SystemExit("M713 native fixed-world evaluator is unavailable")
    for base in (7130201, 7131001):
        error = validate_panel_seeds(base, 250)
        if error:
            raise SystemExit(error)
    spec = importlib.util.find_spec("scrabble_native.scrabble_native")
    if spec is None or not spec.origin:
        raise SystemExit("compiled native extension cannot be resolved")
    extension = Path(spec.origin).resolve()
    missing = [name for name in INPUTS if not (ROOT / name).is_file()]
    if missing:
        raise SystemExit(f"missing M713 freeze input(s): {missing}")
    entries = [{"path": name, "bytes": (ROOT / name).stat().st_size,
                "sha256": sha(ROOT / name)} for name in INPUTS]
    entries.append({"path": str(extension), "bytes": extension.stat().st_size,
                    "sha256": sha(extension), "kind": "loaded_native_extension"})
    packages = {}
    for package in ("numpy", "maturin", "pyo3"):
        try:
            packages[package] = importlib.metadata.version(package)
        except importlib.metadata.PackageNotFoundError:
            packages[package] = None
    rustc = subprocess.run(["rustc", "--version"], capture_output=True,
                           text=True, check=True).stdout.strip()
    doc = {
        "experiment": "M713", "status": "FROZEN_PRE_COLLECTION",
        "primary_family": "Compute allocation, sampling, and metareasoning",
        "family_streak": 1, "seed_frames": {"development": [7130201, 7130450],
                                                "heldout": [7131001, 7131250]},
        "quota_per_split": 20, "max_source_games_per_split": 250,
        "discovery_evaluations_per_candidate": 64, "holdout_worlds_per_candidate": 256,
        "candidate_count": 12, "pilot_worlds": 8, "root_timeout_seconds": 240,
        "split_analysis_cap_seconds": 14400,
        "python_executable": str(EXPECTED_PYTHON), "python_version": sys.version,
        "platform": platform.platform(), "rustc": rustc, "packages": packages,
        "loaded_native_extension": str(extension), "native_sha256": sha(extension),
        "lexicon_path": str((ROOT / "mitsake" / "lexicons" / "nwl23.txt").resolve()),
        "git_head": subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT,
                                    capture_output=True, text=True, check=True).stdout.strip(),
        "worktree_dirty": True, "frozen_files": entries,
        "no_external_strength_data_or_hidden_labels": True,
    }
    doc["freeze_sha256"] = hashlib.sha256(
        json.dumps(doc, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    OUT.write_text(json.dumps(doc, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": doc["status"], "freeze_sha256": doc["freeze_sha256"],
                      "input_count": len(entries), "python": doc["python_executable"],
                      "native_extension": str(extension)}, indent=2))


if __name__ == "__main__":
    main()
