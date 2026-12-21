"""Outcome-excluding legal replay and clock audit for M1271 arms."""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
sys.path.insert(0, str(ROOT))
from scripts import m1247_view_generation_audit as audit


def sha(path: Path) -> str:
    hasher = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            hasher.update(block)
    return hasher.hexdigest()


def run(prefix: str, arm: str, base_seed: int, clusters: int) -> int:
    experiment = f"M1271_{prefix}_{arm}"
    paths = {kind: EXP / f"{experiment}_{suffix}" for kind, suffix in (
        ("panel", "panel.json"), ("progress", "progress.jsonl"),
        ("turns", "turns.jsonl"), ("out", "audit.json"),
    )}
    if paths["out"].exists():
        raise SystemExit(f"refusing to overwrite {paths['out']}")
    audit.EXPERIMENT_ID = experiment
    audit.BASE_SEED = base_seed
    audit.CLUSTERS = clusters
    audit.GAMES = clusters * 2
    audit.DECISION_LIMIT_MS = 2000.0
    audit.EXPECTED_WORKERS = 4
    audit.EXPECTED_SIU_MODEL = "macondo-tf"
    panel = json.loads(paths["panel"].read_text(encoding="utf-8-sig"))
    progress = audit._read_jsonl(paths["progress"])
    turns = audit._read_jsonl(paths["turns"])
    result = audit.audit_records(panel, progress, turns)
    expected_guard = arm == "guarded"
    settings = {
        "candidates": 6,
        "trials": 4,
        "search_rollout_depth": 1,
        "search_candidate_pool": "equity",
        "search_reply_eval": "max_score",
        "search_rollout_utility": "legacy",
        "search_reject_score_sacrifice_override": expected_guard,
        "seed": base_seed,
    }
    for key, expected in settings.items():
        if panel.get(key) != expected:
            result["integrity_errors"].append(f"panel setting {key}: expected {expected!r}, got {panel.get(key)!r}")
    if result["integrity_errors"]:
        result["stage"] = "integrity_failed"
    result["input_sha256"] = {path.name: sha(path) for path in paths.values() if path != paths["out"]}
    with paths["out"].open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(result, stream, indent=2, allow_nan=False)
        stream.write("\n")
    print(json.dumps({"experiment": experiment, "stage": result["stage"],
                      "games_completed": result.get("games_completed"),
                      "integrity_error_count": len(result["integrity_errors"]),
                      "outcome_fields_excluded": True}, indent=2))
    return 0 if result["stage"] == "integrity_pass" else 2


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("prefix", choices=("smoke2", "panel"))
    parser.add_argument("arm", choices=("raw", "guarded"))
    parser.add_argument("--base-seed", type=int, required=True)
    parser.add_argument("--clusters", type=int, required=True)
    args = parser.parse_args()
    return run(args.prefix, args.arm, args.base_seed, args.clusters)


if __name__ == "__main__":
    raise SystemExit(main())
