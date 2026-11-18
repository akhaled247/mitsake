"""Freeze M631 confirmation inputs and the completed qualifying screen."""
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
    "ai-vault-scrabble/AI_Vault/experiments/M-631_screen_results.md",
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
    "mitsake/scripts/m631_freeze_confirmation.py",
    "mitsake/scripts/m631_collect_confirmation.py",
    "mitsake/scripts/m631_analyze_confirmation.py",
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
    target = EXP / "M-631_confirmation_freeze.json"
    if target.exists():
        raise SystemExit("refusing to overwrite M-631_confirmation_freeze.json")
    screen_result_path = EXP / "M-631_screen_analysis.json"
    screen_manifest_path = EXP / "M-631_screen_collection_manifest.json"
    screen_freeze_path = EXP / "M-631_screen_freeze.json"
    if not all(path.is_file() for path in (screen_result_path, screen_manifest_path, screen_freeze_path)):
        raise SystemExit("completed M631 screen artifacts are required")
    screen_result = json.loads(screen_result_path.read_text(encoding="utf-8"))
    screen_manifest = json.loads(screen_manifest_path.read_text(encoding="utf-8"))
    screen_freeze = json.loads(screen_freeze_path.read_text(encoding="utf-8"))
    if screen_result.get("status") != "PASS_SCREEN_CONTINUE" or screen_result.get("integrity") != "PASS":
        raise SystemExit("registered M631 screen continuation gates did not pass")
    if screen_manifest.get("status") != "COMPLETE" or len(screen_manifest.get("arms", [])) != 2:
        raise SystemExit("M631 screen manifest is incomplete")
    if (screen_result.get("freeze_sha256") != digest(screen_freeze_path)
            or screen_result.get("manifest_sha256") != digest(screen_manifest_path)):
        raise SystemExit("screen result does not bind to the preserved freeze and manifest")
    screen_artifacts = [
        "ai-vault-scrabble/AI_Vault/experiments/M-631_screen_freeze.json",
        "ai-vault-scrabble/AI_Vault/experiments/M-631_screen_collection_manifest.json",
        "ai-vault-scrabble/AI_Vault/experiments/M-631_screen_analysis.json",
    ]
    for arm in screen_manifest["arms"]:
        screen_artifacts.extend(arm[key] for key in ("panel", "turns", "log"))
        for path_key, hash_key in (("panel", "panel_sha256"), ("turns", "turns_sha256"), ("log", "log_sha256")):
            artifact = ROOT / arm[path_key]
            if not artifact.is_file() or digest(artifact) != arm[hash_key]:
                raise SystemExit(f"screen arm artifact hash mismatch: {arm['arm']}:{path_key}")
    names = FILES + BINARIES + screen_artifacts
    missing = [str(ROOT / name) for name in names if not (ROOT / name).is_file()]
    if missing:
        raise SystemExit(f"missing frozen input(s): {missing}")
    extension_spec = importlib.util.find_spec("scrabble_native")
    if extension_spec is None or not extension_spec.origin:
        raise SystemExit("scrabble_native extension is not importable")
    extension = Path(extension_spec.origin)
    entries = [{"path": name, "sha256": digest(ROOT / name), "bytes": (ROOT / name).stat().st_size}
               for name in names]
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
        "experiment_id": "M-631", "stage": "confirmation", "status": "FROZEN_PRE_COLLECTION",
        "seed_range": [20270793, 20270802], "games_per_arm": 10,
        "combined_deadline_seconds": 14400, "macondo_helper_timeout_seconds": 12,
        "screen_analysis_sha256": digest(screen_result_path),
        "screen_manifest_sha256": digest(screen_manifest_path),
        "git_head": git_head, "worktree_dirty": True, "python_executable": sys.executable,
        "python": sys.version, "platform": platform.platform(), "rustc": rustc,
        "packages": packages, "arms": {"A_spread": "spread", "B_margin_cvar25": "margin_cvar25"},
        "frozen_files": entries,
    }
    target.write_text(json.dumps(frozen, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": frozen["status"], "freeze_sha256": digest(target),
                      "frozen_files": len(entries), "screen_status": screen_result["status"]}, indent=2))


if __name__ == "__main__":
    main()
