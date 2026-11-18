"""Freeze M720 source, synthetic tests, seed-free probe, and native evaluator."""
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
OUT = EXP / "M-720_implementation_freeze.json"
PREREG = EXP / "M-720_behavior_cell_support_preregistration.md"
TIER1 = EXP / "M-720_tier1_validation.json"
PROBE = EXP / "M-720_runtime_probe.json"
INPUTS = [
    "docs/spec/RESEARCH-DIVERSITY-POLICY.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-719_post_disposition_three_family_slate.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-720_behavior_cell_support_preregistration.md",
    "mitsake/pyproject.toml",
    "mitsake/scripts/m310_candidate_audit.py",
    "mitsake/scripts/m720_tier1.py",
    "mitsake/scripts/m720_runtime_probe.py",
    "mitsake/scripts/m720_collect_states.py",
    "mitsake/scripts/m720_run.py",
    "mitsake/scripts/m720_analyze.py",
    "mitsake/scripts/m720_freeze.py",
    "mitsake/scrabble_engine/m720_behavior_cell_support.py",
    "mitsake/scrabble_engine/m714_value_distillation.py",
    "mitsake/scrabble_engine/native_bridge.py",
    "mitsake/scrabble_engine/game.py",
    "mitsake/scrabble_engine/board.py",
    "mitsake/scrabble_engine/moves.py",
    "mitsake/scrabble_engine/agents.py",
    "mitsake/scrabble_engine/evaluate.py",
    "mitsake/scrabble_engine/lexicon.py",
    "mitsake/scrabble_engine/tiles.py",
    "mitsake/scrabble_engine/benchmark_seeds.py",
    "mitsake/tests/test_m720_behavior_cell_support.py",
    "mitsake/scrabble_native/src/lib.rs",
    "mitsake/scrabble_native/src/search.rs",
    "mitsake/lexicons/nwl23.txt",
    "mitsake/lexicons/NWL23_ATTRIBUTION.txt",
]


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def file_sha(path: Path) -> str:
    return sha(path.read_bytes())


def canonical_sha(value: dict) -> str:
    return sha(json.dumps(value, sort_keys=True, separators=(",", ":")).encode())


def main() -> None:
    if OUT.exists():
        raise SystemExit("refusing to overwrite M720 implementation freeze")
    expected_python = (ROOT / "mitsake" / ".venv" / "Scripts" / "python.exe").resolve()
    if Path(sys.executable).resolve() != expected_python:
        raise SystemExit(f"M720 freeze requires {expected_python}")
    if not PREREG.is_file():
        raise SystemExit("M720 preregistration is missing")
    tier = json.loads(TIER1.read_text(encoding="utf-8")); tb = dict(tier)
    tier_hash = tb.pop("tier1_sha256", None)
    if tier.get("status") != "SYNTHETIC_PASS_REAL_FIXTURE_PENDING" or tier_hash != canonical_sha(tb):
        raise SystemExit("M720 synthetic Tier1 report missing/invalid")
    probe = json.loads(PROBE.read_text(encoding="utf-8")); pb = dict(probe)
    probe_hash = pb.pop("probe_sha256", None)
    if probe.get("status") != "PASS" or probe_hash != canonical_sha(pb):
        raise SystemExit("M720 seed-free runtime probe missing/invalid")
    if (probe.get("treatment_support") != 12 or probe.get("control_support") != 12
            or probe.get("calls") != 128 * probe.get("union_support")
            or probe.get("root_runtime_seconds", 9999) > 180
            or probe.get("peak_worker_rss_bytes", 999999999) > 512 * 1024 * 1024
            or not probe.get("python_native_full_order_parity")
            or not probe.get("finite_values") or not probe.get("board_immutable")
            or probe.get("numeric_values_persisted") is not False):
        raise SystemExit("M720 runtime probe gates failed")
    from scrabble_engine.benchmark_seeds import validate_panel_seeds
    seed_error = validate_panel_seeds(7200201, 300)
    if seed_error:
        raise SystemExit(seed_error)
    spec = importlib.util.find_spec("scrabble_native.scrabble_native")
    if spec is None or not spec.origin:
        raise SystemExit("M720 loaded native extension unresolved")
    native = Path(spec.origin).resolve()
    missing = [name for name in INPUTS if not (ROOT / name).is_file()]
    if missing:
        raise SystemExit(f"M720 freeze input missing: {missing}")
    files = [{"path": name, "bytes": (ROOT / name).stat().st_size,
              "sha256": file_sha(ROOT / name)} for name in INPUTS]
    for name, path in (("M-720_tier1_validation.json", TIER1),
                       ("M-720_runtime_probe.json", PROBE)):
        files.append({"path": str(path.relative_to(ROOT)), "bytes": path.stat().st_size,
                      "sha256": file_sha(path), "kind": "preseed_validation_artifact"})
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
        "experiment": "M720", "status": "FROZEN_PRE_COLLECTION",
        "primary_family": "Root candidate generation and action support",
        "family_streak": 1, "target_seed_frame": [7200201, 7200500],
        "target_root_quota": 20, "max_source_games": 300,
        "fixture_seed_frame": [7200001, 7200100], "fixture_seed_used": probe["fixture_seed"],
        "support_width": 12, "equity_anchor_count": 4,
        "descriptor_bins": {"exposed_premiums": [0, 1, 2], "leave_value": ["<0", "[0,5)", ">=5"]},
        "reference_worlds_per_union_action": 128,
        "root_cap_seconds": 180, "fixture_scan_cap_seconds": 600,
        "split_cap_seconds": 14400, "rss_cap_bytes": 512 * 1024 * 1024,
        "preregistration_sha256": file_sha(PREREG),
        "tier1_synthetic_sha256": tier_hash, "runtime_probe_sha256": probe_hash,
        "python_executable": str(expected_python), "python_version": sys.version,
        "platform": platform.platform(), "rustc": rustc, "packages": packages,
        "lexicon_path": str((ROOT / "mitsake" / "lexicons" / "nwl23.txt").resolve()),
        "loaded_native_extension": str(native), "native_sha256": file_sha(native),
        "git_head": subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT,
                                     capture_output=True, text=True, check=True).stdout.strip(),
        "worktree_dirty": True, "frozen_files": files,
        "prior_heldout_or_m669_data_used_for_tuning": False,
        "no_strength_or_production_promotion": True,
    }
    doc["freeze_sha256"] = canonical_sha(doc)
    OUT.write_text(json.dumps(doc, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": doc["status"], "freeze_sha256": doc["freeze_sha256"],
                      "frozen_file_count": len(files), "native_sha256": doc["native_sha256"],
                      "fixture_root_seconds": probe["root_runtime_seconds"]}, indent=2))


if __name__ == "__main__":
    main()
