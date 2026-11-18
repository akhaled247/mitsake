"""Freeze M721 treatment, SearchAgent source policy, runtime, and evaluator."""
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
sys.path.insert(0, str(ROOT / "mitsake"))
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
OUT = EXP / "M-721_implementation_freeze.json"
PREREG = EXP / "M-721_pairwise_ranker_searchagent_transfer_preregistration.md"
TIER1 = EXP / "M-721_tier1_validation.json"
PROBE = EXP / "M-721_runtime_probe.json"
PAIR_MODEL = EXP / "M-719_model_freeze.json"
RIDGE_MODEL = EXP / "M-714_model_freeze.json"
CONFIG = {"backend": "rust", "candidates": 6, "trials": 4, "exact_endgame": True,
          "rollout_depth": 1, "rollout_utility": "legacy", "reply_eval": "max_score",
          "reject_score_sacrifice_override": True, "candidate_pool": "equity"}
INPUTS = [
    "docs/spec/RESEARCH-DIVERSITY-POLICY.md",
    "ai-vault-scrabble/AI_Vault/CHAMPION_REGISTRY.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-720_post_disposition_three-family_slate.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-721_pairwise_ranker_searchagent_transfer_preregistration.md",
    "mitsake/pyproject.toml",
    "mitsake/scripts/m310_candidate_audit.py",
    "mitsake/scripts/m721_tier1.py", "mitsake/scripts/m721_runtime_probe.py",
    "mitsake/scripts/m721_collect_roots.py", "mitsake/scripts/m721_run.py",
    "mitsake/scripts/m721_analyze.py", "mitsake/scripts/m721_freeze.py",
    "mitsake/scrabble_engine/m721_transfer.py", "mitsake/scrabble_engine/m719_pairwise_ranker.py",
    "mitsake/scrabble_engine/m714_value_distillation.py", "mitsake/scrabble_engine/native_bridge.py",
    "mitsake/scrabble_engine/game.py", "mitsake/scrabble_engine/board.py",
    "mitsake/scrabble_engine/moves.py", "mitsake/scrabble_engine/agents.py",
    "mitsake/scrabble_engine/evaluate.py", "mitsake/scrabble_engine/lexicon.py",
    "mitsake/scrabble_engine/tiles.py", "mitsake/scrabble_engine/benchmark_seeds.py",
    "mitsake/tests/test_m721_transfer.py", "mitsake/tests/test_m719_pairwise_ranker.py",
    "mitsake/scrabble_native/src/lib.rs", "mitsake/scrabble_native/src/search.rs",
    "mitsake/lexicons/nwl23.txt", "mitsake/lexicons/NWL23_ATTRIBUTION.txt",
]


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def file_sha(path: Path) -> str:
    return sha(path.read_bytes())


def canonical_sha(value: dict) -> str:
    return sha(json.dumps(value, sort_keys=True, separators=(",", ":")).encode())


