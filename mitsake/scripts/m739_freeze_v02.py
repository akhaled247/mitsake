"""Versioned M739 freeze after a no-seed native-extension path preflight fix."""
from __future__ import annotations

import hashlib
import importlib.util
import json
import platform
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ENGINE = ROOT / "mitsake"
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
PYTHON = ENGINE / ".venv" / "Scripts" / "python.exe"
OUT = EXP / "M-739_implementation_freeze_v02.json"
SOURCES = (
    "mitsake/scrabble_engine/m739_conditional_reply.py",
    "mitsake/scrabble_engine/m739_offline.py",
    "mitsake/scripts/m739_tier2_synthetic.py",
    "mitsake/scripts/m739_validate_tier1.py",
    "mitsake/scripts/m739_validate_tier1_retry1.py",
    "mitsake/scripts/m739_freeze.py",
    "mitsake/scripts/m739_freeze_v02.py",
    "mitsake/scripts/m739_reserve.py",
    "mitsake/scripts/m739_collect.py",
    "mitsake/scripts/m739_score.py",
    "mitsake/tests/test_m739_conditional_reply.py",
    "mitsake/scripts/ex043_macondo_panel.py",
    "mitsake/scrabble_engine/macondo_match.py",
    "ai-vault-scrabble/AI_Vault/experiments/M-739_cross_fitted_conditional_reply_preregistration.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-739_preregistration_amendment01_synthetic_oracle.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-739_preregistration_amendment02_game_weighting.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-739_preregistration_amendment03_bootstrap.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-739_preregistration_amendment04_calibration.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-739_preregistration_amendment05_seed_frames.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-739_preregistration_amendment06_tier1_output.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-739_preregistration_amendment07_extension_path.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-739_external_research_transfer.md",
    "docs/spec/RESEARCH-DIVERSITY-POLICY.md",
)
BINARIES = {
    "macondo": ROOT / ".tools/macondo-v0.13.9/macondo.exe",
    "macondo_cgp_bot": ROOT / ".tools/macondo-cgp-bot-v0.13.9-cgo-1p2.exe",
    "onnxruntime": ROOT / ".tools/onnxruntime-v1.29.1/onnxruntime-win-x64-1.29.1/lib/onnxruntime.dll",
    "macondo_nwl23_kwg": ROOT / ".tools/macondo-v0.13.9/data/lexica/gaddag/NWL23.kwg",
    "macondo_nwl23_klv2": ROOT / ".tools/macondo-v0.13.9/data/lexica/gaddag/NWL23.klv2",
    "mitsake_nwl23_text": ENGINE / "lexicons/nwl23.txt",
}
STAGE_SEEDS = {
    "development": {"macondo-hasty": [20297000, 20297019], "macondo-simming": [20297020, 20297039]},
    "confirmation": {"macondo-hasty": [20297040, 20297059], "macondo-simming": [20297060, 20297079]},
}


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    if Path(sys.executable).resolve() != PYTHON.resolve() or OUT.exists():
        raise SystemExit("wrong interpreter or versioned freeze already exists")
    tier1 = EXP / "M-739_tier1_results_retry1.json"
    tier2 = EXP / "M-739_tier2_synthetic_results_v03.json"
    old_freeze_path = EXP / "M-739_implementation_freeze.json"
    old_freeze = json.loads(old_freeze_path.read_text(encoding="utf-8"))
    if json.loads(tier1.read_text(encoding="utf-8")).get("status") != "PASS":
        raise SystemExit("Tier1 retry did not pass")
    if json.loads(tier2.read_text(encoding="utf-8")).get("overall_gate_pass") is not True:
        raise SystemExit("Tier2 rerun did not pass")
    if old_freeze.get("status") != "FROZEN_PRE_COLLECTION":
        raise SystemExit("superseded source freeze missing")
    for path in BINARIES.values():
        if not path.is_file():
            raise SystemExit(f"pinned input missing: {path}")
    import numpy
    import scrabble_native

    del scrabble_native
    spec = importlib.util.find_spec("scrabble_native.scrabble_native")
    extension = str(Path(spec.origin).resolve()) if spec and spec.origin else None
    if not extension or not Path(extension).is_file():
        raise SystemExit("compiled extension not found")
    sources = {rel: sha(ROOT / rel) for rel in SOURCES}
    binaries = {str(path.relative_to(ROOT)): sha(path) for path in BINARIES.values()}
    binaries[extension] = sha(Path(extension))
    record = {
        "experiment": "M739", "version": 2, "status": "FROZEN_PRE_COLLECTION",
        "supersedes_freeze_sha256": sha(old_freeze_path),
        "preflight_failure": "package __file__ was compared instead of compiled submodule path; no child/seed/output",
        "tier1_result_sha256": sha(tier1), "tier2_result_sha256": sha(tier2),
        "source_sha256": sources, "binary_sha256": binaries,
        "native_extension_path": extension, "native_extension_sha256": sha(Path(extension)),
        "native_exports_verified": [], "nwl23_text_sha256": sha(ENGINE / "lexicons/nwl23.txt"),
        "python_executable": str(PYTHON.resolve()), "python_version": sys.version,
        "numpy_version": numpy.__version__, "platform": platform.platform(),
        "git_head": subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT,
                                    capture_output=True, text=True, check=True).stdout.strip(),
        "git_worktree_was_dirty": True,
        "opponent_version": "v0.13.9+NWL23.kwg+cgp-bot", "lexicon": "NWL23",
        "stage_seeds": STAGE_SEEDS, "games_per_profile_per_stage": 20,
        "wall_cap_seconds_per_stage": 3600,
        "seed_reservation_status": {"development": "reserved; amendment required", "confirmation": "sealed"},
        "panel_args": [
            "--games", "20", "--search-trials", "8", "--search-candidates", "12",
            "--search-rollout-depth", "2", "--search-rollout-depth-ms-cap", "1200",
            "--search-candidate-pool", "equity_score_union", "--search-reply-eval", "max_score",
            "--search-rollout-utility", "legacy", "--search-warmup-native",
            "--include-macondo-rack-in-turns",
        ],
        "reproduction_commands": [
            f'"{PYTHON}" scripts/m739_collect.py development',
            f'"{PYTHON}" scripts/m739_score.py development',
            f'"{PYTHON}" scripts/m739_collect.py confirmation (only after development PASS)',
            f'"{PYTHON}" scripts/m739_score.py confirmation',
        ],
    }
    record["freeze_sha256"] = hashlib.sha256(
        json.dumps(record, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    with OUT.open("x", encoding="utf-8", newline="\n") as stream:
        stream.write(json.dumps(record, sort_keys=True, indent=2) + "\n")
    print(json.dumps({"status": record["status"], "freeze_sha256": record["freeze_sha256"],
                      "sources": len(sources), "binaries": len(binaries)}, indent=2))


if __name__ == "__main__":
    main()
