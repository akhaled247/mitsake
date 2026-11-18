"""Freeze M717 source, validation evidence, runtime, and native evaluator."""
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
from scrabble_engine.benchmark_seeds import validate_panel_seeds

EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
OUT = EXP / "M-717_implementation_freeze.json"
TIER1 = EXP / "M-717_tier1_validation.json"
PROBE = EXP / "M-717_seedfree_runtime_probe.json"
PREREG = EXP / "M-717_world_coupled_box_thirding_preregistration.md"
INPUTS = [
    "docs/spec/RESEARCH-DIVERSITY-POLICY.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-716_disposition.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-716_post_disposition_three_family_slate.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-717_world_coupled_box_thirding_preregistration.md",
    "mitsake/pyproject.toml",
    "mitsake/scripts/m310_candidate_audit.py",
    "mitsake/scripts/m717_tier1.py",
    "mitsake/scripts/m717_runtime_probe.py",
    "mitsake/scripts/m717_collect_states.py",
    "mitsake/scripts/m717_run.py",
    "mitsake/scripts/m717_analyze.py",
    "mitsake/scripts/m717_freeze.py",
    "mitsake/scrabble_engine/m717_box_thirding.py",
    "mitsake/scrabble_engine/native_bridge.py",
    "mitsake/scrabble_engine/game.py",
    "mitsake/scrabble_engine/board.py",
    "mitsake/scrabble_engine/moves.py",
    "mitsake/scrabble_engine/agents.py",
    "mitsake/scrabble_engine/evaluate.py",
    "mitsake/scrabble_engine/lexicon.py",
    "mitsake/scrabble_engine/tiles.py",
    "mitsake/scrabble_engine/benchmark_seeds.py",
    "mitsake/tests/test_m717_box_thirding.py",
    "mitsake/scrabble_native/src/lib.rs",
    "mitsake/scrabble_native/src/search.rs",
    "mitsake/lexicons/nwl23.txt",
]


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def file_sha(path: Path) -> str:
    return sha(path.read_bytes())


def canonical_sha(value: dict) -> str:
    return sha(json.dumps(value, sort_keys=True, separators=(",", ":")).encode())


def main() -> None:
    if OUT.exists():
        raise SystemExit("refusing to overwrite M717 implementation freeze")
    expected_py = (ROOT / "mitsake" / ".venv" / "Scripts" / "python.exe").resolve()
    if Path(sys.executable).resolve() != expected_py:
        raise SystemExit(f"M717 freeze must use {expected_py}")
    prereg_hash = file_sha(PREREG)
    tier = json.loads(TIER1.read_text(encoding="utf-8")); tb = dict(tier)
    tier_hash = tb.pop("tier1_sha256", None)
    if tier.get("status") != "PASS" or tier_hash != canonical_sha(tb):
        raise SystemExit("M717 Tier1 missing or checksum invalid")
    probe = json.loads(PROBE.read_text(encoding="utf-8")); pb = dict(probe)
    probe_hash = pb.pop("probe_sha256", None)
    if probe.get("status") != "PASS" or probe_hash != canonical_sha(pb):
        raise SystemExit("M717 seed-free runtime probe missing or checksum invalid")
    if probe.get("total_calls") != 2144 or probe.get("elapsed_seconds", 9999) > 180:
        raise SystemExit("M717 full-root runtime/call feasibility gate failed")
    if validate_panel_seeds(7170201, 300):
        raise SystemExit(validate_panel_seeds(7170201, 300))
    spec = importlib.util.find_spec("scrabble_native.scrabble_native")
    if spec is None or not spec.origin:
        raise SystemExit("M717 loaded native extension unresolved")
    native = Path(spec.origin).resolve()
    missing = [name for name in INPUTS if not (ROOT / name).is_file()]
    if missing:
        raise SystemExit(f"M717 freeze input missing: {missing}")
    files = [{"path": name, "bytes": (ROOT / name).stat().st_size,
              "sha256": file_sha(ROOT / name)} for name in INPUTS]
    for name, path in (("M-717_tier1_validation.json", TIER1),
                       ("M-717_seedfree_runtime_probe.json", PROBE)):
        files.append({"path": str(path.relative_to(ROOT)), "bytes": path.stat().st_size,
                      "sha256": file_sha(path), "kind": "preseed_validation_artifact"})
    files.append({"path": str(native), "bytes": native.stat().st_size,
                  "sha256": file_sha(native), "kind": "loaded_native_extension"})
    packages = {}
    for package in ("numpy", "pytest", "maturin", "pyo3"):
        try:
            packages[package] = importlib.metadata.version(package)
        except importlib.metadata.PackageNotFoundError:
            packages[package] = None
    rustc = subprocess.run(["rustc", "--version"], capture_output=True,
                           text=True, check=True).stdout.strip()
    doc = {
        "experiment": "M717", "status": "FROZEN_PRE_COLLECTION",
        "primary_family": "Compute allocation, sampling, and metareasoning",
        "secondary_family": "Root candidate generation and action support",
        "family_streak": 1, "seed_frame": [7170201, 7170500],
        "root_quota": 20, "minimum_roots": 16, "max_source_games": 300,
        "candidate_count": 64, "b3_discovery_calls": 32,
        "uniform_discovery_calls": 32, "paired_uniform_calls": 32,
        "reference_worlds_per_action": 32, "reference_calls_per_root": 2048,
        "total_calls_per_root": 2144, "root_cap_seconds": 180,
        "split_cap_seconds": 14400, "b3_r0": 1.728163201332383,
        "preregistration_sha256": prereg_hash,
        "tier1_validation_sha256": tier_hash, "runtime_probe_sha256": probe_hash,
        "python_executable": str(expected_py), "python_version": sys.version,
        "platform": platform.platform(), "rustc": rustc, "packages": packages,
        "lexicon_path": str((ROOT / "mitsake" / "lexicons" / "nwl23.txt").resolve()),
        "loaded_native_extension": str(native), "native_sha256": file_sha(native),
        "git_head": subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT,
                                    capture_output=True, text=True, check=True).stdout.strip(),
        "worktree_dirty": True, "frozen_files": files,
        "m716_m715_or_m714_heldout_values_or_roots_reused": False,
        "no_strength_or_production_promotion": True,
    }
    doc["freeze_sha256"] = canonical_sha(doc)
    OUT.write_text(json.dumps(doc, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": doc["status"], "freeze_sha256": doc["freeze_sha256"],
                      "frozen_file_count": len(files), "native_sha256": doc["native_sha256"],
                      "runtime_probe_seconds": probe["elapsed_seconds"]}, indent=2))


if __name__ == "__main__":
    main()
