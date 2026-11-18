"""Freeze the corrected M723 source bundle before fresh seed reservation."""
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
OUT = EXP / "M-723_implementation_freeze.json"
PREREG = EXP / "M-723_canonical_all_legal_screen_preregistration.md"
SLATE = EXP / "M-722_post_disposition_three-family_slate.md"
TIER1 = EXP / "M-723_tier1_validation.json"
PROBE = EXP / "M-723_runtime_probe.json"
M722_FREEZE = EXP / "M-722_implementation_freeze.json"
CONFIG = {"backend": "rust", "candidates": 6, "trials": 4, "exact_endgame": True,
          "rollout_depth": 1, "rollout_utility": "legacy", "reply_eval": "max_score",
          "reject_score_sacrifice_override": True, "candidate_pool": "equity"}
INPUTS = [
    "docs/spec/RESEARCH-DIVERSITY-POLICY.md",
    "ai-vault-scrabble/AI_Vault/AGENT_CURRENT.md",
    "ai-vault-scrabble/AI_Vault/EXPERIMENT_REGISTRY.md",
    "ai-vault-scrabble/AI_Vault/CHAMPION_REGISTRY.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-722_disposition.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-722_seed_disposition.json",
    "ai-vault-scrabble/AI_Vault/experiments/M-722_implementation_freeze.json",
    "ai-vault-scrabble/AI_Vault/experiments/M-722_post_disposition_three-family_slate.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-722_protocol_failure.json",
    "ai-vault-scrabble/AI_Vault/experiments/M-723_canonical_all_legal_screen_preregistration.md",
    "mitsake/pyproject.toml",
    "mitsake/scrabble_engine/m723_canonical_support.py",
    "mitsake/tests/test_m723_canonical_support.py",
    "mitsake/scripts/m723_tier1.py", "mitsake/scripts/m723_runtime_probe.py",
    "mitsake/scripts/m723_collect_roots.py", "mitsake/scripts/m723_run.py",
    "mitsake/scripts/m723_analyze.py", "mitsake/scripts/m723_freeze.py",
    "mitsake/scripts/m723_reserve_seeds.py",
]


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def file_sha(path: Path) -> str:
    return sha(path.read_bytes())


def canonical_sha(value: dict) -> str:
    return sha(json.dumps(value, sort_keys=True, separators=(",", ":")).encode())


def main() -> None:
    if OUT.exists():
        raise FileExistsError("refusing to overwrite M723 implementation freeze")
    expected_python = (ROOT / "mitsake" / ".venv" / "Scripts" / "python.exe").resolve()
    if Path(sys.executable).resolve() != expected_python:
        raise SystemExit(f"M723 freeze requires {expected_python}")
    tier = json.loads(TIER1.read_text(encoding="utf-8")); tbody = dict(tier)
    tier_hash = tbody.pop("tier1_sha256", None)
    probe = json.loads(PROBE.read_text(encoding="utf-8")); pbody = dict(probe)
    probe_hash = pbody.pop("probe_sha256", None)
    if (tier.get("status") != "PASS_PRE_RESERVATION" or tier_hash != canonical_sha(tbody)
            or probe.get("status") != "PASS" or probe_hash != canonical_sha(pbody)
            or probe.get("calls") != 9856 or probe.get("root_seconds", 9999) > 180
            or probe.get("fixture_scan_seconds", 99999) > 600
            or probe.get("peak_worker_rss_bytes", 999999999) > 512 * 1024 * 1024
            or probe.get("numeric_values_persisted") is not False
            or not probe.get("parity_checks", {}).get("passed")):
        raise SystemExit("M723 Tier1/runtime/parity gate missing or invalid")
    if (tier.get("preregistration_sha256") != file_sha(PREREG)
            or tier.get("three_family_slate_sha256") != file_sha(SLATE)
            or tier.get("runtime_probe_sha256") != probe_hash):
        raise SystemExit("M723 preregistration/slate/runtime linkage invalid")
    if any((EXP / name).exists() for name in ("M-723_seed_reservation.json", "M-723_target_cohort.json")):
        raise SystemExit("M723 freeze must precede target reservation and collection")
    prior = json.loads(M722_FREEZE.read_text(encoding="utf-8")); pbody = dict(prior)
    prior_hash = pbody.pop("freeze_sha256", None)
    if prior.get("status") != "FROZEN_PRE_COLLECTION" or prior_hash != canonical_sha(pbody):
        raise SystemExit("M723 inherited M722 freeze invalid")
    frozen: dict[str, dict] = {}
    postrun_metadata_changes = []
    for item in prior["frozen_files"]:
        path = Path(item["path"]) if Path(item["path"]).is_absolute() else ROOT / item["path"]
        if not path.is_file() or path.stat().st_size != item["bytes"] or file_sha(path) != item["sha256"]:
            if item["path"] == "ai-vault-scrabble/AI_Vault/EXPERIMENT_REGISTRY.md":
                postrun_metadata_changes.append({
                    "path": item["path"], "pre_run_sha256": item["sha256"],
                    "current_sha256": file_sha(path),
                    "reason": "M722 post-disposition routing update; recorded after its one-shot target run",
                })
                continue
            raise SystemExit(f"M722 inherited frozen input changed: {item['path']}")
        frozen[str(item["path"])] = {"path": str(item["path"]), "bytes": item["bytes"],
                                      "sha256": item["sha256"], "inherited_from": "M722"}
    for name in INPUTS:
        path = ROOT / name
        if not path.is_file():
            raise SystemExit(f"M723 freeze input missing: {name}")
        frozen[name] = {"path": name, "bytes": path.stat().st_size, "sha256": file_sha(path)}
    native_spec = importlib.util.find_spec("scrabble_native.scrabble_native")
    if native_spec is None or not native_spec.origin:
        raise SystemExit("M723 loaded native extension unresolved")
    native = Path(native_spec.origin).resolve()
    frozen[str(native)] = {"path": str(native), "bytes": native.stat().st_size,
                           "sha256": file_sha(native), "kind": "loaded_native_extension"}
    for label, path, kind in (("M-723_tier1_validation.json", TIER1, "tier1"),
                              ("M-723_runtime_probe.json", PROBE, "runtime_probe")):
        frozen[label] = {"path": str(path.relative_to(ROOT)), "bytes": path.stat().st_size,
                         "sha256": file_sha(path), "kind": kind}
    from scrabble_engine.benchmark_seeds import validate_panel_seeds
    seed_error = validate_panel_seeds(7230201, 300)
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
        "experiment": "M723", "status": "FROZEN_PRE_COLLECTION",
        "primary_family": "Search structure and endgame solving", "family_streak": 2,
        "target_seed_frame": [7230201, 7230500], "root_quota": 20,
        "minimum_roots": 16, "max_source_games": 300,
        "fixture_seed_frame": [7230001, 7230020], "fixture_seed_used": probe["fixture_seed"],
        "search_agent_config": CONFIG, "discovery_calls_per_arm": 4800,
        "validation_worlds_per_selected_action": 128, "total_calls_per_root": 9856,
        "root_cap_seconds": 180, "fixture_scan_cap_seconds": 600,
        "split_cap_seconds": 14400, "rss_cap_bytes": 512 * 1024 * 1024,
        "preregistration_sha256": file_sha(PREREG), "slate_sha256": file_sha(SLATE),
        "tier1_sha256": tier_hash, "runtime_probe_sha256": probe_hash,
        "inherited_m722_freeze_sha256": file_sha(M722_FREEZE),
        "inherited_m722_postrun_metadata_changes": postrun_metadata_changes,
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
