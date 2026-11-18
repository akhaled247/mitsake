"""Freeze M715 scripts, champion source/configuration, M714 model and native runtime."""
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
OUT = EXP / "M-715_implementation_freeze.json"
TIER1 = EXP / "M-715_tier1_validation.json"
MODEL = EXP / "M-714_model_freeze.json"
INPUTS = [
    "docs/spec/RESEARCH-DIVERSITY-POLICY.md",
    "ai-vault-scrabble/AI_Vault/CHAMPION_REGISTRY.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-715_frozen_value_model_policy_transfer_preregistration.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-715_external_research_audit.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-715_preseed_eligibility_amendment_01.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-714_post_disposition_three_family_slate.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-714_implementation_freeze.json",
    "ai-vault-scrabble/AI_Vault/experiments/M-714_model_freeze.json",
    "mitsake/scripts/m715_tier1.py",
    "mitsake/scripts/m715_freeze.py",
    "mitsake/scripts/m715_collect_roots.py",
    "mitsake/scripts/m715_run.py",
    "mitsake/scripts/m715_analyze.py",
    "mitsake/scripts/m310_candidate_audit.py",
    "mitsake/scrabble_engine/agents.py",
    "mitsake/scrabble_engine/game.py",
    "mitsake/scrabble_engine/board.py",
    "mitsake/scrabble_engine/moves.py",
    "mitsake/scrabble_engine/evaluate.py",
    "mitsake/scrabble_engine/lexicon.py",
    "mitsake/scrabble_engine/tiles.py",
    "mitsake/scrabble_engine/m714_value_distillation.py",
    "mitsake/scrabble_engine/native_bridge.py",
    "mitsake/scrabble_native/src/lib.rs",
    "mitsake/scrabble_native/src/search.rs",
    "mitsake/lexicons/nwl23.txt",
]


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha_file(path: Path) -> str:
    return sha(path.read_bytes())


def main() -> None:
    if OUT.exists():
        raise SystemExit("refusing to overwrite M715 implementation freeze")
    py = (ROOT / "mitsake" / ".venv" / "Scripts" / "python.exe").resolve()
    if Path(sys.executable).resolve() != py:
        raise SystemExit(f"run freeze from repository venv {py}")
    tier1 = json.loads(TIER1.read_text(encoding="utf-8")); tb = dict(tier1)
    th = tb.pop("validation_sha256", None)
    if tier1.get("status") != "PASS" or th != sha(json.dumps(tb, sort_keys=True, separators=(",", ":")).encode()):
        raise SystemExit("M715 Tier1 artifact absent or checksum invalid")
    for base, count in ((7150201, 300),):
        err = validate_panel_seeds(base, count)
        if err:
            raise SystemExit(err)
    model_doc = json.loads(MODEL.read_text(encoding="utf-8")); mb = dict(model_doc)
    model_embedded = mb.pop("model_sha256", None)
    if model_embedded != hashlib.sha256(json.dumps(mb, sort_keys=True, separators=(",", ":")).encode()).hexdigest():
        raise SystemExit("M714 frozen model embedded digest invalid")
    if model_embedded != "b5fe18b26a25c9a44a1a71d1b70b7efc14457b2db4374e61e69af097ed4c4b72":
        raise SystemExit("M714 model differs from the preregistered transfer target")
    spec = importlib.util.find_spec("scrabble_native.scrabble_native")
    if spec is None or not spec.origin:
        raise SystemExit("loaded native extension could not be resolved")
    native = Path(spec.origin).resolve()
    missing = [name for name in INPUTS if not (ROOT / name).is_file()]
    if missing:
        raise SystemExit(f"M715 frozen inputs missing: {missing}")
    files = [{"path": name, "bytes": (ROOT / name).stat().st_size,
              "sha256": sha_file(ROOT / name)} for name in INPUTS]
    files.append({"path": str(native), "bytes": native.stat().st_size,
                  "sha256": sha_file(native), "kind": "loaded_native_extension"})
    packages = {}
    for name in ("numpy", "pytest", "maturin", "pyo3"):
        try:
            packages[name] = importlib.metadata.version(name)
        except importlib.metadata.PackageNotFoundError:
            packages[name] = None
    rustc = subprocess.run(["rustc", "--version"], capture_output=True, text=True, check=True).stdout.strip()
    champion_config = {"id": "champion-guarded-legacy-depth1", "backend": "rust",
                       "candidates": 6, "trials": 4, "rollout_depth": 1,
                       "rollout_utility": "legacy", "reply_eval": "max_score",
                       "exact_endgame": True, "reject_score_sacrifice_override": True,
                       "candidate_pool": "equity", "other_arguments": "SearchAgent defaults pinned by hashed agents.py and CHAMPION_REGISTRY"}
    doc = {"experiment": "M715", "status": "FROZEN_PRE_COLLECTION",
           "primary_family": "Data, opponent characterization, or empirical behavioral models",
           "secondary_family": "Evaluation, utility, and learned value/policy models",
           "family_streak": 1, "seed_frame": [7150201, 7150500],
           "root_quota": 20, "max_source_games": 300,
           "candidate_count": 12, "reference_worlds_per_action": 128,
           "root_timeout_seconds": 180, "split_timeout_seconds": 14400,
           "tier1_validation_sha256": th,
           "m714_model_embedded_sha256": model_embedded,
           "m714_model_file_sha256": sha_file(MODEL),
           "champion_configuration": champion_config,
           "champion_registry_sha256": sha_file(ROOT / "ai-vault-scrabble" / "AI_Vault" / "CHAMPION_REGISTRY.md"),
           "python_executable": str(py), "python_version": sys.version,
           "platform": platform.platform(), "rustc": rustc, "packages": packages,
           "lexicon_path": str((ROOT / "mitsake" / "lexicons" / "nwl23.txt").resolve()),
           "loaded_native_extension": str(native), "native_sha256": sha_file(native),
           "git_head": subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT,
                                       capture_output=True, text=True, check=True).stdout.strip(),
           "worktree_dirty": True, "frozen_files": files,
           "no_search_agent_private_state_or_hidden_racks_serialized": True,
           "no_model_refit_or_production_integration": True}
    doc["freeze_sha256"] = sha(json.dumps(doc, sort_keys=True, separators=(",", ":")).encode())
    OUT.write_text(json.dumps(doc, indent=2)+"\n", encoding="utf-8")
    print(json.dumps({"status": doc["status"], "freeze_sha256": doc["freeze_sha256"],
                      "frozen_file_count": len(files), "native_sha256": doc["native_sha256"],
                      "m714_model_file_sha256": doc["m714_model_file_sha256"]}, indent=2))


if __name__ == "__main__":
    main()
