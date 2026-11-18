"""One-shot development or gated held-out M690 cohort evaluation."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[2]
ENGINE = ROOT / "mitsake"
sys.path.insert(0, str(ENGINE))
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
ROOT_CAP_SECONDS = 30.0
TOTAL_CAP_SECONDS = 20 * 60.0
FILES = {
    "development": (EXP / "M-690_development_cohort_freeze.json",
                    EXP / "M-690_development_results.json"),
    "heldout": (EXP / "M-690_heldout_cohort_freeze.json",
                EXP / "M-690_heldout_results.json"),
}


def _digest(payload: dict) -> str:
    return hashlib.sha256(json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def _verify_cohort(path: Path, split: str) -> dict:
    from scripts.m690_collect_positions import _root_hash

    cohort = json.loads(path.read_text(encoding="utf-8"))
    copy = dict(cohort)
    recorded = copy.pop("cohort_freeze_sha256", None)
    if recorded != _digest(copy) or cohort.get("split") != split:
        raise RuntimeError(f"M690 {split} cohort freeze integrity failure")
    if (cohort.get("root_count") != 12 or len(cohort.get("roots", [])) != 12
            or cohort.get("supports_frozen_before_any_outcome_values") is not True
            or cohort.get("outcomes_computed") is not False):
        raise RuntimeError(f"M690 {split} cohort is incomplete or has prior outcomes")
    for frozen in cohort["roots"]:
        if _root_hash(frozen["public_root"]) != frozen["public_root"].get("root_sha256"):
            raise RuntimeError("M690 frozen public root hash mismatch")
        actions = frozen["ordered_action_placement_keys"]
        if len(actions) != 4 or frozen["action_support_sha256"] != _digest({"actions": actions}):
            raise RuntimeError("M690 frozen action support failed its hash/size check")
    return cohort


def _verify_implementation_freeze() -> dict:
    from scripts.m690_runtime_preflight import _verify_freeze
    return _verify_freeze()


def main(split: str) -> None:
    if split not in FILES:
        raise ValueError("split must be development or heldout")
    cohort_path, out = FILES[split]
    if out.exists():
        raise FileExistsError(f"refusing to overwrite one-shot M690 {split} results")
    freeze = _verify_implementation_freeze()
    pilot = json.loads((EXP / "M-690_runtime_preflight.json").read_text(encoding="utf-8"))
    if pilot.get("status") != "PASS":
        raise RuntimeError("M690 Tier 2 pilot gate did not pass")
    if split == "heldout":
        development = json.loads((EXP / "M-690_development_results.json").read_text(encoding="utf-8"))
        if development.get("status") != "PASS_DEV_GATE":
            raise RuntimeError("M690 development gate did not authorize held-out evaluation")
    cohort = _verify_cohort(cohort_path, split)
    started = time.monotonic()
    results = []
    failure = None
    with tempfile.TemporaryDirectory(prefix=f"m690_{split}_root_") as temp_name:
        temp_dir = Path(temp_name)
        for index, frozen in enumerate(cohort["roots"]):
            remaining = TOTAL_CAP_SECONDS - (time.monotonic() - started)
            if remaining <= 0:
                failure = "20-minute cohort parent cap reached"
                break
            input_path = temp_dir / f"root_{index:02d}.json"
            input_path.write_text(json.dumps(frozen, sort_keys=True), encoding="utf-8")
            command = [sys.executable, str(ENGINE / "scripts/m690_position_worker.py"),
                       str(input_path), "evaluation"]
            worker_started = time.monotonic()
            timeout = min(ROOT_CAP_SECONDS, remaining)
            try:
                process = subprocess.run(
                    command, cwd=ENGINE, capture_output=True, text=True,
                    timeout=timeout,
                    creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
                )
            except subprocess.TimeoutExpired:
                elapsed = (time.monotonic() - worker_started) * 1000.0
                results.append({
                    "root_sha256": frozen["public_root"]["root_sha256"],
                    "phase": frozen["public_root"]["phase"],
                    "status": "TIMEOUT", "parent_elapsed_ms": elapsed,
                })
                failure = ("20-minute cohort parent cap reached" if remaining < ROOT_CAP_SECONDS
                           else f"30-second root cap at index {index}")
                break
            parent_elapsed = (time.monotonic() - worker_started) * 1000.0
            if process.returncode:
                results.append({
                    "root_sha256": frozen["public_root"]["root_sha256"],
                    "phase": frozen["public_root"]["phase"],
                    "status": "WORKER_FAIL", "parent_elapsed_ms": parent_elapsed,
                    "return_code": process.returncode,
                    "stderr_sha256": hashlib.sha256(process.stderr.encode()).hexdigest(),
                })
                failure = f"evaluation worker failed at index {index}"
                break
            try:
                row = json.loads(process.stdout.strip().splitlines()[-1])
            except (IndexError, json.JSONDecodeError) as exc:
                raise RuntimeError("M690 evaluation worker emitted invalid JSON") from exc
            if (row.get("status") != "PASS"
                    or row.get("root_sha256") != frozen["public_root"]["root_sha256"]
                    or row.get("pssh_logical_calls") != 24
                    or row.get("ucb1_logical_calls") != 24
                    or row.get("reference_rollouts") != 1024
                    or row.get("selected_actions_or_rewards_persisted") is not True):
                raise RuntimeError("M690 evaluation worker violated the frozen output contract")
            row["parent_elapsed_ms"] = parent_elapsed
            results.append(row)

    total_seconds = time.monotonic() - started
    completed_rows = [row for row in results if row["status"] == "PASS"]
    stable_count = sum(bool(row["reference_stable"]) for row in completed_rows)
    phase_counts = {phase: sum(row["phase"] == phase for row in completed_rows)
                    for phase in ("opening", "midgame", "low_bag")}
    if split == "development":
        gate_passed = (failure is None and len(completed_rows) >= 10 and stable_count >= 10)
        status = "PASS_DEV_GATE" if gate_passed else "FAIL_DEV_GATE"
    else:
        gate_passed = (failure is None and len(completed_rows) == 12
                       and stable_count >= 10 and phase_counts == {
                           "opening": 4, "midgame": 4, "low_bag": 4})
        status = "HELDOUT_COMPLETE" if gate_passed else "HELDOUT_DATA_QUALITY_FAIL"
    payload = {
        "experiment": "M690", "split": split, "status": status,
        "failure": failure, "cohort_freeze_sha256": cohort["cohort_freeze_sha256"],
        "implementation_freeze_sha256": freeze["freeze_sha256"],
        "completed_roots": len(completed_rows), "stable_reference_roots": stable_count,
        "phase_counts": phase_counts, "parent_total_seconds": round(total_seconds, 6),
        "root_cap_seconds": ROOT_CAP_SECONDS, "cohort_cap_seconds": TOTAL_CAP_SECONDS,
        "rows": results,
        "no_hidden_rack_or_bag_order_serialized": True,
    }
    payload["result_sha256"] = _digest(payload)
    out.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in payload.items() if key != "rows"}, indent=2))
    if not gate_passed:
        raise SystemExit(f"M690 {split} evaluation gate failed")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: python scripts/m690_evaluate_cohort.py development|heldout")
    main(sys.argv[1])
