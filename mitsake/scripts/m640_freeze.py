"""Freeze M640's dedicated source, runtime, lexicon, and opponent before collection."""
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
ENGINE = ROOT / "mitsake"
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
PYTHON = ENGINE / ".venv/Scripts/python.exe"
TARGET = EXP / "M-640_development_freeze_v2.json"
FILES = (
    "docs/spec/RESEARCH-DIVERSITY-POLICY.md", "docs/plan/benchmark-seeds.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-639_phase_aware_posterior_search_results.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-640_post_M639_research_slate.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-640_leave_value_choice_preregistration.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-640_seed_reservation.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-640_precollection_implementation_correction.md",
    "mitsake/scripts/m640_freeze.py", "mitsake/scripts/m640_collect.py", "mitsake/scripts/m640_score.py",
    "mitsake/scripts/m632_score_phase_policy.py", "mitsake/scrabble_engine/macondo_match.py",
    "mitsake/scrabble_engine/macondo_opponents.py", "mitsake/scrabble_engine/macondo_client.py",
    "mitsake/scrabble_engine/macondo_cgp.py", "mitsake/scrabble_engine/board.py",
    "mitsake/scrabble_engine/evaluate.py", "mitsake/scrabble_engine/klv2_reader.py",
    "mitsake/scrabble_engine/lexicon.py", "mitsake/scrabble_engine/moves.py",
    "mitsake/scrabble_engine/rules.py", "mitsake/scrabble_engine/tiles.py",
    "mitsake/scrabble_engine/native_bridge.py", "mitsake/scrabble_native/src/lib.rs",
    "mitsake/scrabble_native/src/search.rs", "mitsake/scrabble_native/src/movegen.rs",
    "mitsake/lexicons/nwl23.txt", ".tools/macondo-v0.13.9/data/lexica/gaddag/NWL23.klv2",
)
BINARIES = (
    ".tools/macondo-v0.13.9/macondo.exe", ".tools/macondo-cgp-bot-v0.13.9-cgo-1p2.exe",
    ".tools/onnxruntime-v1.29.1/onnxruntime-win-x64-1.29.1/lib/onnxruntime.dll",
)
REQUIRED_EXPORTS = ("last_depth2_root_movegen_ms", "last_depth2_cvar_diagnostics")


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    if Path(sys.executable).resolve() != PYTHON.resolve():
        raise SystemExit(f"wrong Python: {sys.executable}; expected {PYTHON}")
    import scrabble_native
    missing = [name for name in REQUIRED_EXPORTS if not hasattr(scrabble_native, name)]
    if missing:
        raise SystemExit(f"native extension missing required exports: {missing}")
    spec = importlib.util.find_spec("scrabble_native.scrabble_native")
    if spec is None or not spec.origin:
        raise SystemExit("cannot locate imported native extension")
    if TARGET.exists():
        raise SystemExit("refusing to overwrite M640 development freeze")
    names = FILES + BINARIES
    missing_files = [name for name in names if not (ROOT / name).is_file()]
    if missing_files:
        raise SystemExit(f"missing frozen inputs: {missing_files}")
    inputs = [{"path": name, "sha256": sha(ROOT / name), "bytes": (ROOT / name).stat().st_size}
              for name in names]
    extension = Path(spec.origin).resolve()
    inputs.append({"path": str(extension), "sha256": sha(extension), "bytes": extension.stat().st_size,
                   "kind": "imported_native_extension"})
    packages = {}
    for name in ("numpy", "scipy", "maturin"):
        try:
            packages[name] = importlib.metadata.version(name)
        except importlib.metadata.PackageNotFoundError:
            packages[name] = None
    frozen = {
        "experiment_id": "M-640", "stage": "development", "status": "FROZEN_PRE_COLLECTION",
        "seed_range": [20270983, 20271042], "training_seed_range": [20270983, 20271012],
        "validation_seed_range": [20271013, 20271042], "confirmation_seed_range_conditional": [20271043, 20271062],
        "games": 60, "max_turns": 16, "deadline_seconds": 3600, "macondo_helper_timeout_seconds": 12,
        "python_executable": str(Path(sys.executable).resolve()), "python": sys.version,
        "platform": platform.platform(), "packages": packages,
        "native_extension": str(extension), "required_native_exports": list(REQUIRED_EXPORTS),
        "opponent": "Macondo v0.13.9 SIMMING_BOT / NWL23 / one thread",
        "environment": {"SCRABBLE_ENGINE": "rust", "EX043_OPPONENT_VERSION": "v0.13.9+NWL23.kwg+cgp-bot",
                        "MACONDO_DEFAULT_LEXICON": "NWL23", "MACONDO_CGP_BOT_TIMEOUT_SIM": "12",
                        "MACONDO_BOT_SIM_THREADS": "1",
                        "MACONDO_BOT_MASTER_SEED": "db4631ec4107cabeb55b5869592f9445dc65858ef3184f1b77919cd86a8eebfe"},
        "panel": {"max_turns": 16, "games": 60, "seat_assignment": "alternating by game index",
                  "search_trials": 8, "search_candidates": 12, "search_depth": 2,
                  "rollout_depth_ms_cap": 1200, "candidate_pool": "equity_score_union",
                  "reply_eval": "max_score", "rollout_utility": "legacy",
                  "capture_macondo_rack_for_offline_scoring": True},
        "model": {"high_bag_minimum": 10, "fixed_temperature": 6,
                  "gamma_grid": [0, 0.25, 0.5, 0.75, 1, 1.25, 1.5, 2],
                  "baseline_gamma": 1, "bootstrap_replicates": 20000, "bootstrap_seed": 64050001},
        "git_head": subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True,
                                    text=True, check=True).stdout.strip(),
        "worktree_dirty": bool(subprocess.run(["git", "status", "--porcelain"], cwd=ROOT,
                                               capture_output=True, text=True, check=True).stdout.strip()),
        "frozen_files": inputs,
    }
    TARGET.write_text(json.dumps(frozen, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"freeze": str(TARGET.relative_to(ROOT)), "sha256": sha(TARGET),
                      "frozen_inputs": len(inputs), "native_extension": str(extension)}, indent=2))


if __name__ == "__main__":
    main()
