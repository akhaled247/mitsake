"""Freeze M701 native cost telemetry and one-shot local collection inputs."""
from __future__ import annotations

import hashlib
import json
import platform
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ENGINE = ROOT / "mitsake"
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
OUT = EXP / "M-701_retry1_implementation_freeze.json"
SOURCES = (
    "mitsake/scrabble_engine/agents.py",
    "mitsake/scrabble_engine/board.py",
    "mitsake/scrabble_engine/evaluate.py",
    "mitsake/scrabble_engine/game.py",
    "mitsake/scrabble_engine/lexicon.py",
    "mitsake/scrabble_engine/moves.py",
    "mitsake/scrabble_engine/native_bridge.py",
    "mitsake/scrabble_engine/rules.py",
    "mitsake/scrabble_engine/search_sampling.py",
    "mitsake/scrabble_engine/search_stats.py",
    "mitsake/scrabble_engine/tiles.py",
    "mitsake/scrabble_native/Cargo.toml",
    "mitsake/scrabble_native/src/lib.rs",
    "mitsake/scrabble_native/src/search.rs",
    "mitsake/scrabble_native/src/score.rs",
    "mitsake/scripts/m701_collect_costs.py",
    "mitsake/scripts/m701_freeze.py",
    "mitsake/scripts/m701_freeze_retry1.py",
    "mitsake/scripts/m701_validate_retry1.py",
    "mitsake/tests/test_m701_collector.py",
    "ai-vault-scrabble/AI_Vault/experiments/M-701_preregistration_amendment_01_collector-identity-repair.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-701_retry1_tier1_results.json",
    "mitsake/scripts/m701_validate_tier1.py",
    "mitsake/tests/test_m700_broad_root_support.py",
    "ai-vault-scrabble/AI_Vault/experiments/M-701_per-action_rollout-cost_predictability_preregistration.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-700_post_disposition_three_family_slate.md",
    "docs/spec/RESEARCH-DIVERSITY-POLICY.md",
)


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    if OUT.exists():
        raise FileExistsError(f"refusing to overwrite M701 freeze: {OUT}")
    sys.path.insert(0, str(ENGINE))
    import scrabble_native.scrabble_native as native
    from scrabble_engine.lexicon import default_lexicon_path

    tier1_path = EXP / "M-701_retry1_tier1_results.json"
    tier1 = json.loads(tier1_path.read_text(encoding="utf-8"))
    base_tier1_path = EXP / "M-701_tier1_results.json"
    base_tier1 = json.loads(base_tier1_path.read_text(encoding="utf-8"))
    native_path = Path(native.__file__).resolve()
    if tier1.get("status") != "PASS" or tier1.get("focused_test_count") != 6:
        raise SystemExit("M701 Tier 1 artifact absent or failed")
    if base_tier1.get("status") != "PASS" or base_tier1.get("focused_test_count") != 4:
        raise SystemExit("M701 original native parity artifact absent or failed")
    if base_tier1.get("native_extension_sha256") != sha(native_path):
        raise SystemExit("loaded native extension differs from original tested binary")
    files = [{"path": relative, "bytes": (ROOT / relative).stat().st_size,
              "sha256": sha(ROOT / relative)} for relative in SOURCES]
    lexicon_path = Path(default_lexicon_path()).resolve()
    rustc = subprocess.run(["rustc", "--version"], check=True, capture_output=True,
                           text=True, timeout=15).stdout.strip()
    git = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, check=True,
                         capture_output=True, text=True, timeout=15).stdout.strip()
    payload = {
        "experiment": "M701", "status": "FROZEN_BEFORE_LOCAL_SEED_USE",
        "created_date": "2026-11-17", "source_files": files,
        "tier1_results_sha256": sha(tier1_path),
        "native_extension_path": str(native_path), "native_extension_sha256": sha(native_path),
        "lexicon_path": str(lexicon_path), "lexicon_sha256": sha(lexicon_path),
        "python_executable": sys.executable, "python_version": sys.version,
        "platform": platform.platform(), "rustc_version": rustc,
        "git_head": git, "git_worktree_was_dirty": True,
        "native_binary_identity_source": str(base_tier1_path.relative_to(ROOT)),
        "retry_tier1_result_sha256": sha(tier1_path),
        "seed_frame": {"local_randomagent_games": [7010301, 7010320]},
        "agent_config": {
            "engine": "rust", "lexicon": "NWL23", "candidate_pool": "equity4_score4_fill8",
            "candidates": 8, "trials_per_candidate": 8, "rollout_depth": 2,
            "reply_eval": "max_score", "pair_trial_samples": True,
            "rollout_depth_ms_cap": 6000.0,
        },
        "metrics_split": "first four versus final four per candidate; roots are bootstrap clusters",
        "private_racks_serialized": False,
        "reproduction_command": [sys.executable, "scripts/m701_collect_costs.py", "scripts/m701_validate_retry1.py"],
    }
    payload["freeze_sha256"] = hashlib.sha256(
        json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    OUT.write_text(json.dumps(payload, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(payload, indent=2))


if __name__ == "__main__":
    main()
