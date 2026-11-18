"""Freeze M725 implementation and runtime inputs before seed reservation."""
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
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
OUT = EXP / "M-725_implementation_freeze.json"
TIER1 = EXP / "M-725_tier1_validation.json"
PROBE = EXP / "M-725_runtime_probe.json"
MODEL = EXP / "M-704_selected_model_freeze.json"
M704_FREEZE = EXP / "M-704_implementation_freeze.json"
SOURCES = [
    "docs/spec/RESEARCH-DIVERSITY-POLICY.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-724_disposition.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-724_post_disposition_three_family_slate.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-725_prequential_profile_posterior_preregistration.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-725_amendment_01.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-725_amendment_02.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-725_amendment_03.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-725_tier1_validation.json",
    "ai-vault-scrabble/AI_Vault/experiments/M-725_runtime_probe.json",
    "ai-vault-scrabble/AI_Vault/experiments/M-704_selected_model_freeze.json",
    "ai-vault-scrabble/AI_Vault/experiments/M-704_implementation_freeze.json",
    "mitsake/pyproject.toml",
    "mitsake/scrabble_engine/m725_profile_posterior.py",
    "mitsake/scrabble_engine/macondo_match.py",
    "mitsake/scripts/m725_score.py",
    "mitsake/scripts/m725_tier1.py",
    "mitsake/scripts/m725_collect.py",
    "mitsake/scripts/m725_runtime_probe.py",
    "mitsake/scripts/m725_freeze.py",
    "mitsake/scripts/ex043_macondo_panel.py",
    "mitsake/scripts/m632_score_phase_policy.py",
    "mitsake/scrabble_engine/benchmark_seeds.py",
    "mitsake/scrabble_engine/lexicon.py",
    "mitsake/scrabble_engine/agents.py",
    "mitsake/scrabble_engine/native_bridge.py",
    "mitsake/scripts/run_bench_external.py",
    "mitsake/tests/test_m725_profile_posterior.py",
]
BINARY_PATHS = [
    ".tools/macondo-v0.13.9/macondo.exe",
    ".tools/macondo-cgp-bot-v0.13.9-cgo-1p2.exe",
    ".tools/macondo-v0.13.9/data/lexica/gaddag/NWL23.klv2",
    ".tools/macondo-v0.13.9/data/lexica/gaddag/NWL23.kwg",
    ".tools/onnxruntime-v1.29.1/onnxruntime-win-x64-1.29.1/lib/onnxruntime.dll",
    "mitsake/lexicons/nwl23.txt",
]


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical_sha(value: dict) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def checked(path: Path, status: str, key: str) -> dict:
    doc = json.loads(path.read_text(encoding="utf-8")); body = dict(doc)
    claimed = body.pop(key, None)
    if doc.get("status") != status or claimed != canonical_sha(body):
        raise RuntimeError(f"M725 {path.name} checksum/status invalid")
    return doc


