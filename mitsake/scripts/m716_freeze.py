"""Freeze M716 preregistered sources, training data, models, runtime, and binary."""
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
OUT = EXP / "M-716_implementation_freeze.json"
TIER1 = EXP / "M-716_tier1_validation.json"
MODEL = EXP / "M-716_contextual_model_freeze.json"
INPUTS = [
    "docs/spec/RESEARCH-DIVERSITY-POLICY.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-715_disposition.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-715_post_disposition_three_family_slate.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-716_contextual_action_value_preregistration.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-714_implementation_freeze.json",
    "ai-vault-scrabble/AI_Vault/experiments/M-714_model_freeze.json",
    "ai-vault-scrabble/AI_Vault/experiments/M-714_development_cohort.json",
    "ai-vault-scrabble/AI_Vault/experiments/M-714_development_results.json",
    "ai-vault-scrabble/AI_Vault/experiments/M-716_contextual_model_freeze.json",
    "mitsake/scrabble_engine/m714_value_distillation.py",
    "mitsake/scrabble_engine/m716_contextual_value.py",
    "mitsake/tests/test_m714_value_distillation.py",
    "mitsake/tests/test_m716_contextual_value.py",
    "mitsake/scripts/m310_candidate_audit.py",
    "mitsake/scripts/m716_tier1.py",
    "mitsake/scripts/m716_train_model.py",
    "mitsake/scripts/m716_freeze.py",
    "mitsake/scripts/m716_collect_states.py",
    "mitsake/scripts/m716_run.py",
    "mitsake/scripts/m716_analyze.py",
    "mitsake/scrabble_engine/native_bridge.py",
    "mitsake/scrabble_engine/game.py",
    "mitsake/scrabble_engine/board.py",
    "mitsake/scrabble_engine/moves.py",
    "mitsake/scrabble_engine/agents.py",
    "mitsake/scrabble_engine/evaluate.py",
    "mitsake/scrabble_engine/lexicon.py",
    "mitsake/scrabble_engine/tiles.py",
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


def main():
    if OUT.exists():
        raise SystemExit("refusing to overwrite M716 implementation freeze")
    expected_py = (ROOT / "mitsake" / ".venv" / "Scripts" / "python.exe").resolve()
    if Path(sys.executable).resolve() != expected_py:
        raise SystemExit(f"M716 freeze must use {expected_py}")
    tier = json.loads(TIER1.read_text(encoding="utf-8")); tb = dict(tier)
    th = tb.pop("validation_sha256", None)
    if tier.get("status") != "PASS" or th != canonical_sha(tb):
        raise SystemExit("M716 Tier1 missing or checksum invalid")
    if validate_panel_seeds(7160201, 300):
        raise SystemExit(validate_panel_seeds(7160201, 300))
    model = json.loads(MODEL.read_text(encoding="utf-8")); mb = dict(model)
    model_hash = mb.pop("model_sha256", None)
    if model_hash != canonical_sha(mb) or model.get("heldout_accessed") is not False:
        raise SystemExit("M716 contextual model freeze invalid or target-accessed")
    if model.get("training_roots") != 40 or model.get("training_actions") != 480:
        raise SystemExit("M716 training model has unexpected source size")
    m714 = json.loads((EXP / "M-714_model_freeze.json").read_text(encoding="utf-8"))
    model_body = dict(m714); embedded = model_body.pop("model_sha256", None)
    if embedded != canonical_sha(model_body) or model.get("source_results_sha256") != json.loads(
            (EXP / "M-714_development_results.json").read_text(encoding="utf-8"))["results_sha256"]:
        raise SystemExit("M716 training lineage is not frozen M714 development only")
    native_spec = importlib.util.find_spec("scrabble_native.scrabble_native")
    if native_spec is None or not native_spec.origin:
        raise SystemExit("loaded native extension unresolved")
    native = Path(native_spec.origin).resolve()
    missing = [name for name in INPUTS if not (ROOT / name).is_file()]
    if missing:
        raise SystemExit(f"M716 freeze input missing: {missing}")
    files = [{"path": name, "bytes": (ROOT/name).stat().st_size,
              "sha256": file_sha(ROOT/name)} for name in INPUTS]
    files.append({"path": str(native), "bytes": native.stat().st_size,
                  "sha256": file_sha(native), "kind": "loaded_native_extension"})
    packages = {}
    for package in ("numpy", "pytest", "maturin", "pyo3"):
        try: packages[package] = importlib.metadata.version(package)
        except importlib.metadata.PackageNotFoundError: packages[package] = None
    rustc = subprocess.run(["rustc", "--version"], capture_output=True, text=True, check=True).stdout.strip()
    doc = {"experiment": "M716", "status": "FROZEN_PRE_COLLECTION",
           "primary_family": "Evaluation, utility, and learned value/policy models",
           "family_streak": 1, "seed_frame": [7160201, 7160500],
           "root_quota": 20, "max_source_games": 300,
           "candidate_count": 12, "reference_worlds_per_action": 128,
           "calls_per_root": 1536, "root_cap_seconds": 180,
           "split_cap_seconds": 14400, "ridge_alpha": 10.0,
           "interaction_count": 8, "m714_training_results_sha256": model["source_results_sha256"],
           "m716_model_embedded_sha256": model_hash,
           "m716_model_file_sha256": file_sha(MODEL),
           "m714_additive_model_embedded_sha256": embedded,
           "m714_additive_model_file_sha256": file_sha(EXP / "M-714_model_freeze.json"),
           "tier1_validation_sha256": th, "python_executable": str(expected_py),
           "python_version": sys.version, "platform": platform.platform(),
           "rustc": rustc, "packages": packages,
           "lexicon_path": str((ROOT/"mitsake"/"lexicons"/"nwl23.txt").resolve()),
           "loaded_native_extension": str(native), "native_sha256": file_sha(native),
           "git_head": subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT,
                                       capture_output=True, text=True, check=True).stdout.strip(),
           "worktree_dirty": True, "frozen_files": files,
           "heldout_or_m715_values_used_for_training": False,
           "no_strength_or_production_promotion": True}
    doc["freeze_sha256"] = canonical_sha(doc)
    OUT.write_text(json.dumps(doc, indent=2)+"\n", encoding="utf-8")
    print(json.dumps({"status": doc["status"], "freeze_sha256": doc["freeze_sha256"],
                      "frozen_file_count": len(files), "contextual_model_sha256": model_hash,
                      "native_sha256": doc["native_sha256"]}, indent=2))


if __name__ == "__main__":
    main()
