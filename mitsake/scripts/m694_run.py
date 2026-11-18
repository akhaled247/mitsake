"""Run a single frozen M694 train split with parent-bounded root workers."""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ENGINE = ROOT / "mitsake"
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_implementation() -> dict:
    path = EXP / "M-694_implementation_freeze_retry1.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    body = dict(data)
    recorded = body.pop("freeze_sha256", None)
    if hashlib.sha256(json.dumps(body, sort_keys=True, separators=(",", ":")).encode()).hexdigest() != recorded:
        raise RuntimeError("M694 implementation freeze checksum mismatch")
    for item in data["frozen_files"]:
        source = ROOT / item["path"]
        if not source.is_file() or source.stat().st_size != item["bytes"] or digest(source) != item["sha256"]:
            raise RuntimeError(f"M694 implementation freeze mismatch: {item['path']}")
    if digest(Path(data["native_extension"])) != data["native_sha256"]:
        raise RuntimeError("M694 native binary mismatch")
    for path_key, hash_key in (("lexicon_path", "lexicon_sha256"),
                               ("leave_table_path", "leave_table_sha256")):
        if digest(Path(data[path_key])) != data[hash_key]:
            raise RuntimeError(f"M694 frozen data mismatch: {path_key}")
    preflight = json.loads((EXP / "M-694_runtime_preflight_retry1.json").read_text(encoding="utf-8"))
    if preflight.get("status") != "PASS" or preflight.get("implementation_freeze_sha256") != digest(path):
        raise RuntimeError("M694 source collection requires passing frozen fixture preflight")
    return data


def verify_cohort(stage: str) -> tuple[dict, dict]:
    cohort_path = EXP / f"M-694_{stage}_cohort.json"
    freeze_path = EXP / f"M-694_{stage}_cohort_freeze.json"
    cohort = json.loads(cohort_path.read_text(encoding="utf-8"))
    frozen = json.loads(freeze_path.read_text(encoding="utf-8"))
    if (frozen.get("status") != "FROZEN_PUBLIC_COHORT"
            or frozen.get("cohort_file_sha256") != digest(cohort_path)
            or len(cohort.get("roots", [])) != 10):
        raise RuntimeError(f"M694 {stage} cohort is not frozen ten-root public input")
    return cohort, frozen


def _atomic(path: Path, payload: dict) -> None:
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(payload, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    tmp.replace(path)


def _validate_training_result(payload: dict, root: dict, stage: str) -> None:
    if (payload.get("experiment") != "M694" or payload.get("stage") != stage
            or payload.get("source_seed") != root["source_seed"]
            or payload.get("turn_index") != root["turn_index"]
            or payload.get("public_root_sha256") != root["public_root_sha256"]
            or payload.get("hidden_rack_or_bag_order_persisted") is not False):
        raise RuntimeError("M694 worker root identity/public data mismatch")
    for arm in ("treatment", "control"):
        rows = payload.get(arm, [])
        if len(rows) != 5:
            raise RuntimeError(f"M694 {arm} did not complete five repetitions")
        for repetition, record in enumerate(rows):
            if (record.get("repetition") != repetition or record.get("simulation_count") != 512
                    or sum(record.get("root_action_counts", [])) != 512
                    or record.get("selected_root_index") not in range(4)
                    or len(record.get("scenario_seeds", [])) != 512):
                raise RuntimeError(f"M694 {arm} repetition budget/identity failure")
    for left, right in zip(payload["treatment"], payload["control"]):
        if left["scenario_seeds"] != right["scenario_seeds"]:
            raise RuntimeError("M694 paired training-world seeds differ")


def run(stage: str) -> None:
    if stage not in {"development", "heldout"}:
        raise SystemExit("stage must be development or heldout")
    frozen = verify_implementation()
    if stage == "heldout":
        gate = json.loads((EXP / "M-694_development_gate.json").read_text(encoding="utf-8"))
        dev_path = EXP / "M-694_development_training.json"
        if (gate.get("continue_to_heldout") is not True
                or gate.get("training_results_sha256") != digest(dev_path)):
            raise RuntimeError("M694 heldout training blocked by development feasibility gate")
    cohort, cohort_freeze = verify_cohort(stage)
    output = EXP / f"M-694_{stage}_training.json"
    if output.exists():
        raise FileExistsError(output)
    results = []
    started = time.monotonic()
    initial = {
        "experiment": "M694", "stage": stage, "complete": False,
        "implementation_freeze_sha256": digest(EXP / "M-694_implementation_freeze_retry1.json"),
        "cohort_sha256": digest(EXP / f"M-694_{stage}_cohort.json"),
        "cohort_freeze_sha256": digest(EXP / f"M-694_{stage}_cohort_freeze.json"),
        "worker_timeout_seconds_per_paired_root": 180,
        "memory_limit_bytes": 2 * 1024**3,
    }
    _atomic(output, {**initial, "results": results})
    from scrabble_engine.m683_runtime import run_bounded_worker
    for index, root in enumerate(cohort["roots"]):
        record = {"source_seed": root["source_seed"], "turn_index": root["turn_index"],
                  "public_root_sha256": root["public_root_sha256"], "status": "RUNNING"}
        log = EXP / f"M-694_{stage}_root{index:02d}.log"
        status = EXP / f"M-694_{stage}_root{index:02d}_status.json"
        try:
            result = run_bounded_worker(
                [sys.executable, str(ENGINE / "scripts/m694_train_worker.py"), stage, str(index)],
                timeout_seconds=180, cwd=ENGINE, log_path=log, status_path=status,
                memory_limit_bytes=2 * 1024**3,
            )
            record["worker"] = {
                "status": result["status"], "worker_exited": result["worker_exited"],
                "elapsed_seconds": result["elapsed_seconds"],
                "log_sha256": result.get("log_sha256"), "status_sha256": digest(status),
            }
            if result["status"] != "COMPLETE" or result["worker_exited"] is not True:
                record["status"] = f"WORKER_{result['status']}"
            else:
                lines = [line for line in log.read_text(encoding="utf-8").splitlines() if line.strip()]
                parsed = json.loads(lines[-1]) if lines else {}
                _validate_training_result(parsed, root, stage)
                record["status"] = "COMPLETE"
                record["training"] = parsed
        except Exception as exc:
            record["status"] = "INTEGRITY_FAILURE"
            record["failure_type"] = type(exc).__name__
        results.append(record)
        _atomic(output, {**initial, "elapsed_seconds": time.monotonic() - started,
                         "results": results})
        complete = sum(r["status"] == "COMPLETE" for r in results)
        print(json.dumps({"stage": stage, "root_index": index,
                          "source_seed": root["source_seed"], "status": record["status"],
                          "complete_roots": complete}, sort_keys=True), flush=True)
        if complete + (10 - len(results)) < 8:
            break
    complete_count = sum(r["status"] == "COMPLETE" for r in results)
    payload = {**initial, "complete": len(results) == 10 and complete_count == 10,
               "complete_roots": complete_count, "attempted_roots": len(results),
               "elapsed_seconds": time.monotonic() - started, "results": results}
    _atomic(output, payload)
    print(json.dumps({"stage": stage, "complete_roots": complete_count,
                      "attempted_roots": len(results), "elapsed_seconds": payload["elapsed_seconds"]}, indent=2))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: m694_run.py development|heldout")
    run(sys.argv[1])
