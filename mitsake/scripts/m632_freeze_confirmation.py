"""Freeze M632's independent confirmation, including the qualifying development map."""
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
REQUIRED_EXPORTS = ("last_depth2_root_movegen_ms", "last_depth2_cvar_diagnostics")
FILES = [
    "docs/spec/RESEARCH-DIVERSITY-POLICY.md",
    "docs/plan/benchmark-seeds.md",
    "tasks/todo.md",
    "ai-vault-scrabble/AI_Vault/AGENT_CURRENT.md",
    "ai-vault-scrabble/AI_Vault/EXPERIMENT_REGISTRY.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-631_post_disposition_research_slate.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-631_confirmation_runtime_failure.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-632_phase_conditioned_choice_preregistration.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-632_development_results.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-632_development_integrity_audit.json",
    "ai-vault-scrabble/AI_Vault/experiments/M-632_development_analysis.json",
    "ai-vault-scrabble/AI_Vault/experiments/M-632_development_support_diagnostic.json",
    "ai-vault-scrabble/AI_Vault/experiments/M-632_development_freeze.json",
    "ai-vault-scrabble/AI_Vault/experiments/M-632_development_collection_manifest.json",
    "ai-vault-scrabble/AI_Vault/experiments/bench-external/M-632_development_20270803_40games.json",
    "ai-vault-scrabble/AI_Vault/experiments/bench-external/M-632_development_20270803_40games_turns.jsonl",
    "mitsake/scripts/ex043_macondo_panel.py",
    "mitsake/scripts/run_bench_external.py",
    "mitsake/scripts/m632_freeze.py",
    "mitsake/scripts/m632_collect.py",
    "mitsake/scripts/m632_score_phase_policy.py",
    "mitsake/scripts/m632_support_diagnostic.py",
    "mitsake/scripts/m632_freeze_confirmation.py",
    "mitsake/scripts/m632_collect_confirmation.py",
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
        raise SystemExit("cannot resolve imported native binary extension")
    extension = Path(extension_spec.origin).resolve()
    target = EXP / "M-632_confirmation_freeze.json"
    if target.exists():
        raise SystemExit("refusing to overwrite M-632_confirmation_freeze.json")

    audit_path = EXP / "M-632_development_integrity_audit.json"
    analysis_path = EXP / "M-632_development_analysis.json"
    dev_manifest_path = EXP / "M-632_development_collection_manifest.json"
    dev_audit = json.loads(audit_path.read_text(encoding="utf-8"))
    dev_analysis = json.loads(analysis_path.read_text(encoding="utf-8"))
    dev_manifest = json.loads(dev_manifest_path.read_text(encoding="utf-8"))
    if (dev_audit.get("status") != "PASS" or dev_analysis.get("status") != "PASS_VALIDATION_ADVANCE"
            or dev_manifest.get("status") != "COMPLETE"):
        raise SystemExit("M632 development validation and integrity gates did not pass")
    if dev_audit.get("analysis_sha256") != digest(analysis_path):
        raise SystemExit("development analysis differs from its integrity audit")
    if dev_audit.get("development_freeze_sha256") != digest(EXP / "M-632_development_freeze.json"):
        raise SystemExit("development freeze differs from its integrity audit")
    if dev_audit.get("panel_sha256") != dev_analysis.get("panel_sha256") or dev_audit.get("turns_sha256") != dev_analysis.get("turns_sha256"):
        raise SystemExit("development analysis does not bind to audited panel/turn hashes")
    selected = dev_analysis.get("selected_temperatures", {})
    if selected != {"bag_count_before_ge_10": 6, "bag_count_before_lt_10": 4}:
        raise SystemExit(f"unexpected selected phase map: {selected}")
    names = FILES + BINARIES
    missing = [name for name in names if not (ROOT / name).is_file()]
    if missing:
        raise SystemExit(f"missing frozen confirmation inputs: {missing}")
    entries = [{"path": name, "sha256": digest(ROOT / name), "bytes": (ROOT / name).stat().st_size}
               for name in names]
    entries.append({"path": str(extension), "sha256": digest(extension),
                    "bytes": extension.stat().st_size, "kind": "imported_native_extension"})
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
        "experiment_id": "M-632", "stage": "confirmation", "status": "FROZEN_PRE_COLLECTION",
        "seed_range": [20270843, 20270862], "games": 20, "deadline_seconds": 3600,
        "macondo_helper_timeout_seconds": 12,
        "frozen_temperatures": selected,
        "development_analysis_sha256": digest(analysis_path),
        "development_integrity_audit_sha256": digest(audit_path),
        "development_freeze_sha256": digest(EXP / "M-632_development_freeze.json"),
        "python_executable": str(Path(sys.executable).resolve()), "python": sys.version,
        "platform": platform.platform(), "rustc": rustc, "packages": packages,
        "native_extension": str(extension), "required_native_exports": list(REQUIRED_EXPORTS),
        "git_head": git_head, "worktree_dirty": True, "frozen_files": entries,
    }
    target.write_text(json.dumps(frozen, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": frozen["status"], "freeze_sha256": digest(target),
                      "frozen_files": len(entries), "python": frozen["python_executable"],
                      "temperatures": selected}, indent=2))


if __name__ == "__main__":
    main()
