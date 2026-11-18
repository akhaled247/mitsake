"""Freeze M657 code, selected checkpoints, and train/validation inputs."""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
MODEL_DIR = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments" / "M-657_model"
DATA_DIR = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments" / "M-657_data"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def git_revision() -> str:
    return subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=REPO, text=True).strip()


def freeze(output: Path):
    train_results = MODEL_DIR / "training_results.json"
    results = json.loads(train_results.read_text(encoding="utf-8"))
    if results.get("status") != "TRAINED_TEST_SEALED":
        raise ValueError("trainer did not finish with test still sealed")
    relative_files = [
        "mitsake/scripts/m657_dataset.py",
        "mitsake/scripts/m657_train.py",
        "mitsake/scripts/m657_evaluate_test.py",
        "mitsake/scripts/m657_analyze.py",
        "mitsake/scripts/m657_freeze_model.py",
        "mitsake/tests/test_m657_dataset.py",
        "ai-vault-scrabble/AI_Vault/experiments/M-657_shared_transformer_outcome_spatial_preregistration.md",
        "ai-vault-scrabble/AI_Vault/experiments/M-657_preregistration_amendment_sealed_test_execution.md",
        "ai-vault-scrabble/AI_Vault/experiments/M-657_preregistration_amendment_feature_seed_schema.md",
        "ai-vault-scrabble/AI_Vault/experiments/M-657_implementation_freeze.json",
        "ai-vault-scrabble/AI_Vault/experiments/M-657_model/training_results.json",
    ]
    for seed in (65701, 65702, 65703):
        relative_files.extend((
            f"ai-vault-scrabble/AI_Vault/experiments/M-657_model/value_seed{seed}.pt",
            f"ai-vault-scrabble/AI_Vault/experiments/M-657_model/spatial_seed{seed}.pt",
        ))
    files = []
    for rel in relative_files:
        path = REPO / rel
        if not path.is_file():
            raise FileNotFoundError(path)
        files.append({
            "repo_path": rel,
            "remote_path": "/content/M657/repo/" + rel,
            "sha256": sha256(path),
            "size_bytes": path.stat().st_size,
        })
    data_hashes = []
    for rel in (
        "M-657_data/training.npz",
        "M-657_data/validation.npz",
        "M-657_data/training_build_audit.json",
        "M-657_data/validation_build_audit.json",
    ):
        path = DATA_DIR.parent / rel
        if not path.is_file():
            raise FileNotFoundError(path)
        data_hashes.append({
            "repo_path": "ai-vault-scrabble/AI_Vault/experiments/" + rel,
            "sha256": sha256(path),
            "size_bytes": path.stat().st_size,
        })
    freeze = {
        "experiment_id": "M-657",
        "status": "FROZEN_BEFORE_TEST_LABEL_ACCESS",
        "git_revision": git_revision(),
        "worktree_dirty": bool(subprocess.check_output(["git", "status", "--porcelain"], cwd=REPO, text=True).strip()),
        "files": files,
        "data_hashes": data_hashes,
        "training_result_sha256": sha256(train_results),
        "test_split_opened": False,
        "selected_checkpoint_rule": "lowest game-averaged validation Brier at epochs 5,10,15,20; earlier epoch breaks ties",
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(freeze, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return freeze


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=MODEL_DIR / "model_freeze.json")
    args = parser.parse_args()
    print(json.dumps(freeze(args.output.resolve()), sort_keys=True))


if __name__ == "__main__":
    main()
