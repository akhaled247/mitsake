"""Freeze a fresh, venv-bound M712 confirmation before any seed is invoked."""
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
EXPECTED_PYTHON = (ROOT / "mitsake" / ".venv" / "Scripts" / "python.exe").resolve()
sys.path.insert(0, str(ROOT / "mitsake"))
from scrabble_engine.benchmark_seeds import validate_panel_seeds
FILES = [
    "docs/spec/RESEARCH-DIVERSITY-POLICY.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-711_disposition.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-711_post_disposition_three_family_slate.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-712_margin_tail_utility_fresh_confirmation_preregistration.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-631_margin_tail_utility_feasibility_preregistration.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-631_screen_results.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-631_screen_analysis.json",
    "ai-vault-scrabble/AI_Vault/experiments/M-631_confirmation_runtime_failure.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-631_screen_freeze.json",
    "ai-vault-scrabble/AI_Vault/experiments/M-630_score_margin_tail_utility_preregistration.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-630_activation_gate_amendment.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-712_preregistration_amendment_fresh_runtime.md",
    "docs/plan/benchmark-seeds.md",
    "mitsake/scripts/ex043_macondo_panel.py",
    "mitsake/scripts/run_bench_external.py",
    "mitsake/scripts/m630_analyze_margin_cvar_panel.py",
    "mitsake/scripts/m631_freeze_screen.py",
    "mitsake/scripts/m631_collect_screen.py",
    "mitsake/scripts/m631_analyze_screen.py",
    "mitsake/scripts/m712_freeze_confirmation.py",
    "mitsake/scripts/m712_collect_confirmation.py",
    "mitsake/scripts/m712_analyze_confirmation.py",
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
    target = EXP / "M-712_confirmation_freeze.json"
    if target.exists():
        raise SystemExit("refusing to overwrite M-712_confirmation_freeze.json")
    if Path(sys.executable).resolve() != EXPECTED_PYTHON:
        raise SystemExit(f"wrong interpreter: expected {EXPECTED_PYTHON}, got {sys.executable}")
    import scrabble_native
    spec = importlib.util.find_spec("scrabble_native.scrabble_native")
    if spec is None or not spec.origin:
        raise SystemExit("the compiled scrabble_native extension is not importable from the frozen interpreter")

    required = ("last_depth2_root_movegen_ms", "last_depth2_cvar_diagnostics")
    missing_exports = [name for name in required if not hasattr(scrabble_native, name)]
    if missing_exports:
        raise SystemExit(f"native extension lacks required M631 exports: {missing_exports}")
    extension = Path(spec.origin).resolve()
    if EXPECTED_PYTHON.parent.parent not in extension.parents:
        raise SystemExit(f"native extension is outside the repository venv: {extension}")
    seed_error = validate_panel_seeds(20296618, 10)
    if seed_error:
        raise SystemExit(seed_error)

    screen_result_path = EXP / "M-631_screen_analysis.json"
    screen_manifest_path = EXP / "M-631_screen_collection_manifest.json"
    screen = json.loads(screen_result_path.read_text(encoding="utf-8"))
    manifest = json.loads(screen_manifest_path.read_text(encoding="utf-8"))
    if screen.get("status") != "PASS_SCREEN_CONTINUE" or screen.get("integrity") != "PASS":
        raise SystemExit("the frozen M631 screen did not authorize confirmation")
    if manifest.get("status") != "COMPLETE" or len(manifest.get("arms", [])) != 2:
        raise SystemExit("the M631 screen collection is incomplete")
    if not (screen_result_path.parent / "M-631_confirmation_runtime_failure.md").is_file():
        raise SystemExit("runtime failure disposition is required")

    names = FILES + BINARIES + [
        "ai-vault-scrabble/AI_Vault/experiments/M-631_screen_collection_manifest.json",
    ]
    for arm in manifest["arms"]:
        names.extend(arm[k] for k in ("panel", "turns", "log"))
        for path_key, hash_key in (("panel", "panel_sha256"),
                                   ("turns", "turns_sha256"), ("log", "log_sha256")):
            artifact = ROOT / arm[path_key]
            if not artifact.is_file() or digest(artifact) != arm[hash_key]:
                raise SystemExit(f"M631 screen artifact hash mismatch: {arm['arm']}:{path_key}")
    missing = [name for name in names if not (ROOT / name).is_file()]
    if missing:
        raise SystemExit(f"missing frozen input(s): {missing}")

    entries = [{"path": name, "sha256": digest(ROOT / name),
                "bytes": (ROOT / name).stat().st_size} for name in names]
    entries.append({"path": str(extension), "sha256": digest(extension),
                    "bytes": extension.stat().st_size, "kind": "loaded_venv_release_extension"})
    packages = {}
    for name in ("numpy", "scipy", "maturin", "pyo3"):
        try:
            packages[name] = importlib.metadata.version(name)
        except importlib.metadata.PackageNotFoundError:
            packages[name] = None
    rustc = subprocess.run(["rustc", "--version"], capture_output=True,
                           text=True, check=True).stdout.strip()
    git_head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT,
                              capture_output=True, text=True, check=True).stdout.strip()
    frozen = {
        "experiment_id": "M-712", "stage": "fresh_confirmation",
        "status": "FROZEN_PRE_COLLECTION", "seed_range": [20296618, 20296627],
        "games_per_arm": 10, "combined_deadline_seconds": 14400,
        "macondo_helper_timeout_seconds": 12,
        "prior_screen_analysis_sha256": digest(screen_result_path),
        "prior_screen_manifest_sha256": digest(screen_manifest_path),
        "git_head": git_head, "worktree_dirty": True,
        "python_executable": str(EXPECTED_PYTHON), "python": sys.version,
        "platform": platform.platform(), "rustc": rustc, "packages": packages,
        "arms": {"A_spread": "spread", "B_margin_cvar25": "margin_cvar25"},
        "required_native_exports": list(required), "loaded_extension": str(extension),
        "frozen_files": entries,
    }
    target.write_text(json.dumps(frozen, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": frozen["status"], "freeze_sha256": digest(target),
                      "frozen_files": len(entries), "python": str(EXPECTED_PYTHON),
                      "extension": str(extension), "exports": required}, indent=2))


if __name__ == "__main__":
    main()
