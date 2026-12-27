#!/usr/bin/env python3
"""Dependency-aware foundation guard for Mitsake research infrastructure.

Stdlib-only deterministic enforcement around the existing remediation register,
experiment freezes/runners, seed ledger, and verification records.

Subcommands
-----------
identity snapshot [--write]     Generate machine-readable production/champion/
                                comparator/baseline identities + fingerprints.
identity check                  Detect source/binary/asset/config drift vs manifest.
admission --manifest FILE       Targeted prerequisite admission with dependency-
                                keyed verification-record reuse.
health [--write]                Evidence-backed foundation health (verified/failed/
                                unknown/stale/not_applicable), identity, ROI.
scan                            Static research-complexity / duplication findings.

This tool never edits engine source, the remediation register, or historical
evidence. It only writes explicitly requested manifest/health artifacts under
docs/research/foundation/ (or test paths).
"""
from __future__ import annotations

import argparse
import ast
import hashlib
import importlib.metadata
import json
import os
import platform
import re
import shutil
import sqlite3
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
ROOT_DEFAULT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(HERE))
import contracts as C  # noqa: E402

REGISTER_NAME = "REMEDIATION_REGISTER.json"
IDENTITY_NAME = "PRODUCTION_IDENTITIES.json"
HEALTH_NAME = "FOUNDATION_HEALTH.json"
VERIFICATION_DIR_NAME = "verification"
SCHEMA_IDENTITY = "mitsake-production-identities/v1"
SCHEMA_ADMISSION = "mitsake-foundation-admission/v1"
SCHEMA_HEALTH = "mitsake-foundation-health/v1"
SCHEMA_VERIFICATION = "mitsake-foundation-verification/v1"

HISTORICAL_CHAMPION_ID = "champion-guarded-legacy-depth1"
HISTORICAL_CHAMPION_CONFIG = {
    "backend": "rust", "candidates": 6, "trials": 4, "rollout_depth": 1,
    "rollout_utility": "legacy", "reply_eval": "max_score", "candidate_pool": "equity",
    "reject_score_sacrifice_override": True, "pair_trial_samples": False,
    "isolated_trial_sampling": False, "exact_endgame": True,
    "exact_endgame_tile_threshold": 6, "rollout_depth_ms_cap": 2500.0,
    "total_decision_deadline_ms": 2000.0, "search_decision_deadline_reserve_ms": 20.0,
}
M1425_FALLBACK_CONFIG = {
    **HISTORICAL_CHAMPION_CONFIG,
    "reject_score_sacrifice_override": False,
}
CONFIG_FIELDS = [
    "candidates", "trials", "rollout_depth", "rollout_utility", "reply_eval",
    "candidate_pool", "reject_score_sacrifice_override", "pair_trial_samples",
    "isolated_trial_sampling", "exact_endgame", "exact_endgame_tile_threshold",
    "rollout_depth_ms_cap", "total_decision_deadline_ms",
    "search_decision_deadline_reserve_ms", "search_workers", "backend",
]
ASSET_CANDIDATES = [
    "mitsake/lexicons/nwl23.txt",
    ".tools/macondo-v1.0.8/unpacked/macondo-zig.exe",
    ".tools/macondo-v1.0.8/unpacked/data/letterdistributions/english",
]
SUBSYSTEM_ITEM_MAP = {
    "rules_scoring": ["FOUND-INV-03", "FOUND-EVAL-05"],
    "lexicon_assets": ["FOUND-EVAL-05", "FOUND-SUBSYSTEMS-10"],
    "move_generation": ["FOUND-MOVEGEN-09"],
    "state_transitions": ["FOUND-ATOM-02"],
    "public_information": ["FOUND-INFO-01"],
    "randomness_worlds": ["FOUND-INFO-01", "FOUND-MOVEGEN-09"],
    "static_eval": ["FOUND-EVAL-05"],
    "search_rollouts": ["FOUND-EVAL-05", "FOUND-BUDGET-06", "FOUND-EXACT-04"],
    "exact_endgame": ["FOUND-EXACT-04", "FOUND-BUDGET-06"],
    "opponent_inference": ["FOUND-EVAL-05", "FOUND-SUBSYSTEMS-10"],
    "native_interop": ["FOUND-PARITY-08"],
    "caching_tt": ["FOUND-EXACT-04"],
    "concurrency_global": ["FOUND-CONFIG-07"],
    "deadlines": ["FOUND-BUDGET-06"],
    "production_config": ["FOUND-CONFIG-07", "FOUND-INTEGRATION-11"],
    "external_opponents": ["FOUND-BUDGET-06", "FOUND-INTEGRATION-11"],
    "experiment_execution": ["FOUND-INTEGRATION-11"],
    "statistical_analysis": ["FOUND-INTEGRATION-11"],
    "training_data": ["FOUND-INTEGRATION-11"],
    "research_memory": ["FOUND-SUBSYSTEMS-10"],
    "agent_persistence": ["FOUND-SUBSYSTEMS-10"],
    "observability": ["FOUND-INTEGRATION-11"],
    "resource_efficiency": ["FOUND-SUBSYSTEMS-10"],
    "licensing": ["FOUND-SUBSYSTEMS-10"],
}


def sha_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha_text(text: str) -> str:
    return sha_bytes(str(text).encode("utf-8"))


_FILE_HASH_CACHE: dict[tuple[str, int, int], str] = {}


def sha_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def sha_file_cached(path: Path) -> str:
    try:
        st = path.stat()
        key = (str(path.resolve()), st.st_mtime_ns, st.st_size)
    except OSError:
        return sha_file(path)
    val = _FILE_HASH_CACHE.get(key)
    if val is None:
        val = sha_file(path)
        _FILE_HASH_CACHE[key] = val
    return val


def canonical_json(obj: Any) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def rel(root: Path, path: Path) -> str:
    try:
        return str(path.resolve().relative_to(root.resolve())).replace("\\", "/")
    except ValueError:
        return str(path).replace("\\", "/")


def read_json(path: Path, default=None):
    try:
        return json.loads(path.read_text(encoding="utf-8-sig"))
    except Exception:
        return default


def write_json(path: Path, obj: Any):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False, sort_keys=False) + "\n", encoding="utf-8")


def run_cmd(cmd: list[str], cwd: Path, timeout: int = 20) -> str | None:
    try:
        r = subprocess.run(cmd, cwd=str(cwd), capture_output=True, text=True, timeout=timeout)
        return (r.stdout or "").strip() if r.returncode == 0 else None
    except Exception:
        return None


def git_state(root: Path) -> dict[str, Any]:
    head = run_cmd(["git", "rev-parse", "HEAD"], root)
    status = run_cmd(["git", "status", "--porcelain"], root)
    if head is None and status is None:
        return {"available": False, "head": None, "dirty_paths": [], "dirty_count": 0}
    lines = [x for x in (status or "").splitlines() if x.strip()]
    paths = sorted(x[3:].strip().strip('"') for x in lines if len(x) >= 4)
    return {"available": True, "head": head, "dirty_paths": paths, "dirty_count": len(paths),
            "worktree_status": "dirty" if paths else "clean"}


def _literal(node):
    try:
        return ast.literal_eval(node)
    except Exception:
        return "<non-literal>"


def parse_search_agent_defaults(root: Path) -> dict[str, Any]:
    p = root / "mitsake" / "scrabble_engine" / "agents.py"
    if not p.is_file():
        return {}
    try:
        tree = ast.parse(p.read_text(encoding="utf-8-sig", errors="replace"))
    except SyntaxError:
        return {"<parse_error>": True}
    for cls in tree.body:
        if isinstance(cls, ast.ClassDef) and cls.name == "SearchAgent":
            for fn in cls.body:
                if isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)) and fn.name == "__init__":
                    args = fn.args.args
                    defaults = fn.args.defaults
                    out = {}
                    offset = len(args) - len(defaults)
                    for i, arg in enumerate(args):
                        if arg.arg in CONFIG_FIELDS and i >= offset:
                            out[arg.arg] = _literal(defaults[i - offset])
                    return {k: out[k] for k in CONFIG_FIELDS if k in out}
    return {}


def parse_runner_defaults(root: Path) -> dict[str, Any]:
    p = root / "mitsake" / "scripts" / "ex043_macondo_panel.py"
    if not p.is_file():
        return {}
    try:
        tree = ast.parse(p.read_text(encoding="utf-8-sig", errors="replace"))
    except SyntaxError:
        return {"<parse_error>": True}
    wanted_prefixes = ("--search-", "--base-seed", "--games", "--lexicon", "--opponent-version",
                       "--siu-movetime-ms", "--search-workers", "--macondo")
    out: dict[str, Any] = {}
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        func = node.func
        if not (isinstance(func, ast.Attribute) and func.attr == "add_argument"):
            continue
        if not node.args or not isinstance(node.args[0], ast.Constant) or not isinstance(node.args[0].value, str):
            continue
        flag = node.args[0].value
        if flag.startswith("--") and flag.startswith(wanted_prefixes):
            default = "<unset>"
            for kw in node.keywords:
                if kw.arg == "default":
                    default = _literal(kw.value)
            out[flag] = default
    return dict(sorted(out.items()))


