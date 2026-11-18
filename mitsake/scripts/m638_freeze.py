"""Freeze M638 sources, opponent binaries, and runtime before collection."""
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
FILES = (
    "docs/spec/RESEARCH-DIVERSITY-POLICY.md",
    "docs/plan/benchmark-seeds.md",
    "ai-vault-scrabble/AI_Vault/AGENT_CURRENT.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-638_post_M637_research_slate.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-638_early_high_phase_rack_posterior_preregistration.md",
    "mitsake/scripts/m638_freeze.py",
    "mitsake/scripts/m638_collect.py",
    "mitsake/scripts/m638_predict.py",
    "mitsake/scripts/m638_score.py",
    "mitsake/scrabble_engine/macondo_match.py",
    "mitsake/scrabble_engine/macondo_opponents.py",
    "mitsake/scrabble_engine/macondo_client.py",
    "mitsake/scrabble_engine/macondo_cgp.py",
    "mitsake/scrabble_engine/opponent_belief.py",
    "mitsake/scrabble_engine/agents.py",
    "mitsake/scrabble_engine/game.py",
    "mitsake/scrabble_engine/lexicon.py",
    "mitsake/scrabble_engine/moves.py",
    "mitsake/scrabble_engine/rules.py",
    "mitsake/scrabble_engine/tiles.py",
    "mitsake/scrabble_engine/native_bridge.py",
    "mitsake/scrabble_native/src/lib.rs",
    "mitsake/scrabble_native/src/search.rs",
    "mitsake/scrabble_native/src/movegen.rs",
    "mitsake/lexicons/nwl23.txt",
)
BINARIES = (
    ".tools/macondo-v0.13.9/macondo.exe",
    ".tools/macondo-cgp-bot-v0.13.9-cgo-1p2.exe",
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
    output = EXP / "M-638_implementation_freeze.json"
    if output.exists():
        raise SystemExit("refusing to overwrite M638 implementation freeze")
    inputs = []
    for relative in FILES + BINARIES:
        path = ROOT / relative
        if not path.is_file():
            raise SystemExit(f"missing frozen input: {relative}")
        inputs.append({"path": relative, "sha256": sha(path), "bytes": path.stat().st_size})
    extension = Path(spec.origin).resolve()
    inputs.append({"path": str(extension), "sha256": sha(extension),
                   "bytes": extension.stat().st_size, "kind": "imported_native_extension"})
    packages = {}
    for name in ("numpy", "scipy", "maturin"):
        try:
            packages[name] = importlib.metadata.version(name)
        except importlib.metadata.PackageNotFoundError:
            packages[name] = None
    try:
        rustc = subprocess.run(["rustc", "--version"], capture_output=True, text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        rustc = None
    freeze = {
        "experiment_id": "M-638", "status": "FROZEN_PRE_COLLECTION",
        "seed_range": [20270923, 20270962], "games": 40, "max_turns": 16,
        "collection_deadline_seconds": 7200, "macondo_helper_timeout_seconds": 12,
        "python_executable": str(Path(sys.executable).resolve()), "python": sys.version,
        "platform": platform.platform(), "rustc": rustc, "packages": packages,
        "native_extension": str(extension), "required_native_exports": list(REQUIRED_EXPORTS),
        "opponent": "Macondo v0.13.9 SIMMING_BOT / NWL23 / one thread",
        "environment": {
            "SCRABBLE_ENGINE": "rust", "EX043_OPPONENT_VERSION": "v0.13.9+NWL23.kwg+cgp-bot",
            "MACONDO_DEFAULT_LEXICON": "NWL23", "MACONDO_CGP_BOT_TIMEOUT_SIM": "12",
            "MACONDO_BOT_SIM_THREADS": "1",
            "MACONDO_BOT_MASTER_SEED": "db4631ec4107cabeb55b5869592f9445dc65858ef3184f1b77919cd86a8eebfe",
        },
        "search_court": {"trials": 8, "candidates": 12, "rollout_depth": 2,
                          "rollout_depth_ms_cap": 1200, "candidate_pool": "equity_score_union",
                          "reply_eval": "max_score", "rollout_utility": "legacy"},
        "prediction": {"control_temperature": 3.0, "treatment_temperature": 6.0,
                       "observed_action_bag_minimum": 10, "current_bag_minimum": 10,
                       "particle_budget": 64, "inference_deadline_ms": 500,
                       "minimum_game_groups": 30, "bootstrap_replicates": 20000,
                       "bootstrap_seed": 638},
        "git_head": subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True,
                                   text=True, check=True).stdout.strip(),
        "worktree_dirty": bool(subprocess.run(["git", "status", "--porcelain"], cwd=ROOT,
                                               capture_output=True, text=True, check=True).stdout.strip()),
        "frozen_files": inputs,
    }
    output.write_text(json.dumps(freeze, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": freeze["status"], "files": len(inputs),
                      "native_extension": str(extension), "git_head": freeze["git_head"]}, indent=2))


if __name__ == "__main__":
    main()
