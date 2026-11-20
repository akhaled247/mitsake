"""Freeze M739 code/runtime/inputs after Tier 1/2, before seed reservation."""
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
OUT = EXP / "M-739_implementation_freeze.json"
SOURCES = (
    "mitsake/scrabble_engine/m739_conditional_reply.py",
    "mitsake/scrabble_engine/m739_offline.py",
    "mitsake/scripts/m739_tier2_synthetic.py",
    "mitsake/scripts/m739_validate_tier1.py",
    "mitsake/scripts/m739_validate_tier1_retry1.py",
    "mitsake/scripts/m739_freeze.py",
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
    if Path(sys.executable).resolve() != PYTHON.resolve():
        raise SystemExit(f"run with {PYTHON}")
    if OUT.exists():
        raise FileExistsError("M739 source freeze already exists")
    tier1_path = EXP / "M-739_tier1_results_retry1.json"
    tier2_path = EXP / "M-739_tier2_synthetic_results_v02.json"
    tier1, tier2 = json.loads(tier1_path.read_text(encoding="utf-8")), json.loads(tier2_path.read_text(encoding="utf-8"))
    if tier1.get("status") != "PASS" or tier1.get("focused_test_count") != 9:
        raise SystemExit("M739 Tier1 gate failed or test-count contract mismatch")
    if tier2.get("overall_gate_pass") is not True:
        raise SystemExit("M739 Tier2 synthetic gate failed")
    for path in BINARIES.values():
        if not path.is_file():
            raise SystemExit(f"required pinned input missing: {path}")
    import numpy
    import scrabble_native

    spec = importlib.util.find_spec("scrabble_native.scrabble_native")
    extension = str(Path(spec.origin).resolve()) if spec and spec.origin else None
    if not extension or not Path(extension).is_file():
        raise SystemExit("loaded native extension is unavailable")
    source_hashes = {rel: sha(ROOT / rel) for rel in SOURCES}
    binary_hashes = {str(path.relative_to(ROOT)): sha(path) for path in BINARIES.values()}
    binary_hashes[extension] = sha(Path(extension))
    record = {
        "experiment": "M739", "status": "FROZEN_PRE_COLLECTION",
        "tier1_result_sha256": sha(tier1_path),
        "tier2_result_sha256": sha(tier2_path),
        "preregistration_amendments": [
            "synthetic_oracle", "game_weighting", "bootstrap", "calibration", "seed_frames",
        ],
        "source_sha256": source_hashes,
        "binary_sha256": binary_hashes,
        "native_extension_path": extension,
        "native_extension_sha256": sha(Path(extension)),
        "native_exports_verified": [],
        "nwl23_text_sha256": sha(ENGINE / "lexicons/nwl23.txt"),
        "python_executable": str(PYTHON.resolve()),
        "python_version": sys.version,
        "numpy_version": numpy.__version__,
        "platform": platform.platform(),
        "git_head": subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT,
                                    capture_output=True, text=True, check=True).stdout.strip(),
        "git_worktree_was_dirty": True,
        "opponent_version": "v0.13.9+NWL23.kwg+cgp-bot",
        "lexicon": "NWL23",
        "stage_seeds": STAGE_SEEDS,
        "games_per_profile_per_stage": 20,
        "panel_args": [
            "--games", "20", "--search-trials", "8", "--search-candidates", "12",
            "--search-rollout-depth", "2", "--search-rollout-depth-ms-cap", "1200",
            "--search-candidate-pool", "equity_score_union", "--search-reply-eval", "max_score",
            "--search-rollout-utility", "legacy", "--search-warmup-native",
            "--include-macondo-rack-in-turns",
        ],
        "wall_cap_seconds_per_stage": 3600,
        "seed_reservation_status": {"development": "awaiting explicit reservation", "confirmation": "sealed pending development gate"},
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
                      "source_count": len(source_hashes), "binary_count": len(binary_hashes)}, indent=2))


if __name__ == "__main__":
    main()