def main() -> None:
    if OUT.exists():
        raise SystemExit("refusing to overwrite M721 implementation freeze")
    expected_python = (ROOT / "mitsake" / ".venv" / "Scripts" / "python.exe").resolve()
    if Path(sys.executable).resolve() != expected_python:
        raise SystemExit(f"M721 freeze requires {expected_python}")
    tier = json.loads(TIER1.read_text(encoding="utf-8")); tb = dict(tier)
    tier_hash = tb.pop("tier1_sha256", None)
    probe = json.loads(PROBE.read_text(encoding="utf-8")); pb = dict(probe)
    probe_hash = pb.pop("probe_sha256", None)
    if (tier.get("status") != "MODEL_SCHEMA_PASS_REAL_FIXTURE_PENDING"
            or tier_hash != canonical_sha(tb)
            or probe.get("status") != "PASS" or probe_hash != canonical_sha(pb)):
        raise SystemExit("M721 Tier1/runtime artifact missing or checksum invalid")
    if (probe.get("calls") != 1536 or probe.get("root_seconds", 9999) > 180
            or probe.get("fixture_scan_seconds", 99999) > 600
            or probe.get("peak_worker_rss_bytes", 999999999) > 512 * 1024 * 1024
            or probe.get("pairwise_inference_ms", 999999) > 100
            or probe.get("result_shell_bytes", 0) <= 0
            or not probe.get("python_native_top12_parity")
            or not probe.get("finite_reference_values") or not probe.get("board_immutable")
            or probe.get("numeric_values_persisted") is not False):
        raise SystemExit("M721 seed-free runtime/serialization feasibility gates failed")
    pair = json.loads(PAIR_MODEL.read_text(encoding="utf-8")); pbody = dict(pair)
    pair_sha = pbody.pop("model_sha256", None)
    ridge = json.loads(RIDGE_MODEL.read_text(encoding="utf-8")); rbody = dict(ridge)
    ridge_sha = rbody.pop("model_sha256", None)
    if (pair_sha != "864b87991c938241807b07d3bd42629c380ca930e968ad7c4ab5e3595d677d35"
            or pair_sha != canonical_sha(pbody) or pair.get("heldout_accessed") is not False
            or ridge_sha != canonical_sha(rbody) or ridge.get("heldout_accessed") is not False):
        raise SystemExit("M721 frozen-model provenance invalid")
    from scrabble_engine.benchmark_seeds import validate_panel_seeds
    seed_error = validate_panel_seeds(7210201, 300)
    if seed_error:
        raise SystemExit(seed_error)
    spec = importlib.util.find_spec("scrabble_native.scrabble_native")
    if spec is None or not spec.origin:
        raise SystemExit("M721 loaded native extension unresolved")
    native = Path(spec.origin).resolve()
    missing = [name for name in INPUTS if not (ROOT / name).is_file()]
    if missing:
        raise SystemExit(f"M721 freeze input missing: {missing}")
    files = [{"path": name, "bytes": (ROOT / name).stat().st_size,
              "sha256": file_sha(ROOT / name)} for name in INPUTS]
    for name, path in (("M-721_tier1_validation.json", TIER1),
                       ("M-721_runtime_probe.json", PROBE),
                       ("M-719_model_freeze.json", PAIR_MODEL),
                       ("M-714_model_freeze.json", RIDGE_MODEL)):
        files.append({"path": str(path.relative_to(ROOT)), "bytes": path.stat().st_size,
                      "sha256": file_sha(path), "kind": "preseed_model_or_validation_artifact"})
    files.append({"path": str(native), "bytes": native.stat().st_size,
                  "sha256": file_sha(native), "kind": "loaded_native_extension"})
    packages = {}
    for package in ("numpy", "pytest", "maturin", "psutil"):
        try:
            packages[package] = importlib.metadata.version(package)
        except importlib.metadata.PackageNotFoundError:
            packages[package] = None
    rustc = subprocess.run(["rustc", "--version"], capture_output=True,
                           text=True, check=True).stdout.strip()
    doc = {
        "experiment": "M721", "status": "FROZEN_PRE_COLLECTION",
        "primary_family": "Data, opponent characterization, or empirical behavioral models",
        "secondary_family": "Evaluation, utility, and learned value or policy models",
        "family_streak": 1, "target_seed_frame": [7210201, 7210500],
        "root_quota": 20, "max_source_games": 300,
        "fixture_seed_frame": [7210001, 7210020], "fixture_seed_used": probe["fixture_seed"],
        "search_agent_config": CONFIG, "opponent_profiles": ["greedy", "random"],
        "candidate_count": 12, "worlds_per_action": 128, "calls_per_root": 1536,
        "root_cap_seconds": 180, "fixture_scan_cap_seconds": 600,
        "split_cap_seconds": 14400, "rss_cap_bytes": 512 * 1024 * 1024,
        "preregistration_sha256": file_sha(PREREG),
        "tier1_sha256": tier_hash, "runtime_probe_sha256": probe_hash,
        "pairwise_model_sha256": pair_sha, "pairwise_model_file_sha256": file_sha(PAIR_MODEL),
        "ridge_model_sha256": ridge_sha, "ridge_model_file_sha256": file_sha(RIDGE_MODEL),
        "python_executable": str(expected_python), "python_version": sys.version,
        "platform": platform.platform(), "rustc": rustc, "packages": packages,
        "lexicon_path": str((ROOT / "mitsake" / "lexicons" / "nwl23.txt").resolve()),
        "loaded_native_extension": str(native), "native_sha256": file_sha(native),
        "git_head": subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT,
                                     capture_output=True, text=True, check=True).stdout.strip(),
        "worktree_dirty": True, "frozen_files": files,
        "m714_heldout_or_m720_outcomes_used_for_training": False,
        "no_strength_or_production_promotion": True,
    }
    doc["freeze_sha256"] = canonical_sha(doc)
    OUT.write_text(json.dumps(doc, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": doc["status"], "freeze_sha256": doc["freeze_sha256"],
                      "frozen_files": len(files), "native_sha256": doc["native_sha256"],
                      "fixture_root_seconds": probe["root_seconds"]}, indent=2))


if __name__ == "__main__":
    main()
