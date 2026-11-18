"""Evaluate one sealed M673 split with the preregistered four-root worker pool."""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
sys.path.insert(0, str(ROOT / "scripts"))

from m673_freeze import verify_cohort, verify_development
from scrabble_engine.robust_reply_experiment import FULL_BUDGET, run_parallel


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run(stage: str) -> dict:
    output = EXP / f"M-673_{stage}_utilities.json"
    if output.exists():
        raise RuntimeError(f"M673 {stage} utility output already exists; one attempt only")
    verify_cohort()
    if stage == "heldout":
        verify_development()
    cohort_path = EXP / "M-673_position_cohort.json"
    cohort = json.loads(cohort_path.read_text(encoding="utf-8"))
    if cohort.get("status") != "COHORT_COMPLETE_OUTCOMES_UNOPENED":
        raise RuntimeError("M673 cohort is not sealed/complete")
    selected = [row for row in cohort["positions"] if row["split"] == stage]
    if len(selected) != 15:
        raise ValueError(f"M673 expected 15 {stage} roots, found {len(selected)}")
    tasks = [
        {
            "position_id": row["position_id"],
            "source_game_id": row["source_game_id"],
            "profile": row["profile"],
            "split": stage,
            "state": row["state"],
            "budget": FULL_BUDGET,
        }
        for row in selected
    ]
    started = time.perf_counter()
    roots = run_parallel(tasks, workers=4)
    elapsed = time.perf_counter() - started
    calls = {arm: sum(root["calls"][arm] for root in roots) for arm in ("baseline", "treatment", "reference")}
    expected = {
        "baseline": 15 * 12 * 96,
        "treatment": 15 * 12 * 32 * 3,
        "reference": 15 * 12 * 256 * 3,
    }
    if calls != expected:
        raise RuntimeError(f"M673 {stage} call budget failed: {calls} != {expected}")
    result = {
        "experiment": "M673",
        "stage": stage,
        "cohort_sha256": digest(cohort_path),
        "cohort_freeze_sha256": verify_cohort()["freeze_sha256"],
        "worker_count": 4,
        "world_budget": FULL_BUDGET,
        "expected_call_totals": expected,
        "actual_call_totals": calls,
        "wall_seconds": elapsed,
        "aggregate_process_cpu_seconds": sum(root["process_cpu_seconds"] for root in roots),
        "roots": roots,
    }
    output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in result.items() if key != "roots"}, indent=2))
    return result


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=("development", "heldout"))
    run(parser.parse_args().stage)


if __name__ == "__main__":
    main()