def parse_m1425_comparator(root: Path) -> tuple[dict[str, Any], str]:
    p = root / "mitsake" / "scripts" / "m1425_production_transfer.py"
    if not p.is_file():
        return dict(M1425_FALLBACK_CONFIG), "fallback_documented_prereg"
    try:
        tree = ast.parse(p.read_text(encoding="utf-8-sig", errors="replace"))
    except SyntaxError:
        return dict(M1425_FALLBACK_CONFIG), "fallback_parse_error"
    constants = {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            val = _literal(node.value)
            if val != "<non-literal>":
                constants[node.targets[0].id] = val
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            f = node.func
            name = f.id if isinstance(f, ast.Name) else f.attr if isinstance(f, ast.Attribute) else None
            if name == "SearchAgent":
                merged = dict(M1425_FALLBACK_CONFIG)
                if isinstance(constants.get("DECISION_MS"), (int, float)):
                    merged["total_decision_deadline_ms"] = float(constants["DECISION_MS"])
                for kw in node.keywords:
                    if kw.arg in CONFIG_FIELDS:
                        val = _literal(kw.value)
                        if val == "<non-literal>":
                            # e.g. total_decision_deadline_ms=DECISION_MS
                            if isinstance(kw.value, ast.Name) and kw.value.id in constants:
                                val = constants[kw.value.id]
                        if val != "<non-literal>":
                            merged[kw.arg] = val
                if node.keywords:
                    return merged, "parsed_from_m1425_source"
    return dict(M1425_FALLBACK_CONFIG), "fallback_documented_prereg"


def find_native_binary(root: Path) -> Path | None:
    cands = []
    for pat in ("mitsake/.venv/Lib/site-packages/scrabble_native/scrabble_native*.pyd",
                "mitsake/scrabble_native/scrabble_native*.pyd",
                "mitsake/scrabble_native/target/release/*.pyd"):
        cands.extend(root.glob(pat))
    cands = [p for p in cands if p.is_file()]
    if not cands:
        return None
    return max(cands, key=lambda p: p.stat().st_mtime)


def asset_paths(root: Path) -> list[str]:
    paths = []
    for relp in ASSET_CANDIDATES:
        if (root / relp).is_file():
            paths.append(relp)
    freeze = root / "ai-vault-scrabble" / "AI_Vault" / "experiments" / "M1472_source_freeze.json"
    data = read_json(freeze, {}) if freeze.is_file() else {}
    for key in (data.get("source_sha256") or {}):
        if key.lower().endswith(".klv2") and (root / key).is_file():
            paths.append(key)
            break
    if not any(p.lower().endswith(".klv2") for p in paths):
        for p in sorted(root.glob(".tools/**/NWL23.klv2")):
            if p.is_file():
                paths.append(rel(root, p)); break
    return sorted(set(paths))


def dependency_versions() -> dict[str, Any]:
    pkgs = {}
    for name in ("numpy", "sympy", "networkx", "pytest", "torch"):
        try:
            pkgs[name] = importlib.metadata.version(name)
        except Exception:
            pass
    rustc = run_cmd(["rustc", "--version"], ROOT_DEFAULT, timeout=5)
    cargo = run_cmd(["cargo", "--version"], ROOT_DEFAULT, timeout=5)
    return {"python": sys.version.split()[0], "platform": platform.platform(),
            "packages": pkgs, "rustc": rustc, "cargo": cargo}


def _cached_versions() -> dict[str, Any]:
    global _DEP_VERSION_CACHE
    if _DEP_VERSION_CACHE is None:
        _DEP_VERSION_CACHE = dependency_versions()
    return _DEP_VERSION_CACHE


_DEP_VERSION_CACHE: dict[str, Any] | None = None


def build_current_snapshot(root: Path) -> dict[str, Any]:
    source_paths = sorted(
        [rel(root, p) for p in (root / "mitsake" / "scrabble_engine").glob("*.py") if p.is_file()] +
        [rel(root, p) for p in (root / "mitsake" / "scrabble_native" / "src").rglob("*.rs") if p.is_file()] +
        [rel(root, p) for p in [root / "mitsake" / "pyproject.toml",
                                root / "mitsake" / "scripts" / "ex043_macondo_panel.py"] if p.is_file()]
    )
    source_hashes = {p: sha_file_cached(root / p) for p in source_paths}
    assets = asset_paths(root)
    asset_hashes = {p: sha_file_cached(root / p) for p in assets}
    missing_assets = [p for p in ASSET_CANDIDATES if not (root / p).is_file()]
    # include KLV2 missing if none found
    if not any(p.lower().endswith(".klv2") for p in assets):
        missing_assets.append("*.klv2")
    native = find_native_binary(root)
    binary_info = {"path": rel(root, native) if native else None,
                   "sha256": sha_file_cached(native) if native else None,
                   "mtime": native.stat().st_mtime if native else None}
    source_revs = [p for p in source_paths if p.startswith("mitsake/scrabble_native/src/")]
    max_src_mtime = max(((root / p).stat().st_mtime for p in source_revs), default=0.0)
    native_source_newer = bool(native and max_src_mtime > native.stat().st_mtime + 1e-6)
    search_defaults = parse_search_agent_defaults(root)
    runner_defaults = parse_runner_defaults(root)
    config = {"search_agent_defaults": search_defaults, "runner_cli_defaults": runner_defaults}
    clock = {
        "search_agent_total_decision_deadline_ms": search_defaults.get("total_decision_deadline_ms"),
        "search_agent_decision_deadline_reserve_ms": search_defaults.get("search_decision_deadline_reserve_ms"),
        "runner_defaults": {k: v for k, v in runner_defaults.items() if "deadline" in k or "clock" in k or "movetime" in k or "workers" in k},
    }
    rules = {"lexicon": "NWL23", "endgame_modes": ["wespa_double", "transfer"],
             "tile_distribution_source": "mitsake/scrabble_engine/tiles.py",
             "rules_source": "mitsake/scrabble_engine/rules.py"}
    deps = _cached_versions()
    g = git_state(root)
    components = {
        "source": sha_text(canonical_json(source_hashes)),
        "assets": sha_text(canonical_json({"present": asset_hashes, "missing": missing_assets})),
        "binary": sha_text(canonical_json({"path": binary_info["path"], "sha256": binary_info["sha256"]})),
        "config": sha_text(canonical_json(config)),
        "clock": sha_text(canonical_json(clock)),
        "rules": sha_text(canonical_json(rules)),
        "deps": sha_text(canonical_json(deps)),
    }
    fingerprint = sha_text(canonical_json(components))
    return {
        "fingerprint_sha256": fingerprint, "component_hashes": components,
        "source_hashes": source_hashes, "asset_hashes": asset_hashes,
        "missing_assets": missing_assets, "binary": binary_info,
        "native_source_newer_than_binary": native_source_newer,
        "config": config, "clock_policy": clock, "ruleset": rules, "dependencies": deps,
        "git": g, "worktree_status": g.get("worktree_status", "unknown_no_git"),
    }


def config_diff(a: dict, b: dict) -> dict[str, Any]:
    keys = sorted(set(a) | set(b))
    out = {}
    for k in keys:
        if a.get(k) != b.get(k):
            out[k] = {"a": a.get(k), "b": b.get(k)}
    return out


def build_identity_manifest(root: Path) -> dict[str, Any]:
    snap = build_current_snapshot(root)
    m1425_cfg, m1425_basis = parse_m1425_comparator(root)
    comparator_diff = config_diff(HISTORICAL_CHAMPION_CONFIG, m1425_cfg)
    current_cfg = {"backend": "rust", **dict(snap["config"]["search_agent_defaults"])}
    current_diff_historical = config_diff(HISTORICAL_CHAMPION_CONFIG, current_cfg)
    freeze = root / "ai-vault-scrabble" / "AI_Vault" / "experiments" / "M1425_source_freeze_v3.json"
    m1425_freeze_sha = sha_file(freeze) if freeze.is_file() else None
    current_status = "dirty_worktree_unverified" if snap["worktree_status"] == "dirty" else (
        "clean_worktree_unverified" if snap["git"].get("available") else "unknown_worktree_unverified")
    if snap["native_source_newer_than_binary"]:
        current_status += "_native_binary_stale"
    identities = {
        "historical_validated_champion": {
            "id": HISTORICAL_CHAMPION_ID, "role": "historical_validated_champion",
            "status": "historical_documented_not_reverified_on_current_worktree",
            "description": "M1372/M1392-era documented guarded legacy depth-1 champion (228-0-234, 49.35% MP vs Macondo Zig v1.0.8, 462 games; no superiority claim).",
            "resolved_config": HISTORICAL_CHAMPION_CONFIG,
            "clock_policy": {"actor_clock_ms": 2000, "note": "documented M1372/registry clock; do not assume current worktree equivalence"},
            "source_revision": "4ee5c1e54821204ae6d306fb7bbf45caa061940d (registry historical reference; not current worktree)",
            "evidence": ["ai-vault-scrabble/AI_Vault/CHAMPION_REGISTRY.md", "docs/research/SESSION_CHECKPOINT.md"],
            "note": "Authoritative historical identity; not silently redefined by current dirty worktree.",
        },
        "m1425_external_match_comparator": {
            "id": "m1425_production_comparator", "role": "external_match_comparator",
            "status": "historical_experiment_comparator_declared_divergence",
            "description": "Comparator used by M1425 production-transfer test: production SearchAgent 6x4 depth-1 equity with score-sacrifice override disabled plus M1424 margin-gate teacher override.",
            "resolved_config": m1425_cfg,
            "config_basis": m1425_basis,
            "deviations_from_historical_champion": comparator_diff,
            "clock_policy": {"requested_decision_ms": 2000, "reserve_ms": 20, "note": "M1425 preregistration; teacher/gate time included in candidate decision budget"},
            "source_revision": "M1425 source freeze v3",
            "source_freeze_sha256": m1425_freeze_sha,
            "evidence": ["ai-vault-scrabble/AI_Vault/experiments/M1425_production_transfer_preregistration.md",
                         "ai-vault-scrabble/AI_Vault/experiments/M1425_results.md",
                         "ai-vault-scrabble/AI_Vault/experiments/M1425_source_freeze_v3.json"],
            "note": "F-032 resolution: guard disabled in M1425 comparator was an intentional experiment-comparator configuration, not the historical champion; require explicit declared deviation in admission.",
        },
        "current_worktree_production": {
            "id": "current_worktree_production", "role": "current_production_engine_candidate",
            "status": current_status,
            "description": "Resolved defaults/config and fingerprints of the current worktree engine; foundation remediation work is in progress/unverified, so this is not a validated champion promotion.",
            "resolved_config": current_cfg,
            "runner_cli_defaults": snap["config"]["runner_cli_defaults"],
            "clock_policy": snap["clock_policy"],
            "ruleset": snap["ruleset"],
            "source_revision": snap["git"].get("head"),
            "worktree_status": snap["worktree_status"],
            "dirty_paths": snap["git"].get("dirty_paths") or [],
            "native_binary": snap["binary"],
            "native_source_newer_than_binary": snap["native_source_newer_than_binary"],
            "computed_fingerprint_sha256": snap["fingerprint_sha256"],
            "component_hashes": snap["component_hashes"],
            "deviations_from_historical_champion": current_diff_historical,
            "evidence": ["docs/research/foundation/REMEDIATION_REGISTER.json",
                         "docs/research/SESSION_CHECKPOINT.md"],
            "note": "Resolved from source AST + files/assets/deps; dirty worktree is unverified until remediation closure + independent verification.",
        },
        "current_worktree_experimental_baseline": {
            "id": "current_worktree_experimental_baseline", "role": "experimental_development_baseline",
            "status": current_status,
            "description": "Resolved current worktree defaults for future experiment comparators/controls; identity use requires admission and declared comparator deviations.",
            "resolved_config": current_cfg,
            "clock_policy": snap["clock_policy"],
            "source_revision": snap["git"].get("head"),
            "computed_fingerprint_sha256": snap["fingerprint_sha256"],
            "component_hashes": snap["component_hashes"],
            "evidence": ["docs/research/foundation/PRODUCTION_IDENTITIES.json"],
        },
        "best_unpromoted_candidate": {
            "id": "none_validated_current", "role": "best_unpromoted_candidate",
            "status": "no_validated_unpromoted_candidate",
            "description": "CHAMPION_REGISTRY names rollout_depth=2/generate_plays_best (EX-018/EX-019) but its match was invalid on wall time; no validated unpromoted candidate is asserted here.",
            "resolved_config": {"rollout_depth": 2, "candidate_generation": "generate_plays_best", "status": "invalid_wall_time_not_champion"},
            "evidence": ["ai-vault-scrabble/AI_Vault/CHAMPION_REGISTRY.md",
                         "ai-vault-scrabble/AI_Vault/experiments/EX-019_depth2_strength_results.md"],
        },
    }
    return {
        "schema": SCHEMA_IDENTITY, "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "generated_by": "docs/research/foundation/foundation_guard.py identity snapshot",
        "authority": "Read-only derived manifest; historical champion is not redefined; no engine changes.",
        "fingerprint_policy": "fingerprint_sha256 = hash of component_hashes(source,assets,binary,config,clock,rules,deps); component hashes capture file/asset content + resolved AST config + dependency versions.",
        "known_divergences": [
            {"field": "reject_score_sacrifice_override", "historical_champion": True,
             "m1425_comparator": m1425_cfg.get("reject_score_sacrifice_override"),
             "reason": "M1425 preregistration explicitly disabled score-sacrifice override for production comparator; this is a declared experiment comparator, not champion."}
        ],
        "identities": identities,
        "current_snapshot": snap,
    }


def load_manifest(root: Path, manifest_path: Path | None = None) -> dict | None:
    p = manifest_path or (root / "docs" / "research" / "foundation" / IDENTITY_NAME)
    if not p.is_file():
        return None
    return read_json(p)


def identity_check(root: Path, manifest_path: Path | None = None) -> dict[str, Any]:
    man = load_manifest(root, manifest_path)
    if not man:
        return {"ok": False, "status": "missing_manifest", "errors": ["identity manifest missing"]}
    stored = man.get("current_snapshot") or {}
    cur = build_current_snapshot(root)
    errors, diffs = [], []
    for comp in ("source", "assets", "binary", "config", "clock", "rules", "deps"):
        if stored.get("component_hashes", {}).get(comp) != cur["component_hashes"].get(comp):
            errors.append(f"component_changed:{comp}")
            diffs.append(comp)
    file_diffs = []
    for section in ("source_hashes", "asset_hashes"):
        old = stored.get(section) or {}
        new = cur.get(section) or {}
        for p in sorted(set(old) | set(new)):
            if old.get(p) != new.get(p):
                file_diffs.append({"section": section, "path": p,
                                   "status": "added" if p not in old else "removed" if p not in new else "changed"})
    status = "verified_match" if not errors else "drifted"
    if cur["native_source_newer_than_binary"]:
        status += "_native_binary_stale"
    return {
        "ok": not errors,
        "status": status,
        "stored_fingerprint_sha256": stored.get("fingerprint_sha256"),
        "current_fingerprint_sha256": cur["fingerprint_sha256"],
        "changed_components": diffs,
        "file_differences": file_diffs[:100],
        "missing_assets": cur.get("missing_assets"),
        "native_source_newer_than_binary": cur["native_source_newer_than_binary"],
        "worktree_status": cur["worktree_status"],
        "git_head": cur["git"].get("head"),
        "errors": errors,
        "identity_manifest": str(manifest_path) if manifest_path else str(root / "docs/research/foundation" / IDENTITY_NAME),
    }


# ---------------------------------------------------------------------------
# Seed ledger + verification cache + admission
# ---------------------------------------------------------------------------

def canonical_exp(value: Any) -> str | None:
    m = re.search(r"(?<![A-Za-z0-9])M[-_]?(\d{3,4}[A-Za-z]?)(?![0-9])", str(value or ""), re.I)
    return f"M{m.group(1).upper()}" if m else None


def load_seed_rows(root: Path) -> list[dict[str, Any]]:
    p = root / "docs" / "plan" / "benchmark-seeds.md"
    if not p.is_file():
        return []
    rows = []
    for ln, line in enumerate(p.read_text(encoding="utf-8-sig", errors="replace").splitlines(), start=1):
        if not line.lstrip().startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 4 or not cells[0].isdigit():
            continue
        try:
            start = int(cells[0])
            count = int(cells[1]) if cells[1].isdigit() else None
            end = int(cells[2]) if cells[2].isdigit() else (start + count - 1 if count else start)
        except ValueError:
            continue
        desc = " | ".join(cells[4:]) if len(cells) > 4 else ""
        rows.append({"start": start, "end": end, "status": cells[3], "description": desc,
                     "experiment": canonical_exp(desc), "line": ln})
    return rows


def check_seed_block(root: Path, exp: str | None, block: Any, allow_statuses: list[str] | None = None,
                     evidence_rank: int = 1) -> dict[str, Any]:
    if not block:
        if evidence_rank >= 8:
            return {"ok": False, "errors": ["seed_block required for production/external evidence levels"]}
        return {"ok": True, "warnings": ["no seed_block declared"], "errors": []}
    if not isinstance(block, dict):
        return {"ok": False, "errors": ["seed_block must be object"]}
    seeds: list[int] = []
    if isinstance(block.get("seeds"), list):
        try:
            seeds = [int(x) for x in block["seeds"]]
        except Exception:
            return {"ok": False, "errors": ["seed_block.seeds must be integers"]}
    elif "start" in block and "end" in block:
        try:
            a, b = int(block["start"]), int(block["end"])
            if b < a or b - a > 100000:
                return {"ok": False, "errors": ["invalid seed_block range"]}
            seeds = list(range(a, b + 1))
        except Exception:
            return {"ok": False, "errors": ["seed_block start/end must be integers"]}
    else:
        return {"ok": False, "errors": ["seed_block requires start+end or seeds"]}
    if len(set(seeds)) != len(seeds):
        return {"ok": False, "errors": ["duplicate seeds in seed_block"]}
    rows = load_seed_rows(root)
    allowed = set(allow_statuses or ["RESERVED_NOT_INVOKED"])
    errors, warnings = [], []
    exp_canon = canonical_exp(exp) if exp else None
    for seed in seeds:
        matches = [r for r in rows if r["start"] <= seed <= r["end"]]
        if not matches:
            errors.append(f"seed {seed} not found in ledger")
            continue
        valid = [r for r in matches if r["status"] in allowed and (not exp_canon or r["experiment"] == exp_canon or exp_canon in (r["description"] or ""))]
        if not valid:
            statuses = sorted({r["status"] for r in matches})
            exps = sorted({r["experiment"] for r in matches if r.get("experiment")})
            errors.append(f"seed {seed} not reserved for {exp or 'experiment'} in allowed statuses {sorted(allowed)} (found statuses={statuses}, experiments={exps})")
            if len(errors) > 8:
                errors.append("... further seed errors truncated"); break
    return {"ok": not errors, "errors": errors, "warnings": warnings, "seeds_checked": len(seeds)}


def load_register(root: Path, register_path: Path | None = None) -> dict[str, Any] | None:
    p = register_path or (root / "docs" / "research" / "foundation" / REGISTER_NAME)
    return read_json(p) if p.is_file() else None


def verify_register_structure(data: dict[str, Any], min_subsystems: int = 20) -> list[str]:
    errors = []
    if not isinstance(data, dict):
        return ["register not object"]
    if data.get("schema") != "mitsake-foundational-remediation-register/v1":
        errors.append("schema mismatch")
    statuses = set(data.get("status_vocabulary") or [])
    items = data.get("items")
    if not isinstance(items, list) or not items:
        return errors + ["items missing/empty"]
    req_item = ("id", "title", "requirement", "source_evidence", "affected_subsystem",
                "production_reachability", "severity", "owner", "dependencies", "status",
                "acceptance_criteria", "verification_procedure", "implementation_evidence",
                "independent_verification_evidence", "remaining_uncertainty",
                "regression_protection", "closure_or_deferral_justification")
    ids = set()
    for i, it in enumerate(items):
        if not isinstance(it, dict):
            errors.append(f"item[{i}] not object"); continue
        missing = [k for k in req_item if k not in it]
        if missing: errors.append(f"{it.get('id', i)} missing fields {missing}")
        ident = it.get("id")
        if not ident: errors.append(f"item[{i}] missing id")
        elif ident in ids: errors.append(f"duplicate id {ident}")
        else: ids.add(ident)
        if statuses and it.get("status") not in statuses: errors.append(f"{ident}: invalid status")
        if it.get("status") in {"RESOLVED_VERIFIED", "ALREADY_SATISFIED_VERIFIED", "NOT_APPLICABLE_VERIFIED"}:
            if not it.get("implementation_evidence") and not it.get("closure_or_deferral_justification"):
                errors.append(f"{ident}: closed without implementation evidence/justification")
            if not it.get("independent_verification_evidence"):
                errors.append(f"{ident}: closed without independent verification evidence")
        if it.get("status") == "DEFERRED_WITH_JUSTIFICATION" and not it.get("closure_or_deferral_justification"):
            errors.append(f"{ident}: deferred without justification")
    for it in items:
        if isinstance(it, dict):
            for dep in (it.get("dependencies") or []):
                if dep not in ids: errors.append(f"{it.get('id')}: missing dependency {dep}")
    subs = data.get("subsystems") or []
    req_sub = ("id", "name", "critical_invariants", "principal_dependencies", "verification_coverage",
               "unresolved_risks", "production_relevance")
    seen = set()
    for i, s in enumerate(subs):
        if not isinstance(s, dict): errors.append(f"subsystem[{i}] not object"); continue
        miss = [k for k in req_sub if k not in s]
        if miss: errors.append(f"subsystem[{i}] missing fields {miss}")
        sid = s.get("id")
        if not sid or sid in seen: errors.append(f"subsystem[{i}] duplicate/missing id")
        else: seen.add(sid)
    if len(seen) < min_subsystems:
        errors.append(f"subsystem coverage too small: {len(seen)}")
    for key in ("production_release_blockers", "active_experiment_restrictions", "reconciliation"):
        if key not in data: errors.append(f"missing top-level {key}")
    return errors


def load_verification_records(verification_dir: Path) -> list[dict[str, Any]]:
    if not verification_dir.is_dir():
        return []
    out = []
    for p in sorted(verification_dir.glob("*.json")):
        obj = read_json(p)
        if isinstance(obj, dict):
            obj["_path"] = str(p)
            out.append(obj)
    return out


def record_freshness(rec: dict[str, Any], component_hashes: dict[str, str]) -> tuple[str, list[str]]:
    """Return (fresh|stale|invalid, reasons)."""
    rec_hashes = rec.get("dependency_hashes") or {}
    deps = rec.get("depends_on") or list(rec_hashes)
    if not isinstance(deps, list) or not deps:
        return "invalid", ["record has no depends_on/dependency_hashes"]
    reasons = []
    for d in deps:
        if d not in rec_hashes:
            reasons.append(f"missing dependency hash for {d}")
        elif component_hashes.get(d) != rec_hashes.get(d):
            reasons.append(f"stale dependency {d}: {rec_hashes.get(d)} != {component_hashes.get(d)}")
    if reasons:
        return "stale", reasons
    if rec.get("schema") != SCHEMA_VERIFICATION:
        return "invalid", ["wrong verification schema"]
    if rec.get("status") not in ("pass", "fail"):
        return "invalid", [f"invalid status {rec.get('status')!r}"]
    if not rec.get("check_id"):
        return "invalid", ["missing check_id"]
    return "fresh", []


def restriction_applies(restriction: dict[str, Any], exp: str | None, mechanisms: list[str], rank: int,
                        blockers: list[str]) -> str | None:
    if not isinstance(restriction, dict):
        return None
    affected_exps = {canonical_exp(x) for x in (restriction.get("affected_experiments") or [])}
    if exp and canonical_exp(exp) in affected_exps:
        return f"restriction applies to experiment {canonical_exp(exp)}: {restriction.get('reason', restriction.get('restriction', ''))}"
    mech_text = " ".join(str(m).lower() for m in mechanisms)
    for am in restriction.get("affected_mechanisms") or []:
        if str(am).lower() in mech_text:
            return f"restriction applies to mechanism {am!r}: {restriction.get('reason', restriction.get('restriction', ''))}"
    return None


def admission_check(root: Path, manifest_file: Path, *, identities_path: Path | None = None,
                    verification_dir: Path | None = None, register_path: Path | None = None,
                    identity_check_result: dict | None = None) -> dict[str, Any]:
    errors, warnings, checks = [], [], []
    try:
        m = json.loads(manifest_file.read_text(encoding="utf-8-sig"))
    except Exception as exc:
        return {"ok": False, "schema": SCHEMA_ADMISSION, "errors": [f"cannot read manifest: {exc}"], "warnings": [], "checks": []}
    if not isinstance(m, dict):
        return {"ok": False, "schema": SCHEMA_ADMISSION, "errors": ["manifest must be object"], "warnings": [], "checks": []}
    exp = m.get("experiment_id")
    if not isinstance(exp, str) or not exp.strip():
        errors.append("missing experiment_id")
    stage = m.get("research_stage")
    lightweight_stage = stage in ("exploration", "mechanism_development")
    if stage is not None and stage not in ("exploration", "mechanism_development", "confirmation", "promotion"):
        errors.append(f"research_stage invalid: {stage!r}")
    level = m.get("evidence_level")
    rank = C.LEVEL_BY_ID.get(level, {}).get("rank", 0) if isinstance(level, str) else 0
    if level not in C.LEVEL_BY_ID:
        errors.append(f"unknown/missing evidence_level {level!r}")
    else:
        if lightweight_stage and rank >= 8:
            errors.append(
                f"stage misclassification/bypass: evidence_level {level!r} (rank {rank}) "
                "requires confirmation/promotion stage, not exploration/mechanism_development")
        ev = {"level": level, "claim": m.get("claim") or f"Admission evaluation for {exp}",
              "scope": f"experiment {exp}", "source": str(manifest_file),
              "limitations": m.get("limitations") or ["admission manifest scope only"],
              "claim_use": m.get("claim_use", "descriptive"),
              "artifact": m.get("preregistration") or m.get("statistical_registration", {}).get("path") if isinstance(m.get("statistical_registration"), dict) else m.get("preregistration")}
        v = C.validate_evidence_record(ev)
        if not v["ok"]:
            errors.extend(f"evidence_contract: {e}" for e in v["errors"])
    cur = build_current_snapshot(root)
    man = load_manifest(root, identities_path)
    if not man:
        errors.append("identity manifest missing; run identity snapshot --write")
        identities = {}
    else:
        identities = man.get("identities") or {}
    identity_id = m.get("identity")
    comp_id = m.get("comparator_identity")
    id_rec = identities.get(identity_id) if identity_id else None
    comp_rec = identities.get(comp_id) if comp_id else None

    # identity checks
    id_check = {"name": "identity", "ok": False, "details": {}}
    if not id_rec:
        if lightweight_stage and not identity_id:
            warnings.append("no identity declared; exploration/mechanism_development admission is diagnostic-only")
            id_check["ok"] = True
            id_check["details"] = {"declared": None, "note": "lightweight stage identity optional"}
        else:
            errors.append(f"unknown identity {identity_id!r}")
            id_check["details"] = {"declared": identity_id, "error": "unknown"}
    else:
        is_current = identity_id in ("current_worktree_production", "current_worktree_experimental_baseline")
        stored_fp = (man.get("current_snapshot") or {}).get("component_hashes") or {}
        if is_current:
            drift = [c for c in cur["component_hashes"] if stored_fp.get(c) != cur["component_hashes"].get(c)]
            if drift and lightweight_stage:
                warnings.append(f"identity drift in lightweight stage ({drift}); diagnostic-only admission")
                id_check["ok"] = True
                id_check["details"]["drift_components"] = drift
            elif drift:
                errors.append(f"identity drift vs manifest components: {drift}")
                id_check["details"]["drift_components"] = drift
            else:
                id_check["ok"] = True
        else:
            # Historical identity is allowed for documented/diagnostic work only,
            # not for production integration/strength claims.
            if rank >= 8:
                errors.append(f"historical identity {identity_id!r} cannot support rank>=8 evidence; use current verified identity")
            else:
                warnings.append(f"historical identity {identity_id!r} declared for low-rank/diagnostic work")
                id_check["ok"] = True
        id_check["details"].update({"declared": identity_id, "role": id_rec.get("role"),
                                    "status": id_rec.get("status")})
    checks.append(id_check)
    if comp_rec:
        if identity_id in ("current_worktree_production", "current_worktree_experimental_baseline"):
            diff = config_diff(id_rec.get("resolved_config") or {}, comp_rec.get("resolved_config") or {})
            if diff:
                declared = m.get("declared_config_differences") or []
                if isinstance(declared, list):
                    declared_keys = {str(x) for x in declared}
                elif isinstance(declared, dict):
                    declared_keys = set(declared)
                else:
                    declared_keys = set()
                missing_decl = [k for k in diff if k not in declared_keys]
                if missing_decl and not lightweight_stage:
                    errors.append(f"undeclared comparator config deviations: {missing_decl}")
                    checks.append({"name": "comparator_config", "ok": False, "details": {"diff": diff, "undeclared": missing_decl}})
                elif missing_decl:
                    warnings.append(f"comparator config deviations undeclared in lightweight stage: {missing_decl}")
                    checks.append({"name": "comparator_config", "ok": True, "details": {"diff": diff, "undeclared": missing_decl, "note": "lightweight_stage"}})
                else:
                    checks.append({"name": "comparator_config", "ok": True, "details": {"declared_differences": sorted(declared_keys)}})
            else:
                checks.append({"name": "comparator_config", "ok": True, "details": {"same_config": True}})
        else:
            checks.append({"name": "comparator_config", "ok": True, "details": {"comparator": comp_id,
                          "note": "historical comparator role; verify against register restrictions"}})
    else:
        if lightweight_stage and not comp_id:
            warnings.append("no comparator_identity declared; exploration/mechanism_development admission is diagnostic-only")
            checks.append({"name": "comparator_config", "ok": True, "details": {"declared": None, "note": "lightweight stage comparator optional"}})
        else:
            errors.append(f"unknown/missing comparator_identity {comp_id!r}")
            checks.append({"name": "comparator_config", "ok": False, "details": {"declared": comp_id}})

    # asset checks
    req_assets = m.get("required_assets") or []
    asset_errors = []
    for a in req_assets:
        a = str(a)
        present = any(a == k or a in k or k.endswith(a) for k in cur["asset_hashes"])
        if not present:
            asset_errors.append(f"required asset missing/unmatched: {a}")
    if asset_errors:
        errors.extend(asset_errors)
    checks.append({"name": "assets", "ok": not asset_errors, "details": {"required": req_assets,
                  "present": sorted(cur["asset_hashes"]), "missing_expected": cur["missing_assets"]}})

    # verification cache checks
    vdir = verification_dir or (root / "docs" / "research" / "foundation" / VERIFICATION_DIR_NAME)
    records = load_verification_records(vdir)
    rec_by_check: dict[str, list[tuple[dict, str, list[str]]]] = {}
    for r in records:
        st, why = record_freshness(r, cur["component_hashes"])
        rec_by_check.setdefault(str(r.get("check_id")), []).append((r, st, why))
    required_checks = m.get("required_checks") or []
    verify_results = []
    for chk in required_checks:
        candidates = rec_by_check.get(chk, [])
        fresh = [r for r, st, _ in candidates if st == "fresh"]
        failed = [r for r, st, _ in candidates if r.get("status") == "fail"]
        stale = [r for r, st, _ in candidates if st == "stale"]
        if fresh and not failed:
            verify_results.append({"check_id": chk, "ok": True, "status": "verified_cached",
                                   "record": fresh[-1].get("_path")})
        elif failed and not fresh:
            errors.append(f"verification check failed: {chk}")
            verify_results.append({"check_id": chk, "ok": False, "status": "failed",
                                   "record": failed[-1].get("_path")})
        elif stale:
            errors.append(f"verification check stale: {chk}")
            verify_results.append({"check_id": chk, "ok": False, "status": "stale",
                                   "record": stale[-1].get("_path")})
        else:
            errors.append(f"required verification check missing: {chk}")
            verify_results.append({"check_id": chk, "ok": False, "status": "missing"})
    checks.append({"name": "verification_cache", "ok": all(x["ok"] for x in verify_results),
                   "details": {"required": required_checks, "results": verify_results,
                               "records_total": len(records)}})

    # clock contract
    cc = m.get("clock_contract")
    clock_errors = []
    if not cc:
        if rank >= 8:
            clock_errors.append("clock_contract required for production integration/external levels")
        else:
            warnings.append("clock_contract not declared")
    elif not isinstance(cc, dict):
        clock_errors.append("clock_contract must be object")
    else:
        for k in ("requested_decision_ms", "audit_ceiling_ms", "internal_reserve_ms", "boundary"):
            if k not in cc or cc[k] in (None, ""):
                clock_errors.append(f"clock_contract.{k} required")
        if not clock_errors:
            try:
                req, ceil, resv = float(cc["requested_decision_ms"]), float(cc["audit_ceiling_ms"]), float(cc["internal_reserve_ms"])
                if req <= 0 or ceil < req:
                    clock_errors.append("clock_contract requires 0 < requested_decision_ms <= audit_ceiling_ms")
                if resv < 0 or resv >= req:
                    clock_errors.append("clock_contract reserve must satisfy 0 <= reserve < requested")
            except (TypeError, ValueError):
                clock_errors.append("clock_contract numeric fields invalid")
    if clock_errors:
        errors.extend(clock_errors)
    checks.append({"name": "clock_contract", "ok": not clock_errors, "details": {"contract": cc, "errors": clock_errors}})

    # statistical registration / dataset / output schema
    stat = m.get("statistical_registration")
    stat_errors = []
    if stat is not None:
        if not isinstance(stat, dict) or not stat.get("path"):
            stat_errors.append("statistical_registration requires path")
        else:
            sp = root / stat["path"]
            if not sp.is_file():
                stat_errors.append(f"statistical registration missing: {stat['path']}")
            elif stat.get("sha256") and sha_file(sp) != stat["sha256"]:
                stat_errors.append("statistical registration sha256 mismatch")
    elif rank >= 9:
        stat_errors.append("statistical preregistration required for external/replicated evidence")
    if stat_errors:
        errors.extend(stat_errors)
    checks.append({"name": "statistical_registration", "ok": not stat_errors, "details": {"declared": stat, "errors": stat_errors}})

    ds = m.get("dataset_split")
    ds_errors = []
    if ds is not None:
        if not isinstance(ds, dict):
            ds_errors.append("dataset_split must be object")
        else:
            if rank >= 7:
                for k in ("exploratory", "validation", "heldout"):
                    if not isinstance(ds.get(k), str) or not ds[k].strip():
                        ds_errors.append(f"dataset_split.{k} required")
            vals = [str(v) for v in ds.values() if isinstance(v, str) and v.strip()]
            if len(vals) != len(set(vals)):
                ds_errors.append("dataset_split partitions must be distinct")
    elif rank >= 7:
        ds_errors.append("dataset_split required for held-out/external evidence")
    if ds_errors:
        errors.extend(ds_errors)
    checks.append({"name": "dataset_split", "ok": not ds_errors, "details": {"split": ds, "errors": ds_errors}})

    # provenance / contamination (required for production integration and above)
    prov = m.get("provenance")
    prov_errors, prov_warnings = [], []
    if prov is None:
        if rank >= 8:
            prov_errors.append("provenance/contamination metadata required for production integration or stronger evidence")
        else:
            prov_warnings.append("provenance/contamination metadata not declared")
    elif not isinstance(prov, dict):
        prov_errors.append("provenance must be object")
    else:
        pv = C.validate_provenance_contamination(
            prov, rank=rank, claim_use=str(m.get("claim_use", "descriptive")))
        prov_errors.extend(pv["errors"])
        prov_warnings.extend(pv["warnings"])
        if pv["ok"] and isinstance(prov.get("artifacts"), dict):
            for art_path, expected in prov["artifacts"].items():
                if not isinstance(art_path, str) or not isinstance(expected, str):
                    continue
                fp = root / art_path
                if not fp.is_file():
                    prov_errors.append(f"provenance artifact missing: {art_path}")
                elif sha_file_cached(fp) != expected.lower():
                    prov_errors.append(f"provenance artifact hash mismatch: {art_path}")
    errors.extend(prov_errors)
    warnings.extend(prov_warnings)
    checks.append({"name": "provenance_contamination", "ok": not prov_errors,
                   "details": {"declared": isinstance(prov, dict), "errors": prov_errors,
                               "warnings": prov_warnings}})

    # early falsification plan
    fplan = m.get("falsification_plan")
    fp_errors = []
    if fplan is None:
        if rank >= 8:
            fp_errors.append("falsification_plan required for production integration or stronger evidence")
        else:
            warnings.append("no falsification_plan declared (early falsification not registered)")
    elif not isinstance(fplan, dict):
        fp_errors.append("falsification_plan must be object")
    else:
        for key in ("metric", "threshold", "decision_rule"):
            if fplan.get(key) in (None, "") or (isinstance(fplan.get(key), str) and not fplan.get(key).strip()):
                fp_errors.append(f"falsification_plan.{key} required")
    errors.extend(fp_errors)
    checks.append({"name": "falsification_plan", "ok": not fp_errors,
                   "details": {"declared": fplan, "errors": fp_errors}})

    out_schema = m.get("output_schema")
    schema_errors = []
    if out_schema is not None:
        if not isinstance(out_schema, dict) or not out_schema.get("name") or not isinstance(out_schema.get("required_fields"), list) or not out_schema.get("required_fields"):
            schema_errors.append("output_schema requires name + non-empty required_fields list")
    if schema_errors:
        errors.extend(schema_errors)
    checks.append({"name": "output_schema", "ok": not schema_errors, "details": {"schema": out_schema, "errors": schema_errors}})

    # seed availability
    seed_res = check_seed_block(root, exp, m.get("seed_block"), m.get("allow_seed_statuses"), rank)
    if not seed_res.get("ok"):
        errors.extend(seed_res.get("errors", []))
    warnings.extend(seed_res.get("warnings", []))
    checks.append({"name": "seed_block", "ok": seed_res.get("ok", False), "details": seed_res})

    # active restrictions / blockers
    reg = load_register(root, register_path)
    restrictions_hit = []
    reg_errors = []
    if not reg:
        warnings.append("foundation remediation register missing; restriction checks skipped")
    else:
        reg_errors = verify_register_structure(reg)
        if reg_errors:
            warnings.extend(f"register validation: {e}" for e in reg_errors[:5])
        exp_c = canonical_exp(exp) if exp else None
        mechs = m.get("mechanisms") or []
        for rst in reg.get("active_experiment_restrictions") or []:
            hit = restriction_applies(rst, exp, mechs if isinstance(mechs, list) else [str(mechs)], rank, reg.get("production_release_blockers") or [])
            if hit:
                restrictions_hit.append(hit)
        if restrictions_hit:
            errors.extend(f"active research restriction: {h}" for h in restrictions_hit)
        if rank >= 9 and reg.get("production_release_blockers"):
            errors.append(f"production release blockers are open: {reg.get('production_release_blockers')}")
        if rank >= 8 and (cur["worktree_status"] == "dirty" or cur["native_source_newer_than_binary"]):
            errors.append("rank>=8 production evidence requires clean/verified source and native binary matching source")
    checks.append({"name": "foundation_restrictions", "ok": not restrictions_hit and not (
        reg and rank >= 9 and reg.get("production_release_blockers")),
        "details": {"restrictions_hit": restrictions_hit,
                    "release_blockers": (reg or {}).get("production_release_blockers", [])}})

    # regression protection: any registered regression fails affirmative evidence
    regressions = [it.get("id") for it in ((reg or {}).get("items") or [])
                   if isinstance(it, dict) and it.get("status") == "REGRESSION_DETECTED"]
    reg_protect_ok = not (regressions and rank >= 6)
    if regressions:
        msg = f"remediation register has REGRESSION_DETECTED items: {regressions}"
        if rank >= 6:
            errors.append(msg)
        else:
            warnings.append(msg)
    checks.append({"name": "regression_protection", "ok": reg_protect_ok,
                   "details": {"regressions": regressions, "rank": rank}})

    # resources declared only
    rr = m.get("resource_requirements")
    res_warn = []
    if rr is not None:
        if not isinstance(rr, dict) or any(not isinstance(v, (int, float)) or v < 0 for v in rr.values()):
            errors.append("resource_requirements values must be non-negative numbers")
    else:
        res_warn.append("no resource_requirements declared")
    warnings.extend(res_warn)

    if not m.get("required_checks"):
        warnings.append("no required_checks declared; targeted checks not enforced")
    result = {
        "schema": SCHEMA_ADMISSION, "ok": not errors, "experiment_id": exp,
        "research_stage": stage or "confirmation_default",
        "admission_mode": "lightweight_exploration_or_development" if lightweight_stage else "strict_confirmation_or_promotion",
        "evidence_level": level, "claim_use": m.get("claim_use", "descriptive"),
        "identity": identity_id, "comparator_identity": comp_id,
        "current_fingerprint_sha256": cur["fingerprint_sha256"],
        "checks": checks, "warnings": warnings, "errors": errors,
        "reused_verification_records": len(records),
        "note": "Admission validates declared prerequisites and cached independent verification only; it does not execute tests or authorize engine changes.",
    }
    return result


# ---------------------------------------------------------------------------
# Health / ROI / scan
# ---------------------------------------------------------------------------

def iter_json_objects(text: str):
    out = []
    dec = json.JSONDecoder(); i = 0
    while i < len(text):
        while i < len(text) and text[i].isspace(): i += 1
        if i >= len(text): break
        try:
            obj, end = dec.raw_decode(text, i)
            if isinstance(obj, dict): out.append(obj)
            i = end
        except json.JSONDecodeError:
            nl = text.find("\n", i); i = len(text) if nl < 0 else nl + 1
    return out


def compute_roi(root: Path, verification_records: list[dict]) -> dict[str, Any]:
    p = root / "docs" / "research" / "EXPERIMENTS.jsonl"
    recs = []
    if p.is_file():
        recs = iter_json_objects(p.read_text(encoding="utf-8-sig", errors="replace"))
    counts = {}
    search_ms = 0.0
    search_records = 0
    for r in recs:
        out = str(r.get("outcome") or "").lower()
        if any(k in out for k in ("integrity stop", "infrastructure failure", "aborted", "blocked /")):
            cls = "invalid_or_aborted"
        elif any(k in out for k in ("gate passed", "screen passed", "advance to", "confirmation only", "pending")):
            cls = "pending_validation"
        elif any(k in out for k in ("no advance", "gate failed", "did not replicate", "regressed", "rejected")):
            cls = "no_advance"
        elif any(k in out for k in ("accepted", "adopted", "promoted")) and "no adoption" not in out and "no default" not in out:
            cls = "accepted"
        elif "inconclusive" in out:
            cls = "inconclusive"
        else:
            cls = "diagnostic_or_other"
        counts[cls] = counts.get(cls, 0) + 1
        m = r.get("metrics") if isinstance(r.get("metrics"), dict) else {}
        pair = [m.get(k) for k in ("game_total_search_ms_control", "game_total_search_ms_candidate")]
        if all(isinstance(x, (int, float)) for x in pair):
            search_ms += float(pair[0]) + float(pair[1]); search_records += 1
    vstatus = {}
    for r in verification_records:
        s = str(r.get("status", "unknown")); vstatus[s] = vstatus.get(s, 0) + 1
    return {
        "registered_experiments": len(recs),
        "outcome_counts": counts,
        "recorded_game_total_search_ms_sum": round(search_ms, 2),
        "records_with_search_time": search_records,
        "verification_records": len(verification_records),
        "verification_statuses": vstatus,
        "cautions": ["Counts/time are descriptive, not acceptance-rate targets; compute sum covers only records with explicit game-total search metrics, not wall-clock or inference cost.",
                     "Subscription/allowance and token telemetry remain in existing observability efficiency collectors."],
    }


def compute_health(root: Path, *, check_identity: bool = False) -> dict[str, Any]:
    reg = load_register(root)
    reg_errors = verify_register_structure(reg) if reg else ["remediation register missing"]
    items = (reg or {}).get("items") or []
    subsystems = (reg or {}).get("subsystems") or []
    man = load_manifest(root)
    cur = build_current_snapshot(root) if check_identity else None
    stored_components = ((man or {}).get("current_snapshot") or {}).get("component_hashes") or {}
    comparison_components = cur["component_hashes"] if cur else stored_components
    records = load_verification_records(root / "docs" / "research" / "foundation" / VERIFICATION_DIR_NAME)
    mapped: dict[str, list[dict]] = {}
    for rec in records:
        st, why = record_freshness(rec, comparison_components) if comparison_components else ("unknown", ["no identity component hashes"])
        rr = dict(rec); rr["_freshness"] = st; rr["_freshness_reasons"] = why
        for iid in rec.get("item_ids") or []:
            mapped.setdefault(str(iid), []).append(rr)
    reg_by_id = {it.get("id"): it for it in items if isinstance(it, dict)}
    item_statuses = []
    counts = {"verified": 0, "failed": 0, "unknown": 0, "stale": 0, "not_applicable": 0}
    active_blockers = []
    for it in items:
        if not isinstance(it, dict): continue
        ident = it.get("id"); rs = it.get("status")
        recs = mapped.get(ident, [])
        fresh_pass = [r for r in recs if r.get("_freshness") == "fresh" and r.get("status") == "pass"]
        fresh_fail = [r for r in recs if r.get("_freshness") == "fresh" and r.get("status") == "fail"]
        stale = [r for r in recs if r.get("_freshness") == "stale"]
        if rs == "NOT_APPLICABLE_VERIFIED":
            fstatus = "not_applicable"
        elif rs == "REGRESSION_DETECTED" or fresh_fail:
            fstatus = "failed"
        elif rs in ("RESOLVED_VERIFIED", "ALREADY_SATISFIED_VERIFIED"):
            if not it.get("independent_verification_evidence") or not fresh_pass:
                fstatus = "stale"
            else:
                fstatus = "verified"
        elif fresh_pass:
            # A passing independent check is recorded, but the item remains open
            # (unknown) until the remediation register is closed with evidence.
            fstatus = "unknown"
        elif stale:
            fstatus = "stale"
        else:
            fstatus = "unknown"
        counts[fstatus] += 1
        open_item = rs not in ("RESOLVED_VERIFIED", "ALREADY_SATISFIED_VERIFIED", "NOT_APPLICABLE_VERIFIED")
        if open_item and (ident in ((reg or {}).get("production_release_blockers") or []) or it.get("severity") in ("critical", "high")):
            if ident in ((reg or {}).get("production_release_blockers") or []):
                active_blockers.append(ident)
        item_statuses.append({
            "id": ident, "title": it.get("title"), "register_status": rs,
            "foundation_status": fstatus, "severity": it.get("severity"),
            "owner": it.get("owner"), "dependencies": it.get("dependencies") or [],
            "release_blocker": ident in ((reg or {}).get("production_release_blockers") or []),
            "acceptance_criteria": it.get("acceptance_criteria"),
            "verification_records": [{"check_id": r.get("check_id"), "status": r.get("status"),
                                      "freshness": r.get("_freshness"), "method": r.get("method"),
                                      "path": r.get("_path")} for r in recs],
            "implementation_evidence": it.get("implementation_evidence") or [],
            "independent_verification_evidence": it.get("independent_verification_evidence") or [],
            "remaining_uncertainty": it.get("remaining_uncertainty"),
        })
    sub_status = []
    for s in subsystems:
        if not isinstance(s, dict): continue
        sid = s.get("id")
        related = [x for x in item_statuses if x["id"] in SUBSYSTEM_ITEM_MAP.get(sid, ["FOUND-SUBSYSTEMS-10"])]
        sts = [x["foundation_status"] for x in related]
        if any(x == "failed" for x in sts): fs = "failed"
        elif any(x == "stale" for x in sts): fs = "stale"
        elif related and all(x in ("verified", "not_applicable") for x in sts): fs = "verified"
        else: fs = "unknown"
        sub_status.append({"id": sid, "name": s.get("name"), "foundation_status": fs,
                           "related_items": [x["id"] for x in related],
                           "critical_invariants": s.get("critical_invariants"),
                           "verification_coverage": s.get("verification_coverage"),
                           "unresolved_risks": s.get("unresolved_risks"),
                           "production_relevance": s.get("production_relevance")})
    id_summary = None
    id_drift = None
    if (man or {}).get("identities"):
        curr_id = ((man.get("identities") or {}).get("current_worktree_production") or {})
        id_summary = {
            "current_production_id": "current_worktree_production",
            "current_status": curr_id.get("status"),
            "fingerprint_sha256": ((man.get("current_snapshot") or {}).get("fingerprint_sha256")),
            "source_revision": curr_id.get("source_revision"),
            "worktree_status": curr_id.get("worktree_status"),
            "historical_champion": "historical_validated_champion",
            "external_match_comparator": "m1425_external_match_comparator",
            "experimental_baseline": "current_worktree_experimental_baseline",
            "best_unpromoted_candidate": "none_validated_current",
            "known_divergences": man.get("known_divergences") or [],
            "manifest_generated_at": man.get("generated_at"),
        }
    if check_identity and man:
        id_drift = identity_check(root)
    return {
        "schema": SCHEMA_HEALTH,
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "basis": "register + identity manifest + independent verification records; status categories only, no composite score",
        "register_validation": {"ok": not reg_errors, "errors": reg_errors[:20]},
        "status_vocabulary": ["verified", "failed", "unknown", "stale", "not_applicable"],
        "counts": counts,
        "production_release_blockers": (reg or {}).get("production_release_blockers") or [],
        "active_blockers": sorted(active_blockers),
        "active_experiment_restrictions": (reg or {}).get("active_experiment_restrictions") or [],
        "outstanding_remediation": [x["id"] for x in item_statuses if x["foundation_status"] not in ("verified", "not_applicable")],
        "items": item_statuses,
        "subsystems": sub_status,
        "production_identity": id_summary,
        "identity_drift": id_drift,
        "roi": compute_roi(root, records),
        "provenance": {
            "register": "docs/research/foundation/REMEDIATION_REGISTER.json",
            "identity": "docs/research/foundation/PRODUCTION_IDENTITIES.json",
            "verification_dir": "docs/research/foundation/verification/",
            "read_only": True,
        },
    }


CAPABILITY_INDEX_NAME = "CAPABILITY_DEPENDENCY_INDEX.json"
SCHEMA_CAPABILITY_INDEX = "mitsake-foundation-capability-index/v1"

FOUNDATION_LAYERS = [
    {"layer": 0, "id": "L0_normative_assets", "name": "Normative assets and rules facts",
     "purpose": "Lexicon/letter-distribution/rule facts that all higher layers depend on.",
     "depends_on": [],
     "capabilities": ["lexicon and asset hashing", "NWL23 ruleset metadata", "tile distribution/rules references"],
     "artifacts": ["mitsake/lexicons/nwl23.txt", ".tools/macondo-v1.0.8/unpacked/data/letterdistributions/english"],
     "verified_by": ["tile_conservation", "blank_scoring", "small_movegen_reference"]},
    {"layer": 1, "id": "L1_engine_semantics", "name": "Engine state, rules and search semantics",
     "purpose": "Canonical public state, tile conservation, atomic transitions, move generation, evaluation, search/exact semantics.",
     "depends_on": ["L0_normative_assets"],
     "capabilities": ["public-information canonicalization", "transactional transitions", "move generation",
                      "score/evaluation contracts", "exact-search proof semantics", "native/Python parity"],
     "artifacts": ["mitsake/scrabble_engine/", "mitsake/scrabble_native/src/"],
     "verified_by": ["info_set_canonical", "atomic_exchange", "small_movegen_reference", "validate_native_python_parity"]},
    {"layer": 2, "id": "L2_identity_config_clock", "name": "Authoritative identities, config and clock contracts",
     "purpose": "Separate historical champion, M1425 comparator, current production and experimental baseline; resolve F-032; declare budget boundaries.",
     "depends_on": ["L0_normative_assets", "L1_engine_semantics"],
     "capabilities": ["production identity snapshot/check", "declared config deviations", "clock contract validation"],
     "artifacts": ["docs/research/foundation/PRODUCTION_IDENTITIES.json", "docs/research/foundation/foundation_guard.py"],
     "verified_by": ["identity_check", "validate_clock_contract"]},
    {"layer": 3, "id": "L3_semantic_contracts", "name": "Semantic quantities and evidence levels",
     "purpose": "Prevent incompatible quantity comparison and unsupported evidence promotion; validate provenance/contamination.",
     "depends_on": ["L2_identity_config_clock"],
     "capabilities": ["10-level evidence ladder", "22 semantic quantity contracts", "provenance/contamination validator"],
     "artifacts": ["docs/research/foundation/contracts.py", "docs/research/foundation/SEMANTIC_CONTRACTS.json"],
     "verified_by": ["contracts unit/mutation tests"]},
    {"layer": 4, "id": "L4_independent_verification", "name": "Independent verification and regression protection",
     "purpose": "Pure reference validators/mutants plus read-only live probes keyed to dependency component hashes.",
     "depends_on": ["L0_normative_assets", "L1_engine_semantics", "L2_identity_config_clock", "L3_semantic_contracts"],
     "capabilities": ["pure independent validators", "tiny live engine probes", "dependency-keyed verification records",
                      "regression-detected admission block"],
     "artifacts": ["docs/research/foundation/foundation_checks.py", "docs/research/foundation/verification/"],
     "verified_by": ["foundation tests (fixtures + mutants)"]},
    {"layer": 5, "id": "L5_admission_controls", "name": "Dependency-aware admission and reuse",
     "purpose": "Fail-closed preflight for identities, assets, verification cache freshness, clock contract, seed ledger, statistical registration, provenance, early falsification and register restrictions/blockers.",
     "depends_on": ["L2_identity_config_clock", "L3_semantic_contracts", "L4_independent_verification",
                    "docs/plan/benchmark-seeds.md", "docs/research/foundation/REMEDIATION_REGISTER.json"],
     "capabilities": ["admission manifest validation", "dependency-keyed verification cache reuse/invalidation",
                      "active restriction/blocker enforcement", "seed block availability", "provenance/contamination checks",
                      "early falsification plan", "regression protection"],
     "artifacts": ["docs/research/foundation/foundation_guard.py admission"],
     "verified_by": ["admission fixture tests"]},
    {"layer": 6, "id": "L6_observability_roi", "name": "Foundation health, ROI, complexity and capability observability",
     "purpose": "Evidence-backed status categories without composite score, identity drift, descriptive ROI, static complexity findings, capability/dependency index.",
     "depends_on": ["L2_identity_config_clock", "L3_semantic_contracts", "L4_independent_verification", "L5_admission_controls"],
     "capabilities": ["foundation health snapshot", "identity drift detection", "ROI indicators", "complexity/duplication scan",
                      "capability/dependency index", "context/instruction hygiene checks and archive restore",
                      "observability dashboard Foundation tab"],
     "artifacts": ["docs/research/foundation/FOUNDATION_HEALTH.json", "docs/research/foundation/FOUNDATION_SCAN.json",
                   "docs/research/foundation/CAPABILITY_DEPENDENCY_INDEX.json", "observability/"],
     "verified_by": ["health/scan tests", "observability tests"]},
]

REUSED_RESEARCH_CAPABILITIES = [
    {"id": "remediation_register", "path": "docs/research/foundation/REMEDIATION_REGISTER.json",
     "owner": "main research agent", "role": "authoritative remediation items, blockers, restrictions",
     "reuse": "read-only consumed by admission/health/scan; not duplicated or modified by harness"},
    {"id": "reliability_gate", "path": "docs/research/reliability/",
     "owner": "existing research infrastructure", "role": "reliability records/gates/baseline failure exception",
     "reuse": "referenced for verification record conventions and risk-tiered checks; no parallel reliability system"},
    {"id": "persistence_supervisor", "path": "docs/research/persistence/",
     "owner": "existing persistence infrastructure", "role": "session continuity/supervisor state",
     "reuse": "consumed by observability; untouched by foundation guard"},
    {"id": "observability_dashboard", "path": "observability/",
     "owner": "harness engineering", "role": "read-only localhost operational/foundation visibility",
     "reuse": "extended with FoundationHealthCollector and Foundation health tab; no separate dashboard process"},
    {"id": "research_evidence", "path": "docs/research/tools/research_evidence.py",
     "owner": "harness engineering", "role": "FTS5 evidence/seed-ledger/status retrieval",
     "reuse": "query layer; foundation guard reads seed ledger directly for admission availability checks"},
    {"id": "position_lab", "path": "docs/research/tools/position_lab.py",
     "owner": "harness engineering", "role": "hidden-information-safe public position corpus",
     "reuse": "public-only diagnostic inputs for future checks; not a replacement for production invariants"},
    {"id": "harness_evaluation", "path": "docs/research/harness/evaluation/harness_eval.py",
     "owner": "harness engineering", "role": "deterministic harness intervention evaluation",
     "reuse": "extended to include foundation unit tests/results; no inference"},
    {"id": "vcs_policy", "path": "docs/research/workflow/VERSION_CONTROL_POLICY.md",
     "owner": "repository policy (committed separately)", "role": "Conventional Commits, authorship, staged-content hooks",
     "reuse": "enforced independently by .githooks/pre-commit and commit-msg; foundation docs/commits comply"},
    {"id": "context_hygiene", "path": "docs/research/context_hygiene/",
     "owner": "harness engineering", "role": "instruction authority/size/link/duplicate checks, skill consolidation, archive restore, untrusted-content scan, contamination register",
     "reuse": "wired into harness_eval and linked from root AGENTS/context map; no separate housekeeping agent"},
]


def build_capability_dependency_index(root: Path) -> dict[str, Any]:
    reg = load_register(root)
    items = []
    for it in (reg or {}).get("items") or []:
        if not isinstance(it, dict):
            continue
        items.append({"id": it.get("id"), "title": it.get("title"), "status": it.get("status"),
                      "severity": it.get("severity"), "depends_on": it.get("dependencies") or [],
                      "release_blocker": it.get("id") in ((reg or {}).get("production_release_blockers") or [])})
    vdir = root / "docs" / "research" / "foundation" / VERIFICATION_DIR_NAME
    vchecks = []
    for r in load_verification_records(vdir):
        vchecks.append({"check_id": r.get("check_id"), "status": r.get("status"),
                        "depends_on": r.get("depends_on") or [],
                        "item_ids": r.get("item_ids") or []})
    return {
        "schema": SCHEMA_CAPABILITY_INDEX,
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "authority": "Derived index; remediation register and production identities remain authoritative.",
        "layers": FOUNDATION_LAYERS,
        "reused_capabilities": REUSED_RESEARCH_CAPABILITIES,
        "remediation_dependencies": sorted(items, key=lambda x: str(x.get("id"))),
        "subsystem_item_map": SUBSYSTEM_ITEM_MAP,
        "verification_records": vchecks,
        "admission_controls": ["identity", "comparator_config", "assets", "verification_cache", "clock_contract",
                               "statistical_registration", "dataset_split", "provenance_contamination",
                               "falsification_plan", "output_schema", "seed_block", "foundation_restrictions",
                               "regression_protection", "resource_requirements"],
        "limitations": [
            "Index is descriptive/derived; it does not prove any capability works in production.",
            "Independent verification records are only as current as their dependency hashes; stale records fail closed.",
            "Harness never edits engine source, remediation register, or historical research evidence.",
        ],
    }


def scan_complexity(root: Path) -> dict[str, Any]:
    findings = []
    # duplicate panel tools normalized by experiment/seed digits
    scripts = root / "mitsake" / "scripts"
    groups: dict[str, list[str]] = {}
    if scripts.is_dir():
        for p in sorted(scripts.glob("m*_panel_tools.py")):
            t = p.read_text(encoding="utf-8", errors="replace")
            t = re.sub(r"M\d+", "M#", t); t = re.sub(r"m\d+", "m#", t)
            t = re.sub(r"\b\d{5,}\b", "#", t)
            groups.setdefault(sha_text(t), []).append(p.name)
    for h, files in groups.items():
        if len(files) > 1:
            findings.append({"id": "duplicate_panel_tools", "category": "duplicate_implementation",
                             "severity": "warn", "key": h[:12], "files": files,
                             "message": f"{len(files)} panel_tools scripts are near-duplicates after normalizing experiment ids/seeds",
                             "recommendation": "Consider a shared tested toolkit in a future experiment phase; do not rewrite frozen historical scripts."})
    # argparse options declared but never referenced as attributes
    p = scripts / "ex043_macondo_panel.py"
    if p.is_file():
        t = p.read_text(encoding="utf-8", errors="replace")
        try:
            tree = ast.parse(t)
            used_attrs = {n.attr for n in ast.walk(tree) if isinstance(n, ast.Attribute)
                          and isinstance(n.value, ast.Name) and n.value.id in ("args", "ns")}
            unused = []
            for node in ast.walk(tree):
                if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "add_argument":
                    if not node.args or not isinstance(node.args[0], ast.Constant) or not isinstance(node.args[0].value, str):
                        continue
                    flag = node.args[0].value
                    if not flag.startswith("--"):
                        continue
                    dest = None
                    for kw in node.keywords:
                        if kw.arg == "dest" and isinstance(kw.value, ast.Constant):
                            dest = str(kw.value.value)
                    if not dest:
                        dest = flag.lstrip("-").replace("-", "_")
                    if dest not in used_attrs:
                        # allow hidden argparse dest patterns via getattr
                        if f'"{dest}"' not in t and f"'{dest}'" not in t and f".{dest}" not in t:
                            unused.append({"flag": flag, "dest": dest, "line": getattr(node, "lineno", None)})
            if unused:
                findings.append({"id": "cli_options_not_referenced", "category": "stale_or_unused_configuration",
                                 "severity": "info", "file": "mitsake/scripts/ex043_macondo_panel.py",
                                 "options": unused,
                                 "message": f"{len(unused)} argparse options not referenced as parsed attributes in the runner; review for inert/unsupported flags",
                                 "recommendation": "Static heuristic; verify parser dest propagation before changing/removing any flag."})
        except SyntaxError:
            pass
    # champion registry / identity divergence or stale definition
    man = load_manifest(root)
    if man:
        ids = man.get("identities") or {}
        hist = (ids.get("historical_validated_champion") or {}).get("resolved_config") or {}
        m1425 = (ids.get("m1425_external_match_comparator") or {}).get("resolved_config") or {}
        diff = config_diff(hist, m1425)
        if diff:
            declared = {d.get("field") for d in (man.get("known_divergences") or []) if isinstance(d, dict)}
            undeclared = [k for k in diff if k not in declared]
            findings.append({"id": "historical_vs_m1425_divergence", "category": "config_identity",
                             "severity": "warn" if undeclared else "info",
                             "fields": diff, "undeclared": undeclared,
                             "message": "Historical champion and M1425 comparator differ in resolved configuration" + ("; undeclared fields exist" if undeclared else " (declared in identity manifest)."),
                             "recommendation": "Keep roles explicit; use authoritative PRODUCTION_IDENTITIES.json rather than prose registry alone."})
        cur = ((man.get("current_snapshot") or {}).get("binary") or {})
        if man.get("current_snapshot", {}).get("native_source_newer_than_binary"):
            findings.append({"id": "native_binary_stale_vs_source", "category": "binary_identity",
                             "severity": "warn", "binary": cur,
                             "message": "Native source is newer than installed extension; compiled binary may not represent current source.",
                             "recommendation": "Rebuild extension and rerun independent parity/verification before timed panels."})
    # champion registry stale vs identity
    champ = root / "ai-vault-scrabble" / "AI_Vault" / "CHAMPION_REGISTRY.md"
    if champ.is_file():
        txt = champ.read_text(encoding="utf-8", errors="replace")
        if "Updated: 2026-10-16" in txt:
            findings.append({"id": "champion_registry_dated", "category": "stale_documentation",
                             "severity": "info", "file": "ai-vault-scrabble/AI_Vault/CHAMPION_REGISTRY.md",
                             "message": "Human champion registry text is dated 2026-10-16 and contains historical revision/hashes; use machine-readable PRODUCTION_IDENTITIES.json for current identities.",
                             "recommendation": "Preserve historical registry; do not silently rewrite; cross-check identities before claims."})
    reg = load_register(root)
    if reg:
        open_blockers = reg.get("production_release_blockers") or []
        if open_blockers:
            findings.append({"id": "open_foundation_release_blockers", "category": "research_integrity",
                             "severity": "warn", "blockers": open_blockers,
                             "message": f"{len(open_blockers)} production release blockers remain open in remediation register.",
                             "recommendation": "Follow remediation register; do not make production/strength claims until relevant prerequisites verified."})
    return {"schema": "mitsake-foundation-scan/v1", "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "findings": findings, "read_only": True,
            "note": "Static/deterministic findings only; no files modified/deleted."}


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def add_root(p):
    p.add_argument("--root", default=os.environ.get("MITSAKE_ROOT", str(ROOT_DEFAULT)))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("identity"); add_root(p)
    p.add_argument("action", choices=["snapshot", "check", "show"])
    p.add_argument("--manifest", default=None)
    p.add_argument("--write", action="store_true")
    p.add_argument("--json", action="store_true")
    p = sub.add_parser("admission"); add_root(p)
    p.add_argument("--manifest", required=True)
    p.add_argument("--identities", default=None)
    p.add_argument("--verification-dir", default=None)
    p.add_argument("--register", default=None)
    p.add_argument("--json", action="store_true")
    p = sub.add_parser("health"); add_root(p)
    p.add_argument("--identity-manifest", default=None)
    p.add_argument("--check-identity", action="store_true")
    p.add_argument("--write", action="store_true")
    p.add_argument("--json", action="store_true")
    p = sub.add_parser("scan"); add_root(p)
    p.add_argument("--json", action="store_true")
    p = sub.add_parser("capabilities"); add_root(p)
    p.add_argument("--write", action="store_true")
    p.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    root = Path(args.root).resolve()
    if args.cmd == "identity":
        man_path = Path(args.manifest).resolve() if args.manifest else root / "docs" / "research" / "foundation" / IDENTITY_NAME
        if args.action == "snapshot":
            man = build_identity_manifest(root)
            if args.write:
                write_json(man_path, man)
            summary = {"ok": True, "written": str(man_path) if args.write else None,
                       "fingerprint_sha256": man["current_snapshot"]["fingerprint_sha256"],
                       "identities": {k: {"id": v.get("id"), "status": v.get("status"), "role": v.get("role")}
                                      for k, v in man["identities"].items()},
                       "worktree_status": man["current_snapshot"]["worktree_status"],
                       "native_source_newer_than_binary": man["current_snapshot"]["native_source_newer_than_binary"],
                       "known_divergences": man["known_divergences"]}
            print(json.dumps(man if args.json else summary, indent=2, ensure_ascii=False))
            return 0
        if args.action == "check":
            out = identity_check(root, man_path)
            print(json.dumps(out, indent=2) if args.json or not out.get("ok") else
                  f"{out['status']} fingerprint={out['current_fingerprint_sha256'][:12]} components_changed={out['changed_components']} files={len(out['file_differences'])} native_binary_stale={out['native_source_newer_than_binary']}")
            return 0 if out["ok"] else 1
        man = load_manifest(root, man_path)
        print(json.dumps(man, indent=2) if args.json else json.dumps(
            {k: {"role": v.get("role"), "status": v.get("status"), "fingerprint": v.get("computed_fingerprint_sha256")}
             for k, v in ((man or {}).get("identities") or {}).items()}, indent=2))
        return 0 if man else 2
    if args.cmd == "admission":
        out = admission_check(root, Path(args.manifest).resolve(),
                              identities_path=Path(args.identities).resolve() if args.identities else None,
                              verification_dir=Path(args.verification_dir).resolve() if args.verification_dir else None,
                              register_path=Path(args.register).resolve() if args.register else None)
        print(json.dumps(out, indent=2) if args.json or not out["ok"] else
              f"ADMIT {out['experiment_id']} level={out['evidence_level']} identity={out['identity']} checks={len(out['checks'])} warnings={len(out['warnings'])}")
        return 0 if out["ok"] else 1
    if args.cmd == "health":
        out = compute_health(root, check_identity=args.check_identity)
        if args.write:
            write_json((Path(args.identity_manifest).parent if args.identity_manifest else root / "docs" / "research" / "foundation") / HEALTH_NAME, out)
        if args.json:
            print(json.dumps(out, indent=2, ensure_ascii=False))
        else:
            print(f"foundation health: counts={out['counts']} blockers={out['production_release_blockers']} "
                  f"open_items={len(out['outstanding_remediation'])} identity={((out['production_identity'] or {}).get('current_status'))}")
            for it in out["items"]:
                print(f"  {it['id']:22s} {it['foundation_status']:14s} register={it['register_status']} severity={it['severity']}")
            print(f"ROI: experiments={out['roi']['registered_experiments']} outcomes={out['roi']['outcome_counts']}")
        return 0
    if args.cmd == "scan":
        out = scan_complexity(root)
        if args.json:
            print(json.dumps(out, indent=2, ensure_ascii=False))
        else:
            print(f"scan findings={len(out['findings'])}")
            for f in out["findings"]:
                print(f"- [{f['severity']}] {f['id']}: {f['message']}")
        return 0
    if args.cmd == "capabilities":
        out = build_capability_dependency_index(root)
        if args.write:
            write_json(root / "docs" / "research" / "foundation" / CAPABILITY_INDEX_NAME, out)
        if args.json:
            print(json.dumps(out, indent=2, ensure_ascii=False))
        else:
            print(f"capability index: layers={len(out['layers'])} reused={len(out['reused_capabilities'])} "
                  f"remediation_items={len(out['remediation_dependencies'])} "
                  f"verification_records={len(out['verification_records'])} written={bool(args.write)}")
        return 0
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