def main() -> None:
    if OUT.exists():
        raise FileExistsError("refusing to overwrite M725 implementation freeze")
    expected_python = (ROOT / "mitsake" / ".venv" / "Scripts" / "python.exe").resolve()
    if Path(sys.executable).resolve() != expected_python:
        raise SystemExit(f"M725 freeze requires {expected_python}")
    tier = checked(TIER1, "PASS_PRE_DATA_TIER1", "tier1_sha256")
    probe = checked(PROBE, "PASS", "probe_sha256")
    if probe.get("fixture_seeds_retired") != [7250001, 7250002] or probe.get("target_seeds_reserved"):
        raise SystemExit("M725 runtime probe does not authorize target freeze")
    if tier.get("preregistration_sha256") != sha(EXP / "M-725_prequential_profile_posterior_preregistration.md"):
        raise SystemExit("M725 Tier1 is stale against the preregistration")
    model = json.loads(MODEL.read_text(encoding="utf-8")); model_body = dict(model)
    model_hash = model_body.pop("model_freeze_sha256", None)
    if model_hash != canonical_sha(model_body) or model_hash != tier.get("selected_model_sha256"):
        raise SystemExit("M725 M704 selected model hash mismatch")
    inherited = json.loads(M704_FREEZE.read_text(encoding="utf-8"))
    if inherited.get("status") != "FROZEN_PRE_COLLECTION":
        raise SystemExit("M725 inherited M704 implementation freeze invalid")
    inherited_source_deviations = []
    for rel, expected in inherited.get("source_sha256", {}).items():
        path = ROOT / rel
        if path.is_file() and sha(path) != expected:
            if rel == "mitsake/scripts/ex043_macondo_panel.py":
                inherited_source_deviations.append({
                    "path": rel, "M704_sha256": expected, "M725_sha256": sha(path),
                    "audit": "diff is additive argparse choices/help only; M725 invokes the same frozen flags and defaults",
                })
            else:
                raise SystemExit(f"M725 inherited M704 frozen source changed: {rel}")

    frozen_files = []
    for rel in SOURCES:
        path = ROOT / rel
        if not path.is_file():
            raise SystemExit(f"M725 freeze input missing: {rel}")
        frozen_files.append({"path": rel, "bytes": path.stat().st_size, "sha256": sha(path)})
    binary_files = []
    for rel in BINARY_PATHS:
        path = ROOT / rel
        if not path.is_file():
            raise SystemExit(f"M725 pinned binary missing: {rel}")
        binary_files.append({"path": rel, "bytes": path.stat().st_size, "sha256": sha(path)})
    import scrabble_native
    extension = Path(scrabble_native.__file__).resolve()
    exports = ("last_depth2_root_movegen_ms", "last_depth2_cvar_diagnostics")
    if any(not hasattr(scrabble_native, name) for name in exports):
        raise SystemExit("M725 native extension exports missing")
    git = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True, check=True)
    status = subprocess.run(["git", "status", "--short"], cwd=ROOT, capture_output=True, text=True, check=True)
    freeze = {
        "experiment": "M725", "status": "FROZEN_PRE_COLLECTION",
        "primary_family": "Data/opponent characterization", "preregistration_status": "FROZEN",
        "tier1_sha256": tier["tier1_sha256"], "runtime_probe_sha256": probe["probe_sha256"],
        "selected_model_sha256": model_hash,
        "seed_ranges": {profile: [base, base + 19] for profile, base in (("macondo-hasty", 20296718),
                                                                             ("macondo-simming", 20296738))},
        "fixture_seeds_retired": [7250001, 7250002],
        "source_sha256": {item["path"]: item["sha256"] for item in frozen_files},
        "inherited_M704_source_deviations": inherited_source_deviations,
        "frozen_files": frozen_files, "binary_files": binary_files,
        "native_extension_path": str(extension), "native_extension_sha256": sha(extension),
        "native_exports_verified": list(exports),
        "python_executable": str(Path(sys.executable).resolve()),
        "python_version": platform.python_version(),
        "numpy_version": importlib.metadata.version("numpy"),
        "macondo_version": "v0.13.9+NWL23.kwg+cgp-bot",
        "search_config": {"trials": 8, "candidates": 12, "rollout_depth": 2,
                           "rollout_depth_ms_cap": 1200, "candidate_pool": "equity_score_union",
                           "reply_eval": "max_score", "rollout_utility": "legacy"},
        "per_profile_games": 20, "wall_cap_seconds": 7200,
        "git_head": git.stdout.strip(), "git_worktree_dirty": bool(status.stdout.strip()),
        "target_collection_started": False,
    }
    freeze["freeze_sha256"] = canonical_sha(freeze)
    OUT.write_text(json.dumps(freeze, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": freeze["status"], "freeze_sha256": freeze["freeze_sha256"],
                      "frozen_files": len(frozen_files), "binary_files": len(binary_files)}, indent=2))


if __name__ == "__main__":
    main()
