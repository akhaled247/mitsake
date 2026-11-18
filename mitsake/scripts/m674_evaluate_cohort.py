"""Run one sealed M674 split with fixed four-worker equal-call evaluation."""
from __future__ import annotations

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

from m674_freeze import verify_cohort, verify_development
from scrabble_engine.robust_reply_racing_experiment import (
    CONTROL_WORLDS,
    REFERENCE_WORLDS,
    TREATMENT_BLOCKS,
    run_parallel,
)
from scrabble_engine.robust_reply_diagnostic import M673_REPLY_MODELS


def _digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run(stage: str) -> dict:
    output = EXP / f"M-674_{stage}_utilities.json"
    if output.exists():
        raise RuntimeError(f"M674 {stage} utility output already exists; one attempt only")
    verify_cohort()
    if stage == "heldout":
        verify_development()
    cohort_path = EXP / "M-674_position_cohort.json"
    cohort = json.loads(cohort_path.read_text(encoding="utf-8"))
    if cohort.get("status") != "COHORT_COMPLETE_OUTCOMES_UNOPENED":
        raise RuntimeError("M674 cohort is not sealed and complete")
    selected = [row for row in cohort["positions"] if row["split"] == stage]
    if len(selected) != 15:
        raise ValueError(f"M674 expected 15 {stage} roots, found {len(selected)}")
    tasks = [
        {
            "position_id": row["position_id"],
            "source_game_id": row["source_game_id"],
            "profile": row["profile"],
            "split": stage,
            "state": row["state"],
        }
        for row in selected
    ]
    started = time.perf_counter()
    roots = run_parallel(tasks, workers=4)
    elapsed = time.perf_counter() - started
    calls = {
        arm: sum(root["calls"][arm] for root in roots)
        for arm in ("control", "treatment", "reference")
    }
    expected = {
        "control": 15 * 12 * CONTROL_WORLDS * len(M673_REPLY_MODELS),
        "treatment": 15 * TREATMENT_BLOCKS * len(M673_REPLY_MODELS),
        "reference": 15 * 12 * REFERENCE_WORLDS * len(M673_REPLY_MODELS),
    }
    if calls != expected:
        raise RuntimeError(f"M674 {stage} call budget failed: {calls} != {expected}")
    result = {
        "experiment": "M674",
        "stage": stage,
        "cohort_sha256": _digest(cohort_path),
        "cohort_freeze_sha256": verify_cohort()["freeze_sha256"],
        "worker_count": 4,
        "world_budget": {
            "control_worlds_per_action": CONTROL_WORLDS,
            "treatment_total_action_world_blocks": TREATMENT_BLOCKS,
            "treatment_pilot_worlds_per_action": 8,
            "reference_worlds_per_action_model": REFERENCE_WORLDS,
        },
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
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=("development", "heldout"))
    run(parser.parse_args().stage)


if __name__ == "__main__":
    main()
