"""Freeze M626 objective arms, runner, court, and runtime before collection."""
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
    "ai-vault-scrabble/AI_Vault/experiments/M-626_empirical_win_objective_preregistration.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-626_source_audit.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-625_post_disposition_research_slate.md",
    "docs/spec/RESEARCH-DIVERSITY-POLICY.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-623_empirical_win_objective_preregistration.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-623_empirical_win_objective_results.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-623_decision.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-616_empirical_win_objective_preregistration.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-616_empirical_win_objective_results.md",
    "docs/plan/benchmark-seeds.md",
    "mitsake/scripts/m626_collect_objective_panel.py",
    "mitsake/scripts/m626_analyze_objective_panel.py",
    "mitsake/scripts/m626_freeze_inputs.py",
    "mitsake/scripts/ex043_macondo_panel.py",
    "mitsake/scrabble_engine/benchmark_seeds.py",
    "mitsake/scrabble_engine/macondo_match.py",
    "mitsake/scrabble_engine/macondo_client.py",
    "mitsake/scrabble_engine/macondo_opponents.py",
    "mitsake/scrabble_engine/native_bridge.py",
    "mitsake/scrabble_native/src/lib.rs",
    "mitsake/scrabble_native/src/search.rs",
    "mitsake/lexicons/nwl23.txt",
]
EXTERNAL = [
    ".tools/macondo-v0.13.9/macondo.exe",
    ".tools/macondo-cgp-bot-v0.13.9-cgo-1p2.exe",
    ".tools/onnxruntime-v1.29.1/onnxruntime-win-x64-1.29.1/lib/onnxruntime.dll",
]


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    target = EXP / "M-626_implementation_freeze.json"
    if target.exists():
        raise SystemExit("refusing to overwrite M626 freeze")
    spec = importlib.util.find_spec("scrabble_native")
    if spec is None or not spec.origin:
        raise SystemExit("native extension is not importable")
    paths = [ROOT / rel for rel in FILES + EXTERNAL]
    extension = Path(spec.origin)
    paths.append(extension)
    missing = [str(p) for p in paths if not p.is_file()]
    if missing:
        raise SystemExit(f"missing frozen input(s): {missing}")
    entries = [
        {"path": str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p),
         "sha256": digest(p), "bytes": p.stat().st_size}
        for p in paths
    ]
    entries[-1]["kind"] = "installed_release_extension"
    git_head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT,
                              capture_output=True, text=True, check=True).stdout.strip()
    rustc = subprocess.run(["rustc", "--version"], capture_output=True,
                           text=True, check=True).stdout.strip()
    packages = {}
    for name in ("numpy", "scipy", "maturin", "pyo3"):
        try:
            packages[name] = importlib.metadata.version(name)
        except importlib.metadata.PackageNotFoundError:
            packages[name] = None
    result = {
        "experiment_id": "M-626",
        "status": "FROZEN_PRE_PANEL",
        "frozen_at_local_date": "2026-11-14",
        "git_head": git_head,
        "worktree_dirty": True,
        "python_executable": sys.executable,
        "python": sys.version,
        "platform": platform.platform(),
        "rustc": rustc,
        "packages": packages,
        "seed_range": [20270573, 20270672],
        "arms": {"A": "spread", "B": "empirical_win_prob"},
        "frozen_files": entries,
    }
    target.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": result["status"], "freeze_sha256": digest(target),
                      "frozen_files": len(entries)}, indent=2))


if __name__ == "__main__":
    main()
