"""Freeze M632's phase-conditioned action-model data collection."""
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
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
EXPECTED_PYTHON = ENGINE / ".venv" / "Scripts" / "python.exe"
FILES = [
    "docs/spec/RESEARCH-DIVERSITY-POLICY.md",
    "docs/plan/benchmark-seeds.md",
    "tasks/todo.md",
    "ai-vault-scrabble/AI_Vault/AGENT_CURRENT.md",
    "ai-vault-scrabble/AI_Vault/EXPERIMENT_REGISTRY.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-631_post_disposition_research_slate.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-631_confirmation_runtime_failure.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-632_phase_conditioned_choice_preregistration.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-565_softmax_reply_policy_confirmation_results.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-615_bayesian_reply_type_results.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-570_topk_equity_reply_mass_results.md",
    "mitsake/scripts/ex043_macondo_panel.py",
    "mitsake/scripts/run_bench_external.py",
    "mitsake/scripts/m632_freeze.py",
    "mitsake/scripts/m632_collect.py",
    "mitsake/scripts/m632_score_phase_policy.py",
    "mitsake/scripts/m565_softmax_reply_policy_confirmation.py",
    "mitsake/scrabble_engine/agents.py",
    "mitsake/scrabble_engine/native_bridge.py",
    "mitsake/scrabble_engine/macondo_match.py",
    "mitsake/scrabble_engine/macondo_client.py",
    "mitsake/scrabble_engine/macondo_opponents.py",
    "mitsake/scrabble_engine/benchmark_seeds.py",
    "mitsake/scrabble_engine/board.py",
    "mitsake/scrabble_engine/evaluate.py",
    "mitsake/scrabble_engine/lexicon.py",
    "mitsake/scrabble_engine/moves.py",
    "mitsake/scrabble_engine/tiles.py",
    "mitsake/scrabble_native/src/lib.rs",
    "mitsake/scrabble_native/src/search.rs",
    "mitsake/lexicons/nwl23.txt",
]
BINARIES = [
    ".tools/macondo-v0.13.9/macondo.exe",
    ".tools/macondo-cgp-bot-v0.13.9-cgo-1p2.exe",
    ".tools/onnxruntime-v1.29.1/onnxruntime-win-x64-1.29.1/lib/onnxruntime.dll",
]
REQUIRED_EXPORTS = ("last_depth2_root_movegen_ms", "last_depth2_cvar_diagnostics")


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    if Path(sys.executable).resolve() != EXPECTED_PYTHON.resolve():
        raise SystemExit(f"wrong interpreter: {sys.executable}; expected {EXPECTED_PYTHON}")
    import scrabble_native

    missing_exports = [name for name in REQUIRED_EXPORTS if not hasattr(scrabble_native, name)]
    if missing_exports:
        raise SystemExit(f"native extension is missing required exports: {missing_exports}")
    extension_spec = importlib.util.find_spec("scrabble_native.scrabble_native")
    if extension_spec is None or not extension_spec.origin:
        raise SystemExit("cannot resolve imported scrabble_native binary extension")
    target = EXP / "M-632_development_freeze.json"
    if target.exists():
        raise SystemExit("refusing to overwrite M-632_development_freeze.json")
    names = FILES + BINARIES
    missing = [name for name in names if not (ROOT / name).is_file()]
    if missing:
        raise SystemExit(f"missing frozen inputs: {missing}")
    entries = [{"path": name, "sha256": digest(ROOT / name), "bytes": (ROOT / name).stat().st_size}
               for name in names]
    extension = Path(extension_spec.origin).resolve()
    entries.append({"path": str(extension), "sha256": digest(extension), "bytes": extension.stat().st_size,
                    "kind": "imported_native_extension"})
    packages = {}
    for name in ("numpy", "scipy", "maturin"):
        try:
            packages[name] = importlib.metadata.version(name)
        except importlib.metadata.PackageNotFoundError:
            packages[name] = None
    rustc = subprocess.run(["rustc", "--version"], capture_output=True, text=True, check=True).stdout.strip()
    git_head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT,
                              capture_output=True, text=True, check=True).stdout.strip()
    frozen = {
        "experiment_id": "M-632", "stage": "development", "status": "FROZEN_PRE_COLLECTION",
        "development_seed_range": [20270803, 20270842],
        "training_seed_range": [20270803, 20270822],
        "validation_seed_range": [20270823, 20270842],
        "conditional_confirmation_seed_range": [20270843, 20270862],
        "games": 40, "deadline_seconds": 7200, "macondo_helper_timeout_seconds": 12,
        "python_executable": str(Path(sys.executable).resolve()), "python": sys.version,
        "platform": platform.platform(), "rustc": rustc, "packages": packages,
        "native_extension": str(extension), "required_native_exports": list(REQUIRED_EXPORTS),
        "opponent": "Macondo v0.13.9 SIMMING_BOT / NWL23 / one thread",
        "environment": {
            "SCRABBLE_ENGINE": "rust",
            "EX043_OPPONENT_VERSION": "v0.13.9+NWL23.kwg+cgp-bot",
            "MACONDO_DEFAULT_LEXICON": "NWL23",
            "MACONDO_CGP_BOT_EXE": ".tools/macondo-cgp-bot-v0.13.9-cgo-1p2.exe",
            "MACONDO_CGP_BOT_TIMEOUT_SIM": "12",
            "MACONDO_BOT_SIM_THREADS": "1",
            "MACONDO_BOT_MASTER_SEED": "db4631ec4107cabeb55b5869592f9445dc65858ef3184f1b77919cd86a8eebfe",
            "MACONDO_ONNXRUNTIME_LIB": ".tools/onnxruntime-v1.29.1/onnxruntime-win-x64-1.29.1/lib/onnxruntime.dll",
        },
        "search_court": {"trials": 8, "candidates": 12, "depth": 2, "rollout_cap_ms": 1200,
                         "candidate_pool": "equity_score_union", "reply_eval": "max_score",
                         "rollout_utility": "legacy", "depth2_objective": "spread"},
        "analysis": {"phase_boundary_bag_count_before": 10, "candidate_temperatures": [2, 3, 4, 6, 8],
                     "bootstrap_replicates": 20000, "bootstrap_seed": 632},
        "git_head": git_head, "worktree_dirty": True, "frozen_files": entries,
    }
    target.write_text(json.dumps(frozen, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": frozen["status"], "freeze_sha256": digest(target),
                      "frozen_files": len(entries), "python": frozen["python_executable"],
                      "native_exports": REQUIRED_EXPORTS}, indent=2))


if __name__ == "__main__":
    main()
