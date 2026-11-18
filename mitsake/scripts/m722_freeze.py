"""Freeze the corrected M722 implementation before target seed reservation."""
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
OUT = EXP / "M-722_implementation_freeze.json"
PREREG = EXP / "M-722_equal_call_all_legal_screen_preregistration.md"
AMENDMENT = EXP / "M-722_preregistration_amendment_01_call_arithmetic.md"
TIER1 = EXP / "M-722_tier1_validation.json"
PROBE = EXP / "M-722_runtime_probe.json"
M721_FREEZE = EXP / "M-721_implementation_freeze.json"
CONFIG = {"backend": "rust", "candidates": 6, "trials": 4, "exact_endgame": True,
          "rollout_depth": 1, "rollout_utility": "legacy", "reply_eval": "max_score",
          "reject_score_sacrifice_override": True, "candidate_pool": "equity"}
M722_INPUTS = [
    "docs/spec/RESEARCH-DIVERSITY-POLICY.md",
    "ai-vault-scrabble/AI_Vault/EXPERIMENT_REGISTRY.md",
    "ai-vault-scrabble/AI_Vault/CHAMPION_REGISTRY.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-722_equal_call_all_legal_screen_preregistration.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-722_preregistration_amendment_01_call_arithmetic.md",
    "mitsake/pyproject.toml",
    "mitsake/scrabble_engine/m722_equal_call_screen.py",
    "mitsake/tests/test_m722_equal_call_screen.py",
    "mitsake/scripts/m722_tier1.py", "mitsake/scripts/m722_runtime_probe.py",
    "mitsake/scripts/m722_collect_roots.py", "mitsake/scripts/m722_run.py",
    "mitsake/scripts/m722_analyze.py", "mitsake/scripts/m722_freeze.py",
    "mitsake/scripts/m722_reserve_seeds.py",
    "mitsake/scrabble_engine/benchmark_seeds.py",
]


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def file_sha(path: Path) -> str:
    return sha(path.read_bytes())


def canonical_sha(value: dict) -> str:
    return sha(json.dumps(value, sort_keys=True, separators=(",", ":")).encode())


