"""Freeze M630 sources, runtime, and artifacts before each collection stage."""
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
BASE_FILES = [
    "ai-vault-scrabble/AI_Vault/experiments/M-630_score_margin_tail_utility_preregistration.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-630_tail_utility_prior_work_audit.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-630_activation_gate_amendment.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-630_reselection_after_EX262_audit.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-629_post_disposition_research_slate.md",
    "ai-vault-scrabble/AI_Vault/EXPERIMENT_REGISTRY.md",
    "ai-vault-scrabble/AI_Vault/AGENT_CURRENT.md",
    "docs/spec/RESEARCH-DIVERSITY-POLICY.md",
    "docs/plan/benchmark-seeds.md",
    "tasks/todo.md",
    "mitsake/scripts/ex043_macondo_panel.py",
    "mitsake/scripts/run_bench_external.py",
    "mitsake/scripts/m630_freeze_stage.py",
    "mitsake/scripts/m630_collect_margin_cvar_panel.py",
    "mitsake/scripts/m630_analyze_margin_cvar_panel.py",
    "mitsake/tests/test_m630_margin_conditioned_cvar.py",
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
EXTERNAL_FILES = [
    ".tools/macondo-v0.13.9/macondo.exe",
    ".tools/macondo-cgp-bot-v0.13.9-cgo-1p2.exe",
    ".tools/onnxruntime-v1.29.1/onnxruntime-win-x64-1.29.1/lib/onnxruntime.dll",
]
STAGES = {
    "screen": {
        "seeds": [20270773, 20270777],
        "games_per_arm": 5,
        "deadline_seconds": 2 * 60 * 60,
        "output": "M-630_screen_freeze.json",
    },
    "confirmation": {
        "seeds": [20270778, 20270787],
        "games_per_arm": 10,
        "deadline_seconds": 4 * 60 * 60,
        "output": "M-630_confirmation_freeze.json",
    },
}


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    if len(sys.argv) != 2 or sys.argv[1] not in STAGES:
        raise SystemExit("usage: m630_freeze_stage.py screen|confirmation")
    stage = sys.argv[1]
    config = STAGES[stage]
    target = EXP / config["output"]
    if target.exists():
        raise SystemExit(f"refusing to overwrite {target.name}")
    extra_files: list[str] = []
    if stage == "confirmation":
        analysis = EXP / "M-630_screen_analysis.json"
        manifest = EXP / "M-630_screen_collection_manifest.json"
        if not analysis.is_file() or not manifest.is_file():
            raise SystemExit("screen analysis and collection manifest are required")
        result = json.loads(analysis.read_text(encoding="utf-8"))
        if result.get("status") != "PASS_SCREEN_CONTINUE":
            raise SystemExit("confirmation requires every frozen screen gate to pass")
        if json.loads(manifest.read_text(encoding="utf-8")).get("status") != "COMPLETE":
            raise SystemExit("screen collection manifest is not complete")
        extra_files.extend(
            [
                "ai-vault-scrabble/AI_Vault/experiments/M-630_screen_freeze.json",
                "ai-vault-scrabble/AI_Vault/experiments/M-630_screen_analysis.json",
                "ai-vault-scrabble/AI_Vault/experiments/M-630_screen_collection_manifest.json",
            ]
        )
        screen_manifest = json.loads(manifest.read_text(encoding="utf-8"))
        for arm in screen_manifest.get("arms", []):
            extra_files.extend(arm[key] for key in ("panel", "turns", "log"))

    paths = [ROOT / relative for relative in BASE_FILES + EXTERNAL_FILES + extra_files]
    missing = [str(path) for path in paths if not path.is_file()]
    if missing:
        raise SystemExit(f"missing frozen input(s): {missing}")
    extension_spec = importlib.util.find_spec("scrabble_native")
    if extension_spec is None or not extension_spec.origin:
        raise SystemExit("scrabble_native extension is not importable")
    extension = Path(extension_spec.origin)
    entries = [
        {"path": relative, "sha256": digest(ROOT / relative), "bytes": (ROOT / relative).stat().st_size}
        for relative in BASE_FILES + EXTERNAL_FILES + extra_files
    ]
    entries.append(
        {"path": str(extension), "sha256": digest(extension), "bytes": extension.stat().st_size,
         "kind": "installed_release_extension"}
    )
    git_head = subprocess.run(
        ["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True, check=True
    ).stdout.strip()
    rustc = subprocess.run(["rustc", "--version"], capture_output=True, text=True, check=True).stdout.strip()
    packages = {}
    for name in ("numpy", "scipy", "maturin", "pyo3"):
        try:
            packages[name] = importlib.metadata.version(name)
        except importlib.metadata.PackageNotFoundError:
            packages[name] = None
    frozen = {
        "experiment_id": "M-630",
        "stage": stage,
        "status": "FROZEN_PRE_COLLECTION",
        "frozen_at_local_date": "2026-11-14",
        "seed_range": config["seeds"],
        "games_per_arm": config["games_per_arm"],
        "combined_deadline_seconds": config["deadline_seconds"],
        "git_head": git_head,
        "worktree_dirty": True,
        "python_executable": sys.executable,
        "python": sys.version,
        "platform": platform.platform(),
        "rustc": rustc,
        "packages": packages,
        "arms": {"A_spread": "spread", "B_margin_cvar25": "margin_cvar25"},
        "frozen_files": entries,
    }
    target.write_text(json.dumps(frozen, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": frozen["status"], "stage": stage,
                      "freeze_sha256": digest(target), "frozen_files": len(entries)}, indent=2))


if __name__ == "__main__":
    main()
