"""Freeze M657 code, seeds, config, and Macondo inputs before collection."""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
OUT = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments" / "M-657_data"
MACONDO = REPO / ".tools" / "macondo-v0.13.8"


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def freeze(output: Path):
    prepared_path = OUT / "collection_inputs.json"
    prepared = json.loads(prepared_path.read_text(encoding="utf-8"))
    if prepared.get("status") != "PREPARED_NOT_COLLECTED":
        raise ValueError("collection inputs are not in the expected precollection state")
    source_paths = [
        "mitsake/scripts/m657_dataset.py",
        "mitsake/scripts/m657_train.py",
        "mitsake/scripts/m657_evaluate_test.py",
        "mitsake/scripts/m657_analyze.py",
        "mitsake/scripts/m657_freeze_model.py",
        "mitsake/scripts/m657_freeze_implementation.py",
        "mitsake/tests/test_m657_dataset.py",
        "ai-vault-scrabble/AI_Vault/experiments/M-657_shared_transformer_outcome_spatial_preregistration.md",
        "ai-vault-scrabble/AI_Vault/experiments/M-657_preregistration_amendment_sealed_test_execution.md",
        "ai-vault-scrabble/AI_Vault/experiments/M-657_preregistration_amendment_feature_seed_schema.md",
        "docs/spec/RESEARCH-DIVERSITY-POLICY.md",
        "docs/plan/benchmark-seeds.md",
        "tasks/todo.md",
    ]
    files = []
    for rel in source_paths:
        path = REPO / rel
        files.append({"repo_path": rel, "sha256": digest(path), "size_bytes": path.stat().st_size})
    experiment_inputs = [prepared_path, OUT / "feature_schema.json"]
    for split in ("training", "validation", "test"):
        experiment_inputs.extend((
            OUT / split / "seeds.txt",
            OUT / split / "autoplay.config.json",
        ))
    input_hashes = [
        {"path": str(path.relative_to(REPO)), "sha256": digest(path), "size_bytes": path.stat().st_size}
        for path in experiment_inputs
    ]
    macondo_commit = subprocess.check_output(
        ["git", "-C", str(REPO / ".tools" / "macondo-src"), "rev-parse", "HEAD"], text=True
    ).strip()
    expected_commit = "d69baf9821d3a954c6da968e5daca20d8e20f07d"
    if macondo_commit != expected_commit:
        raise ValueError(f"pinned Macondo source commit changed: {macondo_commit}")
    payload = {
        "experiment_id": "M-657",
        "status": "FROZEN_BEFORE_COLLECTION",
        "git_revision": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=REPO, text=True).strip(),
        "worktree_dirty": bool(subprocess.check_output(["git", "status", "--porcelain"], cwd=REPO, text=True).strip()),
        "files": files,
        "experiment_inputs": input_hashes,
        "macondo": {
            "version": "v0.13.8",
            "source_commit": macondo_commit,
            "executable_sha256": digest(MACONDO / "macondo.exe"),
            "lexicon_sha256": digest(MACONDO / "data" / "lexica" / "gaddag" / "NWL23.kwg"),
            "leave_table_sha256": digest(MACONDO / "data" / "lexica" / "gaddag" / "NWL23.klv2"),
            "letter_distribution": "English",
            "threads": 1,
        },
        "seed_range": [20271228, 20273227],
        "split_sizes": {"training": 1400, "validation": 300, "test": 300},
        "test_labels_read": False,
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return payload


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=OUT / "implementation_freeze.json")
    args = parser.parse_args()
    print(json.dumps(freeze(args.output.resolve()), sort_keys=True))


if __name__ == "__main__":
    main()