def main() -> None:
    if OUT.exists():
        raise FileExistsError("refusing to overwrite M722 implementation freeze")
    expected_python = (ROOT / "mitsake" / ".venv" / "Scripts" / "python.exe").resolve()
    if Path(sys.executable).resolve() != expected_python:
        raise SystemExit(f"M722 freeze requires {expected_python}")
    tier = json.loads(TIER1.read_text(encoding="utf-8")); tbody = dict(tier)
    tier_hash = tbody.pop("tier1_sha256", None)
    probe = json.loads(PROBE.read_text(encoding="utf-8")); pbody = dict(probe)
    probe_hash = pbody.pop("probe_sha256", None)
    if (tier.get("status") != "PASS_PRE_RESERVATION" or tier_hash != canonical_sha(tbody)
            or probe.get("status") != "PASS" or probe_hash != canonical_sha(pbody)
            or probe.get("calls") != 9856 or probe.get("root_seconds", 9999) > 180
            or probe.get("fixture_scan_seconds", 99999) > 600
            or probe.get("peak_worker_rss_bytes", 999999999) > 512 * 1024 * 1024
            or probe.get("numeric_values_persisted") is not False):
        raise SystemExit("M722 Tier1/runtime gate missing or invalid")
    if (tier.get("preregistration_sha256") != file_sha(PREREG)
            or tier.get("call_arithmetic_amendment_sha256") != file_sha(AMENDMENT)
            or tier.get("runtime_probe_sha256") != probe_hash):
        raise SystemExit("M722 preregistration/amendment/runtime linkage invalid")
    if any((EXP / name).exists() for name in ("M-722_seed_reservation.json", "M-722_target_cohort.json")):
        raise SystemExit("M722 freeze must precede target seed reservation and collection")

    old = json.loads(M721_FREEZE.read_text(encoding="utf-8")); obody = dict(old)
    old_sha = obody.pop("freeze_sha256", None)
    if old.get("status") != "FROZEN_PRE_COLLECTION" or old_sha != canonical_sha(obody):
        raise SystemExit("M722 inherited M721 source/config freeze invalid")
    frozen: dict[str, dict] = {}
    for item in old["frozen_files"]:
        path = Path(item["path"]) if Path(item["path"]).is_absolute() else ROOT / item["path"]
        if not path.is_file() or path.stat().st_size != item["bytes"] or file_sha(path) != item["sha256"]:
            raise SystemExit(f"M721 inherited frozen input changed: {item['path']}")
        frozen[str(item["path"])] = {"path": str(item["path"]), "bytes": item["bytes"],
                                      "sha256": item["sha256"], "inherited_from": "M721"}
    for name in M722_INPUTS:
        path = ROOT / name
        if not path.is_file():
            raise SystemExit(f"M722 freeze input missing: {name}")
        frozen[name] = {"path": name, "bytes": path.stat().st_size, "sha256": file_sha(path)}
    native_spec = importlib.util.find_spec("scrabble_native.scrabble_native")
    if native_spec is None or not native_spec.origin:
        raise SystemExit("M722 loaded native extension unresolved")
    native = Path(native_spec.origin).resolve()
    frozen[str(native)] = {"path": str(native), "bytes": native.stat().st_size,
                           "sha256": file_sha(native), "kind": "loaded_native_extension"}
    frozen[str(TIER1.relative_to(ROOT))] = {
        "path": str(TIER1.relative_to(ROOT)), "bytes": TIER1.stat().st_size,
        "sha256": file_sha(TIER1), "kind": "preseed_validation_artifact"}
    frozen[str(PROBE.relative_to(ROOT))] = {
        "path": str(PROBE.relative_to(ROOT)), "bytes": PROBE.stat().st_size,
        "sha256": file_sha(PROBE), "kind": "seedfree_runtime_artifact"}
    from scrabble_engine.benchmark_seeds import validate_panel_seeds
    seed_error = validate_panel_seeds(7220201, 300)
    if seed_error:
        raise SystemExit(seed_error)
    packages = {}
    for package in ("numpy", "pytest", "maturin", "psutil"):
        try:
            packages[package] = importlib.metadata.version(package)
        except importlib.metadata.PackageNotFoundError:
            packages[package] = None
    rustc = subprocess.run(["rustc", "--version"], capture_output=True,
                           text=True, check=True).stdout.strip()
    doc = {
        "experiment": "M722", "status": "FROZEN_PRE_COLLECTION",
        "primary_family": "Search structure and endgame solving", "family_streak": 1,
        "target_seed_frame": [7220201, 7220500], "root_quota": 20,
        "minimum_roots": 16, "max_source_games": 300,
        "fixture_seed_frame": [7220001, 7220020],
        "fixture_seed_used": probe["fixture_seed"],
        "search_agent_config": CONFIG, "discovery_calls_per_arm": 4800,
        "validation_worlds_per_selected_action": 128, "total_calls_per_root": 9856,
        "root_cap_seconds": 180, "fixture_scan_cap_seconds": 600,
        "split_cap_seconds": 14400, "rss_cap_bytes": 512 * 1024 * 1024,
        "preregistration_sha256": file_sha(PREREG),
        "amendment_01_sha256": file_sha(AMENDMENT),
        "tier1_sha256": tier_hash, "runtime_probe_sha256": probe_hash,
        "inherited_m721_freeze_sha256": file_sha(M721_FREEZE),
        "python_executable": str(expected_python), "python_version": sys.version,
        "platform": platform.platform(), "rustc": rustc, "packages": packages,
        "lexicon_path": str((ROOT / "mitsake" / "lexicons" / "nwl23.txt").resolve()),
        "loaded_native_extension": str(native), "native_sha256": file_sha(native),
        "git_head": subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT,
                                     capture_output=True, text=True, check=True).stdout.strip(),
        "worktree_dirty": True, "frozen_files": list(frozen.values()),
        "seedfree_numeric_values_used_for_selection_or_tuning": False,
        "no_strength_or_production_promotion": True,
    }
    doc["freeze_sha256"] = canonical_sha(doc)
    OUT.write_text(json.dumps(doc, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": doc["status"], "freeze_sha256": doc["freeze_sha256"],
                      "frozen_files": len(frozen), "native_sha256": doc["native_sha256"],
                      "runtime_seconds": probe["root_seconds"]}, indent=2))


if __name__ == "__main__":
    main()
