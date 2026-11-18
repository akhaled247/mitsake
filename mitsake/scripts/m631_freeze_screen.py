"""Freeze M631 screen inputs before either arm starts."""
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
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
FILES = [
    "ai-vault-scrabble/AI_Vault/experiments/M-630_score_margin_tail_utility_preregistration.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-630_activation_gate_amendment.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-630_screen_feasibility_disposition.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-631_reselection_after_M630_feasibility.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-631_margin_tail_utility_feasibility_preregistration.md",
    "ai-vault-scrabble/AI_Vault/EXPERIMENT_REGISTRY.md",
    "ai-vault-scrabble/AI_Vault/AGENT_CURRENT.md",
    "docs/spec/RESEARCH-DIVERSITY-POLICY.md",
    "docs/plan/benchmark-seeds.md",
    "tasks/todo.md",
    "mitsake/scripts/ex043_macondo_panel.py",
    "mitsake/scripts/run_bench_external.py",
    "mitsake/scripts/m631_freeze_screen.py",
    "mitsake/scripts/m631_collect_screen.py",
    "mitsake/scripts/m631_analyze_screen.py",
    "mitsake/scripts/m630_analyze_margin_cvar_panel.py",
    "mitsake/scrabble_engine/agents.py",
    "mitsake/scrabble_engine/native_bridge.py",
    "mitsake/scrabble_engine/search_stats.py",
    "mitsake/scrabble_engine/search_diagnostics.py",
    "mitsake/scrabble_engine/macondo_match.py",
    "mitsake/scrabble_engine/macondo_client.py",
    "mitsake/scrabble_engine/macondo_opponents.py",
    "mitsake/scrabble_engine/benchmark_seeds.py",
    "mitsake/scrabble_native/src/lib.rs",
    "mitsake/scrabble_native/src/search.rs",
    "mitsake/lexicons/nwl23.txt",
]
BINARIES = [
    ".tools/macondo-v0.13.9/macondo.exe",
    ".tools/macondo-cgp-bot-v0.13.9-cgo-1p2.exe",
    ".tools/onnxruntime-v1.29.1/onnxruntime-win-x64-1.29.1/lib/onnxruntime.dll",
]


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    target = EXP / "M-631_screen_freeze.json"
    if target.exists():
        raise SystemExit("refusing to overwrite M-631_screen_freeze.json")
    missing = [str(ROOT / name) for name in FILES + BINARIES if not (ROOT / name).is_file()]
    if missing:
        raise SystemExit(f"missing frozen input(s): {missing}")
    extension_spec = importlib.util.find_spec("scrabble_native")
    if extension_spec is None or not extension_spec.origin:
        raise SystemExit("scrabble_native extension is not importable")
    extension = Path(extension_spec.origin)
    entries = [
        {"path": name, "sha256": digest(ROOT / name), "bytes": (ROOT / name).stat().st_size}
        for name in FILES + BINARIES
    ]
    entries.append({"path": str(extension), "sha256": digest(extension),
                    "bytes": extension.stat().st_size, "kind": "installed_release_extension"})
    packages = {}
    for name in ("numpy", "scipy", "maturin", "pyo3"):
        try:
            packages[name] = importlib.metadata.version(name)
        except importlib.metadata.PackageNotFoundError:
            packages[name] = None
    rustc = subprocess.run(["rustc", "--version"], capture_output=True, text=True, check=True).stdout.strip()
    git_head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT,
                              capture_output=True, text=True, check=True).stdout.strip()
    frozen = {
        "experiment_id": "M-631", "stage": "screen", "status": "FROZEN_PRE_COLLECTION",
        "seed_range": [20270788, 20270792], "games_per_arm": 5,
        "combined_deadline_seconds": 7200, "macondo_helper_timeout_seconds": 12,
        "git_head": git_head, "worktree_dirty": True, "python_executable": sys.executable,
        "python": sys.version, "platform": platform.platform(), "rustc": rustc,
        "packages": packages, "arms": {"A_spread": "spread", "B_margin_cvar25": "margin_cvar25"},
        "frozen_files": entries,
    }
    target.write_text(json.dumps(frozen, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": frozen["status"], "freeze_sha256": digest(target),
                      "frozen_files": len(entries)}, indent=2))


if __name__ == "__main__":
    main()
