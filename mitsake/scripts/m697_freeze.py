"""Freeze M697 implementation, local cohort, model and runtime before seeds."""
from __future__ import annotations

import hashlib
import importlib.util
import json
import platform
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ENGINE = ROOT / "mitsake"
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
PYTHON = ENGINE / ".venv" / "Scripts" / "python.exe"
FREEZE = EXP / "M-697_retry3_implementation_freeze.json"
SOURCES = (
    "scripts/m697_freeze.py",
    "scripts/m697_collect_states.py",
    "scripts/m697_generate_observations.py",
    "scripts/m697_predict.py",
    "scripts/m697_score.py",
    "scripts/m697_support_contraction_fixture.py",
    "scripts/m697_multi_temperature_fixture.py",
    "scrabble_engine/joint_policy_belief.py",
    "scrabble_engine/profile_rack_inference.py",
    "scrabble_engine/agents.py",
    "scrabble_engine/game.py",
    "scrabble_engine/moves.py",
    "scrabble_engine/evaluate.py",
    "scrabble_engine/native_bridge.py",
    "scrabble_native/src/lib.rs",
    "scrabble_engine/board.py",
    "scrabble_engine/tiles.py",
    "tests/test_m697_joint_policy_belief.py",
    "scrabble_native/Cargo.toml",
    "scrabble_native/Cargo.lock",
    "pyproject.toml",
)
EXPERIMENT_FILES = (
    "M-697_profile_conditioned_rack_posterior_preregistration.md",
    "M-697_preregistration_amendment_01_policy_support.md",
    "M-697_preregistration_amendment_02_seed_map.md",
    "M-697_preregistration_amendment_03_phase_quotas.md",
    "M-697_preregistration_amendment_04_selection_support.md",
    "M-697_preregistration_amendment_05_retry_seed_map.md",
    "M-697_preregistration_amendment_06_exact_support_contraction.md",
    "M-697_preregistration_amendment_07_fixture_timing_status.md",
    "M-697_preregistration_amendment_08_multi_temperature_kernel.md",
    "M-697_attempt0_collection_failure.md",
    "M-697_retry1_runtime_failure.md",
    "M-697_retry2_runtime_failure.md",
    "M-697_support_contraction_fixture_results.json",
    "M-697_multi_temperature_fixture_results.json",
    "M-697_tier1_results.json",
    "M-696_post_disposition_three_family_slate.md",
    "M-615_bayesian_reply_type_preregistration.md",
)


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def main() -> int:
    if Path(sys.executable).resolve() != PYTHON.resolve():
        raise SystemExit(f"run with {PYTHON}")
    if FREEZE.exists() or (EXP / "M-697_state_collection_manifest.json").exists():
        raise SystemExit("M697 implementation freeze must be created once before source-seed use")
    for path in (EXP / "M-697_public_states.jsonl", EXP / "M-697_hidden_rack_labels.jsonl",
                 EXP / "M-697_observation_manifest.json", EXP / "M-697_synthetic_observations.jsonl",
                 EXP / "M-697_development_synthetic_action_labels.jsonl",
                 EXP / "M-697_heldout_synthetic_action_labels.jsonl"):
        if path.exists():
            raise SystemExit(f"M697 data already exists before freeze: {path}")
    import numpy
    import scrabble_native
    from scrabble_engine.lexicon import default_lexicon_path
    from scrabble_engine.profile_rack_inference import native_equity_softmax_likelihoods

    native_spec = importlib.util.find_spec("scrabble_native.scrabble_native")
    native_path = Path(native_spec.origin).resolve() if native_spec and native_spec.origin else None
    lexicon_path = default_lexicon_path().resolve()
    required_exports = (
        "softmax_action_probabilities_shared_superrack", "sample_softmax_play",
    )
    missing = [name for name in required_exports if not hasattr(scrabble_native, name)]
    if missing or native_path is None:
        raise SystemExit(f"native runtime missing M697 exports: {missing}")
    frozen_files = []
    for relative in SOURCES:
        path = ENGINE / relative
        frozen_files.append({"path": str(path.relative_to(ROOT)), "sha256": sha256(path),
                             "bytes": path.stat().st_size})
    for name in EXPERIMENT_FILES:
        path = EXP / name
        frozen_files.append({"path": str(path.relative_to(ROOT)), "sha256": sha256(path),
                             "bytes": path.stat().st_size})
    for path in (native_path, lexicon_path, PYTHON.resolve()):
        frozen_files.append({"path": str(path), "sha256": sha256(path), "bytes": path.stat().st_size})
    source_frame = {
        "development": [6976001, 6976500],
        "heldout": [6977001, 6977500],
    }
    quotas = {"development": {"bag_1": 13, "bag_2": 13, "bag_3": 14},
              "heldout": {"bag_1": 20, "bag_2": 20, "bag_3": 20}}
    record = {
        "experiment_id": "M-697", "status": "FROZEN_PRE_COLLECTION",
        "frozen_at_local": "2026-11-17", "python_executable": str(PYTHON.resolve()),
        "python_version": sys.version, "platform": platform.platform(),
        "numpy_version": numpy.__version__, "native_extension": str(native_path),
        "native_exports_verified": list(required_exports),
        "lexicon": "NWL23", "lexicon_path": str(lexicon_path),
        "policy_types": {"equity_t4": 4.0, "equity_t8": 8.0},
        "style_prior": [0.5, 0.5], "source_seed_frames": source_frame,
        "state_quotas": quotas, "source_seeds_per_split_max": 500,
        "candidate_legal_plays_min": 1, "bag_counts": [1, 2, 3],
        "runtime_caps_ms": {"hard_max": 2000, "fractional_max": 1200, "fraction": 0.90},
        "bootstrap_replicates": 20000, "bootstrap_seed": 69720261117,
        "frozen_files": frozen_files,
    }
    record["aggregate_sha256"] = hashlib.sha256("\n".join(
        f"{item['path']} {item['sha256']}" for item in frozen_files
    ).encode("utf-8")).hexdigest()
    FREEZE.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(record, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
